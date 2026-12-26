"""Étude de l'Indice de Danger FireWatch (IDF) sur la cible à trois satellites (S-NPP, NOAA-20, NOAA-21).

L'indice est une régression logistique qui réunit trois sources de l'entrepôt :
  - la saison propre à chaque zone (deux harmoniques annuelles par zone),
  - la météo du jour (Tmax, humidité minimale), observée ou prévue ; le vent maximal, testé, n'apporte rien à cette échelle,
  - l'activité récente vue par satellite (feu la veille, nombre de jours avec feu sur 7 jours).

1. Calibration (apprentissage 2024-2025, test 2026), comparaison aux références (climatologie, FWI canadien, HDW) et ablation.
2. Fiabilité selon l'échéance (J+0 à J+7) avec les prévisions ECMWF réellement émises à l'époque.
3. Boucle de vérification : garde-fou de recalibrage déclenché seulement si le biais est significatif.
4. Valeur pour la décision : zones à surveiller en priorité, valeur économique coût / perte.
5. Apport de la collecte multi-satellite.

Usage : python recherche/etude_idf.py [url_sqlalchemy]
Sorties : recherche/idf_modele.json, recherche/resultats_etude.json, recherche/idf_constantes_java.txt, data/verification/*.csv
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sqlalchemy import create_engine

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fwi import serie_fwi  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
VERIF = RACINE / "data" / "verification"
URL = sys.argv[1] if len(sys.argv) > 1 else "postgresql+psycopg2://postgres:postgres@127.0.0.1:5433/firewatch_bi"
FIN = "2026-12-23"            # dernier jour dont les détections sont complètes au moment de l'étude
ZONES = ["N1", "N2", "N3", "N4", "N5", "N6"]
METEO = ["tmax_c", "humidite_min_pct"]
SAISON = ["saison_cos", "saison_sin"]
ZCOLS = ["zone_" + z for z in ZONES[1:]]
ZSAIS = ["zc_" + z for z in ZONES[1:]] + ["zs_" + z for z in ZONES[1:]]
ACT = ["feu_veille", "jours_feu_7j"]
CLIMAT = SAISON + ZCOLS + ZSAIS
COLS = CLIMAT + METEO + ACT
FENETRE, SEUIL_Z = 180, 3.0   # garde-fou de recalibrage
B = 1000
rng = np.random.default_rng(42)
moteur = create_engine(URL)
R = {}


def logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def sigm(z):
    return 1 / (1 + np.exp(-z))


def prepare(t):
    t = t.copy()
    t["date_jour"] = pd.to_datetime(t.date_jour)
    t["annee"], t["mois"] = t.date_jour.dt.year, t.date_jour.dt.month
    ang = 2 * np.pi * (t.date_jour.dt.dayofyear - 213) / 365.25      # origine au 1er août
    t["saison_cos"], t["saison_sin"] = np.cos(ang), np.sin(ang)
    for z in ZONES[1:]:
        t["zone_" + z] = (t.zone_code == z).astype(int)
        t["zc_" + z] = t["zone_" + z] * t.saison_cos
        t["zs_" + z] = t["zone_" + z] * t.saison_sin
    return t


# ------------------------------------------------------------------ données observées
d = pd.read_sql("""SELECT date_jour, zone_code, statut_meteo, tmax_c, humidite_min_pct, pluie_mm, vent_max_kmh,
                          score_vigilance, indice_hdw, nb_detections
                   FROM dwh.v_jour_zone ORDER BY zone_code, date_jour""", moteur)
d = d[d.statut_meteo != "PREVISION"].copy()
for c in METEO + ["pluie_mm", "indice_hdw"]:
    d[c] = d[c].astype(float)
d = prepare(d)
d = d[d.date_jour <= FIN].reset_index(drop=True)
d["y"] = (d.nb_detections > 0).astype(int)
d["fwi"] = np.concatenate([serie_fwi(g) for _, g in d.groupby("zone_code", sort=False)])
obs = d.pivot(index="date_jour", columns="zone_code", values="y")


def activite(t, retard):
    """Activité connue à l'émission : le dernier jour complet est J - retard (retard = échéance + 1). Avant le début des données : 0."""
    veille = obs.shift(retard, freq="D")
    sur7 = sum(obs.shift(retard + k, freq="D").reindex(obs.index.union(obs.index + pd.Timedelta(days=retard + 7))).fillna(0) for k in range(7))
    cle = list(zip(t.date_jour, t.zone_code))
    v = veille.stack().reindex(cle).fillna(0).values
    s = sur7.stack().reindex(cle).fillna(0).values
    return v, s


