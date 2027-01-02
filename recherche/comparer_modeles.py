"""Compare la régression logistique de l'IDF à trois autres algorithmes de machine learning. Lecture seule sur la base.

Étude faite APRÈS le choix de la régression logistique : elle sert à le vérifier, elle ne l'a pas guidé.
Protocole fixé avant l'exécution :
  - mêmes jours-zone et mêmes informations pour tous : zone et saison, Tmax, humidité minimale, feu la veille, jours avec feu sur 7 jours ;
  - réglages choisis sur 2024-2025 seulement (apprendre sur une année, valider sur l'autre, dans les deux sens ; Brier moyen) ;
  - modèle retenu réappris sur 2024-2025, puis testé une seule fois sur 2026, avec la météo observée ;
  - écarts avec l'IDF en production : intervalles à 95 % par rééchantillonnage de journées entières.
Limites : les variables ont été choisies avec la régression logistique, et 2026 avait déjà été regardée lors de ce choix.

Usage : python recherche/comparer_modeles.py <url_base>     (environ 2 à 4 minutes)
Sortie : recherche/resultats_modeles.json
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2
from joblib import Parallel, delayed
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import ParameterGrid
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
RACINE = Path(__file__).resolve().parent.parent
FIN = "2026-12-23"                                       # même dernier jour que recherche/etude_idf.py
ZONES = ["N1", "N2", "N3", "N4", "N5", "N6"]
COMMUN = ["saison_cos", "saison_sin", "tmax_c", "humidite_min_pct", "feu_veille", "jours_feu_7j"]
LINEAIRE = COMMUN + [p + z for z in ZONES[1:] for p in ("zone_", "zc_", "zs_")]      # saison propre à chaque zone
LIBRE = COMMUN + ["zone_" + z for z in ZONES]            # ces modèles apprennent eux-mêmes les interactions


def charger(url):
    with psycopg2.connect(url) as base, base.cursor() as k:
        k.execute("SET TRANSACTION READ ONLY")
        k.execute("""SELECT date_jour, zone_code, tmax_c::float8, humidite_min_pct::float8, nb_detections FROM dwh.v_jour_zone
                     WHERE statut_meteo <> 'PREVISION' AND date_jour <= %s ORDER BY zone_code, date_jour""", (FIN,))
        d = pd.DataFrame(k.fetchall(), columns=["date_jour", "zone_code", "tmax_c", "humidite_min_pct", "nb"])
    d["date_jour"] = pd.to_datetime(d.date_jour)
    d["annee"], d["mois"], d["y"] = d.date_jour.dt.year, d.date_jour.dt.month, (d.nb > 0).astype(int)
    angle = 2 * np.pi * (d.date_jour.dt.dayofyear - 213) / 365.25
    d["saison_cos"], d["saison_sin"] = np.cos(angle), np.sin(angle)
    for z in ZONES:
        d["zone_" + z] = (d.zone_code == z).astype(int)
        d["zc_" + z], d["zs_" + z] = d["zone_" + z] * d.saison_cos, d["zone_" + z] * d.saison_sin
    feux = {(j, z) for j, z, y in zip(d.date_jour, d.zone_code, d.y) if y}
    hier = [[(j - pd.Timedelta(days=k), z) in feux for k in range(1, 8)] for j, z in zip(d.date_jour, d.zone_code)]
    d["feu_veille"], d["jours_feu_7j"] = [float(h[0]) for h in hier], [float(sum(h)) for h in hier]
    return d.reset_index(drop=True)


def logistique(**r):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, **r))


def foret(**r):
    return RandomForestClassifier(300, random_state=0, **r)


def boosting(**r):
    return HistGradientBoostingClassifier(random_state=0, **r)


def neurones(**r):
    """Moyenne de trois réseaux, pour ne pas dépendre d'un seul tirage initial."""
    return make_pipeline(StandardScaler(), VotingClassifier(
        [(str(g), MLPClassifier(max_iter=400, random_state=g, **r)) for g in range(3)], voting="soft"))


