"""Évaluation approfondie de l'Indice de Danger FireWatch (IDF).

1. Comparaison au Fire Weather Index canadien (FWI, Van Wagner 1987), recalculé jour par jour et par zone
   à partir des valeurs quotidiennes de l'entrepôt (Tmax, humidité minimale, vent maximal, pluie sur 24 h).
2. Intervalles de confiance à 95 % de l'AUC par bootstrap (2 000 tirages, rééchantillonnage par jour).
3. Validation croisée par année (on apprend sur deux années, on teste sur la troisième).
"""
import json, math, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sqlalchemy import create_engine

URL = sys.argv[1] if len(sys.argv) > 1 else "postgresql+psycopg2://neon_user:x@127.0.0.1:5432/neon_test"
d = pd.read_sql("""SELECT date_jour, zone_code, statut_meteo, tmax_c, humidite_min_pct, pluie_mm, vent_max_kmh,
                          score_vigilance, indice_hdw, nb_detections, probabilite_feu
                   FROM dwh.v_jour_zone ORDER BY zone_code, date_jour""", create_engine(URL))
d = d[d.statut_meteo != "PREVISION"].copy()
for c in ["tmax_c", "humidite_min_pct", "pluie_mm", "vent_max_kmh", "indice_hdw", "probabilite_feu"]:
    d[c] = d[c].astype(float)
d["date_jour"] = pd.to_datetime(d.date_jour)
d["annee"] = d.date_jour.dt.year
d["y"] = (d.nb_detections > 0).astype(int)
d = d[d.date_jour <= "2026-11-23"]          # réanalyse ERA5 seulement (les jours modélisés récents sont exclus)

# ---------------------------------------------------------------- FWI canadien (Van Wagner 1987 ; Wang et al. 2015)
EL = [6.5, 7.5, 9.0, 12.8, 13.9, 13.9, 12.4, 10.9, 9.4, 8.0, 7.0, 6.0]
FL = [-1.6, -1.6, -1.6, 0.9, 3.8, 5.8, 6.4, 5.0, 2.4, 0.4, -1.6, -1.6]

def ffmc_j(f0, T, H, W, r):
    mo = 147.2 * (101 - f0) / (59.5 + f0)
    if r > 0.5:
        rf = r - 0.5
        mo += 42.5 * rf * math.exp(-100 / (251 - mo)) * (1 - math.exp(-6.93 / rf)) + (0.0015 * (mo - 150) ** 2 * math.sqrt(rf) if mo > 150 else 0)
        mo = min(mo, 250)
    ed = 0.942 * H ** 0.679 + 11 * math.exp((H - 100) / 10) + 0.18 * (21.1 - T) * (1 - math.exp(-0.115 * H))
    if mo > ed:
        ko = 0.424 * (1 - (H / 100) ** 1.7) + 0.0694 * math.sqrt(W) * (1 - (H / 100) ** 8)
        m = ed + (mo - ed) * 10 ** (-ko * 0.581 * math.exp(0.0365 * T))
    else:
        ew = 0.618 * H ** 0.753 + 10 * math.exp((H - 100) / 10) + 0.18 * (21.1 - T) * (1 - math.exp(-0.115 * H))
        if mo < ew:
            k1 = 0.424 * (1 - ((100 - H) / 100) ** 1.7) + 0.0694 * math.sqrt(W) * (1 - ((100 - H) / 100) ** 8)
            m = ew - (ew - mo) * 10 ** (-k1 * 0.581 * math.exp(0.0365 * T))
        else:
            m = mo
    return min(max(59.5 * (250 - m) / (147.2 + m), 0), 101)

def dmc_j(p0, T, H, r, mois):
    T = max(T, -1.1)
    rk = 1.894 * (T + 1.1) * (100 - H) * EL[mois - 1] * 1e-4
    if r > 1.5:
        rw = 0.92 * r - 1.27
        wmi = 20 + math.exp(5.6348 - p0 / 43.43)
        b = 100 / (0.5 + 0.3 * p0) if p0 <= 33 else (14 - 1.3 * math.log(p0) if p0 <= 65 else 6.2 * math.log(p0) - 17.2)
        wmr = wmi + 1000 * rw / (48.77 + b * rw)
        pr = max(43.43 * (5.6348 - math.log(wmr - 20)), 0)
    else:
        pr = p0
    return max(pr + rk, 0)

def dc_j(d0, T, r, mois):
    T = max(T, -2.8)
    pe = max((0.36 * (T + 2.8) + FL[mois - 1]) / 2, 0)
    if r > 2.8:
        rw = 0.83 * r - 1.27
        dr = max(d0 - 400 * math.log(1 + 3.937 * rw / (800 * math.exp(-d0 / 400))), 0)
    else:
        dr = d0
    return max(dr + pe, 0)

def isi_bui_fwi(ffmc, dmc, dc, W):
    fm = 147.2 * (101 - ffmc) / (59.5 + ffmc)
    isi = 19.115 * math.exp(-0.1386 * fm) * (1 + fm ** 5.31 / 4.93e7) * math.exp(0.05039 * W)
    if dmc == 0 and dc == 0:
        bui = 0
    elif dmc <= 0.4 * dc:
        bui = 0.8 * dc * dmc / (dmc + 0.4 * dc)
    else:
        bui = max(dmc - (1 - 0.8 * dc / (dmc + 0.4 * dc)) * (0.92 + (0.0114 * dmc) ** 1.7), 0)
    bb = 0.1 * isi * (0.626 * bui ** 0.809 + 2 if bui <= 80 else 1000 / (25 + 108.64 * math.exp(-0.023 * bui)))
    fwi = bb if bb <= 1 else math.exp(2.72 * (0.434 * math.log(bb)) ** 0.647)
    return isi, bui, fwi