d["feu_veille"], d["jours_feu_7j"] = activite(d, 1)


def ajuste(cols, tr):
    mu, sd = d.loc[tr, cols].mean(), d.loc[tr, cols].std().replace(0, 1)
    m = LogisticRegression(C=1.0, max_iter=5000).fit((d.loc[tr, cols] - mu) / sd, d.y[tr])
    return m, mu, sd, cols


def proba(mod, t):
    m, mu, sd, cols = mod
    return m.predict_proba((t[cols] - mu) / sd)[:, 1]


def climatologie(tr):
    c = d[tr].groupby(["zone_code", "mois"]).y.mean().rename("p_clim").reset_index()
    return c


def ic_boot(y, jours, fonctions):
    """Intervalles à 95 % par bootstrap sur les jours (les six zones d'un même jour restent ensemble)."""
    uj = np.unique(jours)
    idx = {j: np.where(jours == j)[0] for j in uj}
    tirages = {k: [] for k in fonctions}
    for _ in range(B):
        tir = np.concatenate([idx[j] for j in rng.choice(uj, len(uj), replace=True)])
        if y[tir].min() == y[tir].max():
            continue
        for k, f in fonctions.items():
            tirages[k].append(f(tir))
    return {k: [float(x) for x in np.percentile(v, [2.5, 97.5])] for k, v in tirages.items()}, tirages


# ------------------------------------------------------------------ 1. calibration, références, ablation
tr, te = (d.annee <= 2025).values, (d.annee == 2026).values
mod = ajuste(COLS, tr)
mod_clim = ajuste(CLIMAT, tr)
mod_meteo = ajuste(CLIMAT + METEO, tr)
mod_vent = ajuste(COLS + ["vent_max_kmh"], tr)
mod_v1 = ajuste(METEO + ["saison_cos"] + ZCOLS, tr)
mod_fwi = ajuste(["fwi", "saison_cos"] + ZCOLS, tr)
clim = climatologie(tr)
d = d.merge(clim, on=["zone_code", "mois"], how="left")
y, jours = d.y[te].values, d.date_jour[te].values
sc = {
    "Score de vigilance à seuils (0 à 4)": d.score_vigilance[te].values.astype(float),
    "Indice HDW": d.indice_hdw[te].values,
    "FWI canadien (brut)": d.fwi[te].values,
    "FWI calibré (FWI, saison, zone)": proba(mod_fwi, d[te]),
    "Première version de l'indice (météo, saison, zone)": proba(mod_v1, d[te]),
    "Climatologie (fréquence par zone et par mois)": d.p_clim[te].values,
    "Saison propre à chaque zone": proba(mod_clim, d[te]),
    "Saison par zone + météo": proba(mod_meteo, d[te]),
    "IDF avec le vent maximal en plus": proba(mod_vent, d[te]),
    "IDF FireWatch (saison par zone + météo + activité satellite)": proba(mod, d[te]),
}
IDF, CLIM = "IDF FireWatch (saison par zone + météo + activité satellite)", "Climatologie (fréquence par zone et par mois)"
probabilistes = [k for k in sc if k not in ("Score de vigilance à seuils (0 à 4)", "Indice HDW", "FWI canadien (brut)")]
f = {("auc", k): (lambda t, v=v: roc_auc_score(y[t], v[t])) for k, v in sc.items()}
f.update({("brier", k): (lambda t, v=sc[k]: brier_score_loss(y[t], v[t])) for k in probabilistes})
ic, tir = ic_boot(y, jours, f)
lignes = []
for k, v in sc.items():
    lig = {"indicateur": k, "AUC": float(roc_auc_score(y, v)), "AUC_IC95": ic[("auc", k)]}
    if k in probabilistes:
        lig.update({"brier": float(brier_score_loss(y, v)), "brier_IC95": ic[("brier", k)],
                    "gain_brier_vs_climatologie": float(1 - brier_score_loss(y, v) / brier_score_loss(y, sc[CLIM])),
                    "biais": float(v.mean() - y.mean())})
    lignes.append(lig)
