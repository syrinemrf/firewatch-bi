"""Calibration de l'Indice de Danger FireWatch (IDF) pour le nord de la Tunisie.

Cible : au moins une détection VIIRS retenue dans la zone le jour J (dwh.v_jour_zone).
Entraînement 2024-2025, test 2026 (validation temporelle, aucune fuite d'information).
Le modèle retenu (régression logistique standardisée) est volontairement linéaire : il se déploie
en quelques coefficients dans le tMap de Talend et chaque prédiction s'explique exactement.
"""
import json, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss, average_precision_score
from sqlalchemy import create_engine

URL = sys.argv[1] if len(sys.argv) > 1 else "postgresql+psycopg2://postgres@127.0.0.1:5432/firewatch_bi"
d = pd.read_sql("""SELECT v.date_jour, v.zone_code, v.statut_meteo, v.tmax_c, v.humidite_min_pct, v.pluie_mm, v.vent_max_kmh,
                          v.score_vigilance, v.indice_hdw, v.vpd_hpa, v.nb_detections
                   FROM dwh.v_jour_zone v ORDER BY v.zone_code, v.date_jour""", create_engine(URL))
d = d[d.statut_meteo != "PREVISION"].copy()
for c in ["tmax_c", "humidite_min_pct", "pluie_mm", "vent_max_kmh", "indice_hdw", "vpd_hpa"]:
    d[c] = d[c].astype(float)
d["date_jour"] = pd.to_datetime(d.date_jour)

# Jours secs consécutifs (pluie < 1 mm), calculé dans le même ordre que Talend (zone, date)
def secs(s):
    out, n = [], 0
    for p in s:
        n = n + 1 if p < 1 else 0
        out.append(n)
    return out
d["jours_secs"] = d.groupby("zone_code").pluie_mm.transform(secs)
d["log_secs"] = np.log1p(d.jours_secs)
doy = d.date_jour.dt.dayofyear
d["saison_cos"] = np.cos(2 * np.pi * (doy - 213) / 365.25)   # maximum vers le 1er août
d["y"] = (d.nb_detections > 0).astype(int)

VARS = ["tmax_c", "humidite_min_pct", "vent_max_kmh", "saison_cos"]
ZONES = ["N1", "N2", "N3", "N4", "N5", "N6"]
X = d[VARS].copy()
for z in ZONES[1:]:
    X["zone_" + z] = (d.zone_code == z).astype(int)
tr, te = d.date_jour.dt.year <= 2025, d.date_jour.dt.year == 2026
mu, sd = X[tr][VARS].mean(), X[tr][VARS].std()
Xs = X.copy(); Xs[VARS] = (X[VARS] - mu) / sd
m = LogisticRegression(C=1.0, max_iter=2000).fit(Xs[tr], d.y[tr])
p = m.predict_proba(Xs[te])[:, 1]

def evalue(nom, score):
    return {"indicateur": nom, "AUC": round(roc_auc_score(d.y[te], score), 3),
            "AP": round(average_precision_score(d.y[te], score), 3)}
res = [evalue("Score de vigilance (0-4)", d.score_vigilance[te]), evalue("Indice HDW", d.indice_hdw[te]),
       evalue("Tmax seule", d.tmax_c[te]), evalue("IDF (calibré)", p)]
brier = brier_score_loss(d.y[te], p); brier_ref = brier_score_loss(d.y[te], np.full(te.sum(), d.y[tr].mean()))
print(pd.DataFrame(res).to_string(index=False))
print("Brier IDF", round(brier, 4), "référence climatologique", round(brier_ref, 4), "skill", round(1 - brier / brier_ref, 3))
print("taux de base train/test", round(d.y[tr].mean(), 3), round(d.y[te].mean(), 3), "n", tr.sum(), te.sum())

# Fiabilité par classe de probabilité (test)
t = pd.DataFrame({"p": p, "y": d.y[te].values})
t["classe"] = pd.cut(t.p, [0, .05, .15, .3, .5, 1])
print(t.groupby("classe", observed=True).agg(n=("y", "size"), prevu=("p", "mean"), observe=("y", "mean")).round(3))

coef = dict(zip(Xs.columns, m.coef_[0])); 
modele = {"intercept": float(m.intercept_[0]), "variables": {v: {"moyenne": float(mu[v]), "ecart_type": float(sd[v]), "coef": float(coef[v])} for v in VARS},
          "zones": {z: (0.0 if z == "N1" else float(coef["zone_" + z])) for z in ZONES},
          "evaluation_2026": res, "brier": brier, "brier_reference": brier_ref,
          "seuils_classes": {"faible": 0.05, "modere": 0.15, "eleve": 0.30, "tres_eleve": 0.50}}
json.dump(modele, open("/home/claude/FireWatchBI/recherche/idf_modele.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps({k: round(v["coef"], 3) for k, v in modele["variables"].items()}), {k: round(v, 3) for k, v in modele["zones"].items()}, round(modele["intercept"], 3))