lignes = []
for z, g in d.groupby("zone_code"):
    f, p, c = 85.0, 6.0, 15.0                     # valeurs de démarrage standard au 1er janvier 2024
    for r in g.itertuples():
        H = min(max(r.humidite_min_pct, 0), 100)
        f = ffmc_j(f, r.tmax_c, H, r.vent_max_kmh, r.pluie_mm)
        p = dmc_j(p, r.tmax_c, H, r.pluie_mm, r.date_jour.month)
        c = dc_j(c, r.tmax_c, r.pluie_mm, r.date_jour.month)
        isi, bui, fwi = isi_bui_fwi(f, p, c, r.vent_max_kmh)
        lignes.append((r.Index, f, p, c, isi, bui, fwi))
fw = pd.DataFrame(lignes, columns=["i", "ffmc", "dmc", "dc", "isi", "bui", "fwi"]).set_index("i")
d = d.join(fw)

# ---------------------------------------------------------------- modèles comparés
ZONES = ["N1", "N2", "N3", "N4", "N5", "N6"]
d["saison_cos"] = np.cos(2 * np.pi * (d.date_jour.dt.dayofyear - 213) / 365.25)
for z in ZONES[1:]:
    d["zone_" + z] = (d.zone_code == z).astype(int)
ZCOLS = ["zone_" + z for z in ZONES[1:]]
VARS_IDF = ["tmax_c", "humidite_min_pct", "vent_max_kmh", "saison_cos"]

def logit_proba(cols, tr, te):
    mu, sd = d.loc[tr, cols].mean(), d.loc[tr, cols].std().replace(0, 1)
    X = (d[cols] - mu) / sd
    m = LogisticRegression(C=1.0, max_iter=3000).fit(X[tr], d.y[tr])
    return m.predict_proba(X[te])[:, 1]

def scores(tr, te):
    return {
        "Score de vigilance (0-4)": d.loc[te, "score_vigilance"].values.astype(float),
        "Indice HDW": d.loc[te, "indice_hdw"].values,
        "FWI canadien (brut)": d.loc[te, "fwi"].values,
        "FWI calibré (FWI + saison + zone)": logit_proba(["fwi", "saison_cos"] + ZCOLS, tr, te),
        "IDF FireWatch": logit_proba(VARS_IDF + ZCOLS, tr, te),
    }

tr, te = d.annee <= 2025, d.annee == 2026
sc = scores(tr, te)
y = d.loc[te, "y"].values
jours = d.loc[te, "date_jour"].values
uj = np.unique(jours); idx = {j: np.where(jours == j)[0] for j in uj}
rng = np.random.default_rng(42)
B = 2000
boot = {k: [] for k in sc}; diff_fwi, diff_hdw = [], []
for _ in range(B):
    tir = np.concatenate([idx[j] for j in rng.choice(uj, len(uj), replace=True)])
    if y[tir].min() == y[tir].max():
        continue
    a = {k: roc_auc_score(y[tir], v[tir]) for k, v in sc.items()}
    for k in sc:
        boot[k].append(a[k])
    diff_fwi.append(a["IDF FireWatch"] - a["FWI calibré (FWI + saison + zone)"])
    diff_hdw.append(a["IDF FireWatch"] - a["Indice HDW"])
res = []
for k, v in sc.items():
    lo, hi = np.percentile(boot[k], [2.5, 97.5])
    res.append({"indicateur": k, "AUC": round(roc_auc_score(y, v), 3), "IC95_bas": round(lo, 3), "IC95_haut": round(hi, 3)})
res = pd.DataFrame(res)
print("=== Test 2026 (", int(te.sum()), "jours-zone, taux de feu", round(y.mean(), 3), ")")
print(res.to_string(index=False))
dl, dh = np.percentile(diff_fwi, [2.5, 97.5]); hl, hh = np.percentile(diff_hdw, [2.5, 97.5])
print(f"Écart d'AUC IDF - FWI calibré : {np.mean(diff_fwi):+.3f} [IC95 {dl:+.3f} ; {dh:+.3f}]")
print(f"Écart d'AUC IDF - HDW        : {np.mean(diff_hdw):+.3f} [IC95 {hl:+.3f} ; {hh:+.3f}]")

# ---------------------------------------------------------------- validation croisée par année
lo_res = []
for a in [2024, 2025, 2026]:
    tr_a, te_a = d.annee != a, d.annee == a
    s = scores(tr_a, te_a); ya = d.loc[te_a, "y"].values
    lo_res.append({"annee_test": a, **{k: round(roc_auc_score(ya, v), 3) for k, v in s.items()}, "taux_feu": round(ya.mean(), 3)})
lo = pd.DataFrame(lo_res)
print("=== Validation croisée par année")
print(lo.to_string(index=False))

json.dump({"test_2026": res.to_dict(orient="records"),
           "ecart_idf_fwi": {"moyenne": float(np.mean(diff_fwi)), "ic95": [float(dl), float(dh)]},
           "ecart_idf_hdw": {"moyenne": float(np.mean(diff_hdw)), "ic95": [float(hl), float(hh)]},
           "validation_par_annee": lo.to_dict(orient="records"), "bootstrap": B},
          open("/home/claude/FireWatchBI/recherche/evaluation_idf.json", "w"), indent=2, ensure_ascii=False)
d[["date_jour", "zone_code", "ffmc", "dmc", "dc", "isi", "bui", "fwi"]].to_csv("/home/claude/FireWatchBI/recherche/fwi_calcule.csv", index=False)