R["test_2026"] = {"jours_zone": int(te.sum()), "taux_feu_test": float(y.mean()), "taux_feu_apprentissage": float(d.y[tr].mean()),
                  "jours_zone_apprentissage": int(tr.sum()), "indicateurs": lignes}
ecarts = {}
for ref in [CLIM, "FWI calibré (FWI, saison, zone)", "Première version de l'indice (météo, saison, zone)", "Saison par zone + météo"]:
    ea = np.array(tir[("auc", IDF)]) - np.array(tir[("auc", ref)])
    eb = np.array(tir[("brier", ref)]) - np.array(tir[("brier", IDF)])
    ecarts[ref] = {"ecart_AUC": float(roc_auc_score(y, sc[IDF]) - roc_auc_score(y, sc[ref])), "ecart_AUC_IC95": [float(x) for x in np.percentile(ea, [2.5, 97.5])],
                   "reduction_brier": float(brier_score_loss(y, sc[ref]) - brier_score_loss(y, sc[IDF])),
                   "reduction_brier_IC95": [float(x) for x in np.percentile(eb, [2.5, 97.5])]}
R["test_2026"]["idf_contre_references"] = ecarts
p_idf = sc[IDF]
t = pd.DataFrame({"p": p_idf, "y": y})
t["classe"] = pd.cut(t.p, [0, .05, .15, .3, .5, 1], labels=["très faible", "faible", "modéré", "élevé", "très élevé"], include_lowest=True)
fiab = t.groupby("classe", observed=False).agg(n=("y", "size"), annonce=("p", "mean"), observe=("y", "mean")).reset_index()
R["test_2026"]["fiabilite_par_classe"] = json.loads(fiab.to_json(orient="records", force_ascii=False))
t["decile"] = pd.qcut(t.p, 10, labels=False, duplicates="drop")
R["test_2026"]["fiabilite_par_decile"] = json.loads(t.groupby("decile").agg(n=("y", "size"), annonce=("p", "mean"), observe=("y", "mean")).reset_index().to_json(orient="records"))
# AUC à l'intérieur des strates zone x mois : ce que l'indice apporte au-delà du calendrier
strates = [(roc_auc_score(g.y, g.p), len(g)) for _, g in d[te].assign(p=p_idf).groupby(["zone_code", "mois"]) if 0 < g.y.sum() < len(g)]
R["test_2026"]["AUC_intra_zone_mois"] = float(np.average([a for a, _ in strates], weights=[n for _, n in strates]))

cv = []
for a in [2024, 2025, 2026]:
    tra, tea = (d.annee != a).values, (d.annee == a).values
    ya = d.y[tea].values
    ca = d[tea].drop(columns="p_clim").merge(climatologie(tra), on=["zone_code", "mois"], how="left").p_clim.fillna(d.y[tra].mean()).values
    pa = proba(ajuste(COLS, tra), d[tea])
    cv.append({"annee_test": a, "taux_feu": float(ya.mean()), "AUC_IDF": float(roc_auc_score(ya, pa)), "brier_IDF": float(brier_score_loss(ya, pa)),
               "AUC_climatologie": float(roc_auc_score(ya, ca)), "brier_climatologie": float(brier_score_loss(ya, ca)),
               "gain_brier_vs_climatologie": float(1 - brier_score_loss(ya, pa) / brier_score_loss(ya, ca)),
               "AUC_saison_meteo": float(roc_auc_score(ya, proba(ajuste(CLIMAT + METEO, tra), d[tea]))),
               "AUC_FWI_calibre": float(roc_auc_score(ya, proba(ajuste(["fwi", "saison_cos"] + ZCOLS, tra), d[tea]))),
               "AUC_FWI_brut": float(roc_auc_score(ya, d.fwi[tea])), "AUC_HDW": float(roc_auc_score(ya, d.indice_hdw[tea]))})