MODELES = {
    "Régression logistique réglée": (LINEAIRE, logistique, {"C": [.01, .03, .1, .3, 1, 3, 10]}),
    "Random Forest": (LIBRE, foret, {"min_samples_leaf": [5, 10, 20, 40, 80], "max_features": [2, 4, 8]}),
    "Gradient Boosting": (LIBRE, boosting, {"learning_rate": [.03, .1], "max_iter": [50, 100, 200],
                                            "max_leaf_nodes": [4, 8, 16], "min_samples_leaf": [20, 60]}),
    "Réseau de neurones": (LIBRE, neurones, {"hidden_layer_sizes": [(8,), (16,), (16, 8)], "alpha": [.01, 1, 10]}),
}


def predire(d, cols, f, r, app, test):
    return f(**r).fit(d.loc[app, cols], d.y[app]).predict_proba(d.loc[test, cols])[:, 1]


def valider(d, cols, f, r):
    """Brier moyen en validation croisée entre 2024 et 2025 : 2026 n'intervient pas."""
    return float(np.mean([brier_score_loss(d.y[d.annee == v], predire(d, cols, f, r, d.annee == a, d.annee == v))
                          for a, v in ((2024, 2025), (2025, 2024))]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    d = charger(sys.argv[1])
    app, test = d.annee <= 2025, d.annee == 2026
    y = d.y[test].values
    PROD, CLIM = "Régression logistique en production", "Climatologie"
    probas = {PROD: predire(d, LINEAIRE, logistique, {"C": 1.0}, app, test)}
    infos = {PROD: {"reglages_essayes": 0, "reglage": {"C": 1.0}, "brier_validation": valider(d, LINEAIRE, logistique, {"C": 1.0})}}
    for nom, (cols, f, grille) in MODELES.items():
        essais = list(ParameterGrid(grille))
        notes = Parallel(n_jobs=4)(delayed(valider)(d, cols, f, r) for r in essais)
        i = int(np.argmin(notes))
        probas[nom] = predire(d, cols, f, essais[i], app, test)
        infos[nom] = {"reglages_essayes": len(essais), "reglage": essais[i], "brier_validation": notes[i]}
    clim = d[app].groupby(["zone_code", "mois"]).y.mean()
    probas[CLIM] = clim.reindex(list(zip(d.zone_code[test], d.mois[test]))).values
    infos[CLIM] = {}

    jours = [np.array(i) for i in pd.Series(range(len(y))).groupby(d.date_jour[test].values).apply(list)]
    hasard, tirages = np.random.default_rng(42), {n: [] for n in probas}
    for _ in range(1000):
        t = np.concatenate([jours[i] for i in hasard.integers(0, len(jours), len(jours))])
        auc0, b0 = roc_auc_score(y[t], probas[PROD][t]), brier_score_loss(y[t], probas[PROD][t])
        for n, p in probas.items():
            tirages[n].append((roc_auc_score(y[t], p[t]) - auc0, brier_score_loss(y[t], p[t]) / b0 - 1))
    b_prod, b_clim = brier_score_loss(y, probas[PROD]), brier_score_loss(y, probas[CLIM])
    lignes = []
    for n, p in probas.items():
        b, ic = brier_score_loss(y, p), np.percentile(tirages[n], [2.5, 97.5], axis=0)
        lignes.append({"modele": n, **infos[n], "AUC_2026": float(roc_auc_score(y, p)), "brier_2026": float(b),
                       "gain_vs_climatologie": float(1 - b / b_clim), "erreur_en_plus_vs_production": float(b / b_prod - 1),
                       "erreur_en_plus_IC95": ic[:, 1].tolist(), "ecart_AUC_IC95": ic[:, 0].tolist()})
        print(f"{n:38} AUC {lignes[-1]['AUC_2026']:.4f}  Brier {b:.4f}  gain {1 - b / b_clim:6.1%}  erreur vs production "
              f"{b / b_prod - 1:+.1%} [{ic[0, 1]:+.1%} ; {ic[1, 1]:+.1%}]  validation {infos[n].get('brier_validation', float('nan')):.4f}")
    json.dump({"apprentissage_2024_2025": int(app.sum()), "test_2026": int(test.sum()), "jours_zone_avec_feu_2026": int(y.sum()),
               "meteo": "observée", "modeles": lignes},
              open(RACINE / "recherche" / "resultats_modeles.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