R["validation_par_annee"] = cv

# ------------------------------------------------------------------ coefficients à déployer dans la routine Talend
m, mu, sd, _ = mod
brut = {c: float(m.coef_[0][i] / sd[c]) for i, c in enumerate(COLS)}
b0 = float(m.intercept_[0] - sum(m.coef_[0][i] * mu[c] / sd[c] for i, c in enumerate(COLS)))
modele = {
    "forme": "logit(p) = b0 + a[zone] + c[zone].cos + s[zone].sin + bt.Tmax + bh.Hmin + b1.feu_veille + b7.jours_feu_7j",
    "angle_saison": "2.pi.(jour_de_l_annee - 213) / 365,25",
    "b0": b0,
    "zone": {z: (0.0 if z == "N1" else brut["zone_" + z]) for z in ZONES},
    "cos": {z: brut["saison_cos"] + (0.0 if z == "N1" else brut["zc_" + z]) for z in ZONES},
    "sin": {z: brut["saison_sin"] + (0.0 if z == "N1" else brut["zs_" + z]) for z in ZONES},
    "meteo": {c: brut[c] for c in METEO}, "activite": {c: brut[c] for c in ACT},
    "moyennes": {c: float(mu[c]) for c in METEO + ACT},
    "coefficients_standardises": {c: float(m.coef_[0][i]) for i, c in enumerate(COLS)},
    "apprentissage": "2024-2025 ; cible : au moins une détection retenue (S-NPP, NOAA-20, NOAA-21) dans la zone le jour J",
    "seuils_classes": {"faible": 0.05, "modere": 0.15, "eleve": 0.30, "tres_eleve": 0.50},
    "garde_fou": {"fenetre_jours": FENETRE, "seuil_z": SEUIL_Z},
}
json.dump(modele, open(RACINE / "recherche" / "idf_modele.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)


def tab(v):
    return "{" + ", ".join(repr(float(x)) for x in v) + "}"


java = f"""    private static final String[] IDF_ZONE = {{"N1", "N2", "N3", "N4", "N5", "N6"}};
    private static final double IDF_B0 = {b0!r};
    private static final double[] IDF_ZA = {tab(modele['zone'][z] for z in ZONES)};
    private static final double[] IDF_ZC = {tab(modele['cos'][z] for z in ZONES)};
    private static final double[] IDF_ZS = {tab(modele['sin'][z] for z in ZONES)};
    // Tmax (°C), humidité minimale (%), feu la veille (0/1), jours avec feu sur 7 jours (0 à 7)
    private static final double[] IDF_COEF = {tab([brut[c] for c in METEO + ACT])};
    private static final double[] IDF_MOY = {tab([mu[c] for c in METEO + ACT])};
"""
open(RACINE / "recherche" / "idf_constantes_java.txt", "w", encoding="utf-8").write(java)


def idf(t):
    """Même calcul que la routine FireRoutines.probabiliteFeu (sert à vérifier le déploiement)."""
    z = b0 + t.zone_code.map(modele["zone"]).values + t.zone_code.map(modele["cos"]).values * t.saison_cos.values \
        + t.zone_code.map(modele["sin"]).values * t.saison_sin.values
    for c in METEO + ACT:
        z = z + brut[c] * t[c].values
    return sigm(z)


assert np.abs(idf(d[te]) - p_idf).max() < 1e-9

# ------------------------------------------------------------------ 2. fiabilité selon l'échéance
h = prepare(pd.read_csv(VERIF / "previsions_par_echeance.csv").rename(columns={"date_cible": "date_jour"}))
h = h[h.date_jour <= FIN]
h = h.merge(d[["date_jour", "zone_code", "y", "p_clim", "tmax_c"]].rename(columns={"tmax_c": "tmax_obs"}), on=["date_jour", "zone_code"])
h["feu_veille"], h["jours_feu_7j"] = 0.0, 0.0
for e in range(8):
    msk = (h.echeance_j == e).values
    v, s = activite(h[msk], e + 1)
    h.loc[msk, "feu_veille"], h.loc[msk, "jours_feu_7j"] = v, s
h["p"] = idf(h)
h["p_sans_activite"] = proba(mod_meteo, h)
ech_res = []
for e in range(8):
    t = h[(h.echeance_j == e) & (h.annee == 2026)].sort_values(["date_jour", "zone_code"]).reset_index(drop=True)
    yy, jj = t.y.values, t.date_jour.values
    f = {"auc": lambda s: roc_auc_score(yy[s], t.p.values[s]),
         "bss": lambda s: 1 - brier_score_loss(yy[s], t.p.values[s]) / brier_score_loss(yy[s], t.p_clim.values[s])}
    ici, _ = ic_boot(yy, jj, f)
    tous = np.arange(len(t))
    ech_res.append({"echeance_j": e, "n": int(len(t)), "AUC": float(f["auc"](tous)), "AUC_IC95": ici["auc"],
                    "brier": float(brier_score_loss(yy, t.p)), "gain_brier_vs_climatologie": float(f["bss"](tous)), "gain_brier_IC95": ici["bss"],
                    "AUC_sans_activite": float(roc_auc_score(yy, t.p_sans_activite)), "brier_sans_activite": float(brier_score_loss(yy, t.p_sans_activite)),
                    "AUC_climatologie": float(roc_auc_score(yy, t.p_clim)), "brier_climatologie": float(brier_score_loss(yy, t.p_clim)),
                    "biais": float(t.p.mean() - yy.mean()), "erreur_abs_tmax": float((t.tmax_c - t.tmax_obs).abs().mean())})
R["par_echeance_2026"] = ech_res

# ------------------------------------------------------------------ 3. boucle de vérification : garde-fou de recalibrage
def correction(lp, yy):
    """Décalage du logit qui annule le biais moyen sur la fenêtre (maximum de vraisemblance à un paramètre)."""
    dl = 0.0
    for _ in range(30):
        p = sigm(lp + dl)
        dl += (yy - p).sum() / max((p * (1 - p)).sum(), 1e-9)
    return dl


def garde_fou(t, col, ech):
    """Pour chaque jour cible : biais mesuré sur les prévisions arrivées à échéance dans les FENETRE jours connus à l'émission.
    La correction n'est appliquée que si le biais dépasse SEUIL_Z écarts-types (écart-type calculé par blocs journaliers)."""
    t = t.sort_values("date_jour").reset_index(drop=True)
    lp, out, suivi = logit(t[col].values), t[col].values.copy(), []
    for j in np.sort(t.date_jour.unique()):
        fin = j - np.timedelta64(ech + 1, "D")
        app = ((t.date_jour <= fin) & (t.date_jour > fin - np.timedelta64(FENETRE, "D"))).values
        if app.sum() < 300:
            suivi.append((j, int(app.sum()), np.nan, np.nan, 0.0, False))
            continue
        pj = pd.DataFrame({"j": t.date_jour.values[app], "e": t.y.values[app] - t[col].values[app]}).groupby("j").e.sum()
        zs = pj.sum() / np.sqrt((pj ** 2).sum())
        dl = correction(lp[app], t.y.values[app])
        applique = abs(zs) >= SEUIL_Z
        if applique:
            c = (t.date_jour == j).values
            out[c] = sigm(lp[c] + dl)
        suivi.append((j, int(app.sum()), float(-pj.sum() / app.sum()), float(zs), float(dl), bool(applique)))
    return t.assign(p_corrige=out), pd.DataFrame(suivi, columns=["date_jour", "n", "biais", "z", "correction_logit", "appliquee"])


def ancien_idf(t):
    """Coefficients en production avant cette étude (calés sur le seul satellite S-NPP)."""
    MOY = [24.367441860465117, 51.18741450068399, 15.965709074327407, -0.0005992368094732673]
    ET = [7.1710289222221455, 14.745425785371205, 5.8758835458718375, 0.7073165363009393]
    CO = [0.08456287622945263, -0.327537252855788, -0.10845628002473175, 0.8606896007905525]
    ZC = dict(zip(ZONES, [0.0, 0.500754744465222, 0.8573392505456205, 0.10391843000155061, 1.2513189526489894, -1.0661078386970366]))
    z = -2.9302280096707114 + t.zone_code.map(ZC).values
    for i, v in enumerate(["tmax_c", "humidite_min_pct", "vent_max_kmh", "saison_cos"]):
        z = z + CO[i] * (t[v].values - MOY[i]) / ET[i]
    return sigm(z)


h["p_ancien"] = ancien_idf(h)
boucle_res = []
for nom, col in [("ancien indice, calé sur un seul satellite", "p_ancien"), ("IDF FireWatch recalé", "p")]:
    for e in [1, 3]:
        t2, suivi = garde_fou(h[h.echeance_j == e], col, e)
        ev = (t2.annee == 2026).values
        yy, jj, pb, pr = t2.y.values[ev], t2.date_jour.values[ev], t2[col].values[ev], t2.p_corrige.values[ev]
        ici, _ = ic_boot(yy, jj, {"d": lambda s: brier_score_loss(yy[s], pb[s]) - brier_score_loss(yy[s], pr[s])})
        s26 = suivi[suivi.date_jour.dt.year == 2026]
        boucle_res.append({"indice": nom, "echeance_j": e, "brier_sans_garde_fou": float(brier_score_loss(yy, pb)),
                           "brier_avec_garde_fou": float(brier_score_loss(yy, pr)), "reduction_brier_IC95": ici["d"],
                           "brier_climatologie": float(brier_score_loss(yy, t2.p_clim.values[ev])),
                           "biais_sans": float(pb.mean() - yy.mean()), "biais_avec": float(pr.mean() - yy.mean()),
                           "AUC_sans": float(roc_auc_score(yy, pb)), "AUC_avec": float(roc_auc_score(yy, pr)),
                           "jours_corriges_2026": int(s26.appliquee.sum()), "jours_2026": int(len(s26))})
        if e == 1:
            suivi.to_csv(VERIF / ("garde_fou_ancien_indice.csv" if col == "p_ancien" else "garde_fou_idf.csv"), index=False)
            t2[["date_jour", "zone_code", "y", col, "p_corrige"]].to_csv(
                VERIF / ("suivi_ancien_indice_j1.csv" if col == "p_ancien" else "suivi_idf_j1.csv"), index=False)
R["garde_fou"] = {"fenetre_jours": FENETRE, "seuil_z": SEUIL_Z, "resultats_2026": boucle_res}

# ------------------------------------------------------------------ 4. valeur pour la décision
dec = []
for e in [0, 1, 3, 5, 7]:
    t = h[(h.echeance_j == e) & (h.annee == 2026)]
    for per, masque in [("année 2026", np.ones(len(t), bool)), ("saison des feux (juin à octobre)", t.date_jour.dt.month.between(6, 10).values)]:
        u = t[masque]
        lig = {"echeance_j": e, "periode": per, "jours_zone_avec_feu": int(u.y.sum())}
        for nomr, col in [("IDF", "p"), ("climatologie", "p_clim")]:
            rang = (u[col] + rng.random(len(u)) * 1e-9).groupby(u.date_jour).rank(ascending=False, method="first")
            for k in [1, 2, 3]:
                lig[f"{nomr} top {k}"] = float(u.y[rang <= k].sum() / u.y.sum())
        # effort constant : surveiller les 33 % de jours-zone les plus dangereux de la période
        for nomr, col in [("IDF", "p"), ("climatologie", "p_clim")]:
            seuil = np.quantile(u[col] + rng.random(len(u)) * 1e-9, 2 / 3)
            lig[f"{nomr} tiers le plus dangereux"] = float(u.y[u[col] >= seuil].sum() / u.y.sum())
        dec.append(lig)
R["couverture_2026"] = dec

alphas = np.round(np.arange(0.02, 0.91, 0.02), 2)
val = []
for e in [1, 3, 7]:
    t = h[(h.echeance_j == e) & (h.annee == 2026)]
    yy, s = t.y.values, t.y.mean()
    for a in alphas:
        def depense(p):
            return np.mean(np.where(p >= a, a, yy))
        e_clim, e_parf = min(a, s), s * a
        val.append({"echeance_j": e, "rapport_cout_perte": float(a),
                    "valeur_IDF": float((e_clim - depense(t.p.values)) / (e_clim - e_parf)),
                    "valeur_climatologie": float((e_clim - depense(t.p_clim.values)) / (e_clim - e_parf))})
v = pd.DataFrame(val)
v.to_csv(VERIF / "valeur_cout_perte.csv", index=False)
R["valeur_cout_perte"] = {f"J+{e}": {"valeur_max_IDF": float(g.valeur_IDF.max()), "rapport_au_maximum": float(g.rapport_cout_perte[g.valeur_IDF.idxmax()]),
                                      "valeur_max_climatologie": float(g.valeur_climatologie.max()),
                                      "valeur_moyenne_IDF_0.1_0.6": float(g.valeur_IDF[g.rapport_cout_perte.between(0.1, 0.6)].mean()),
                                      "valeur_moyenne_climatologie_0.1_0.6": float(g.valeur_climatologie[g.rapport_cout_perte.between(0.1, 0.6)].mean())}
                          for e, g in v.groupby("echeance_j")}

# ------------------------------------------------------------------ 5. apport de la collecte multi-satellite
s = pd.read_sql("""SELECT dd.date_jour, z.zone_code, s.satellite_code, count(*) AS n
                   FROM dwh.f_detection f JOIN dwh.d_satellite s USING (satellite_key) JOIN dwh.d_date dd USING (date_key)
                   JOIN dwh.d_zone z USING (zone_key) WHERE f.est_retenue = 1 GROUP BY 1, 2, 3""", moteur)
s["date_jour"] = pd.to_datetime(s.date_jour)
s = s[s.date_jour <= "2026-11-02"]            # période où les trois satellites publient
pv = s.pivot_table(index=["date_jour", "zone_code"], columns="satellite_code", values="n", fill_value=0)
R["multi_satellite"] = {"periode": "2024-01-01 au 2026-11-02", "jours_zone_avec_feu": int(len(pv)),
                        "vus_par_S-NPP": int((pv["N"] > 0).sum()), "vus_par_NOAA-20": int((pv["N20"] > 0).sum()),
                        "vus_par_NOAA-21": int((pv["N21"] > 0).sum()),
                        "manques_par_S-NPP_seul": int((pv["N"] == 0).sum()), "part_manquee_par_S-NPP_seul": float((pv["N"] == 0).mean()),
                        "vus_par_un_seul_satellite": int(((pv > 0).sum(axis=1) == 1).sum()),
                        "detections_retenues": {k: int(x) for k, x in pv.sum().items()}}

# ------------------------------------------------------------------ séries pour l'entrepôt, les figures et le tableau de bord
sortie = h[["zone_code", "date_jour", "echeance_j", "tmax_c", "humidite_min_pct", "vent_max_kmh", "feu_veille", "jours_feu_7j", "p"]].copy()
sortie["date_emission"] = sortie.date_jour - pd.to_timedelta(sortie.echeance_j, unit="D")
sortie["probabilite_feu"] = sortie.p.round(4)
sortie = sortie.rename(columns={"date_jour": "date_cible"}).drop(columns="p")
sortie.to_csv(VERIF / "previsions_idf_reconstituees.csv", index=False, date_format="%Y-%m-%d")
h[h.annee == 2026][["date_jour", "zone_code", "echeance_j", "p", "p_sans_activite", "p_clim", "y"]].to_csv(VERIF / "idf_par_echeance_2026.csv", index=False)
pd.DataFrame({"date_jour": d.date_jour[te], "zone_code": d.zone_code[te], "y": y, **{k: v for k, v in sc.items()}}).to_csv(VERIF / "test_2026.csv", index=False)
d[["date_jour", "zone_code", "y", "feu_veille", "jours_feu_7j"]].assign(p_idf=idf(d)).to_csv(VERIF / "idf_reference_python.csv", index=False)
json.dump(R, open(RACINE / "recherche" / "resultats_etude.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)


def arr(o):
    if isinstance(o, float):
        return round(o, 3)
    if isinstance(o, dict):
        return {k: arr(x) for k, x in o.items()}
    if isinstance(o, list):
        return [arr(x) for x in o]
    return o


sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(arr(R), ensure_ascii=False))
print(java)
