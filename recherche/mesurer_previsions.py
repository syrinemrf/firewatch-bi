"""Mesures de 2026 sur les prévisions reconstituées recalculées (recalculer_previsions.py), J+1 à J+7.

Mêmes définitions que recherche/etude_idf.py (gain, garde-fou, couverture, coût/perte) ; seule la probabilité change.
Le jour même (J+0) n'est pas mesuré. Lecture de fichiers seulement, aucune connexion à la base.
Usage : python recherche/mesurer_previsions.py   ->   recherche/resultats_previsions.json et data/verification/*.csv
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

V = Path(__file__).resolve().parent.parent / "data" / "verification"
FENETRE, SEUIL_Z = 180, 3.0
p = pd.read_csv(V / "previsions_idf_reconstituees.csv", parse_dates=["date_cible"])
ref = pd.read_csv(V / "idf_reference_python.csv", parse_dates=["date_jour"])[["date_jour", "zone_code", "y"]]
clim = pd.read_csv(V / "idf_par_echeance_2026.csv", parse_dates=["date_jour"])[["zone_code", "date_jour", "p_clim"]].drop_duplicates(["zone_code", "date_jour"])
h = p.rename(columns={"date_cible": "date_jour", "probabilite_feu": "p"}).merge(ref, on=["date_jour", "zone_code"])
h = h[h.echeance_j >= 1].merge(clim, on=["zone_code", "date_jour"], how="left")
t26 = h[h.date_jour.dt.year == 2026]
assert t26.p_clim.notna().all()
rng, R = np.random.default_rng(42), {}

R["par_echeance_2026"] = []
for e, g in t26.groupby("echeance_j"):
    y, a, c = g.y.values, (g.p - g.y) ** 2, (g.p_clim - g.y) ** 2
    blocs = list(g.reset_index(drop=True).groupby("date_jour").indices.values())
    sj = pd.DataFrame({"j": g.date_jour, "a": a, "c": c}).groupby("j")[["a", "c"]].sum().values
    bs, au = [], []
    for _ in range(10):        # 20 000 tirages : avec 1 000, les bornes bougent de plusieurs dixièmes
        i = rng.integers(0, len(sj), (2000, len(sj)))
        bs.append(1 - sj[i, 0].sum(1) / sj[i, 1].sum(1))
    bs = np.concatenate(bs)
    for _ in range(1000):
        i = np.concatenate([blocs[k] for k in rng.integers(0, len(blocs), len(blocs))])
        r = pd.Series(g.p.values[i]).rank().values
        n1 = y[i].sum()
        au.append((r[y[i] == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(i) - n1)))
    R["par_echeance_2026"].append({"echeance_j": int(e), "n": len(g), "AUC": roc_auc_score(y, g.p), "AUC_IC95": list(np.percentile(au, [2.5, 97.5])),
        "brier": a.mean(), "brier_climatologie": c.mean(), "gain_brier_vs_climatologie": 1 - a.mean() / c.mean(),
        "gain_brier_IC95": list(np.percentile(bs, [2.5, 97.5])), "biais": g.p.mean() - y.mean()})

j1 = t26[t26.echeance_j == 1]
cl = pd.cut(j1.p, [0, .05, .15, .3, .5, 1.01], labels=["très faible", "faible", "modéré", "élevé", "très élevé"], right=False)
R["fiabilite_par_classe_j1"] = [{"classe": k, "n": len(g), "annonce": g.p.mean(), "observe": g.y.mean()} for k, g in j1.groupby(cl, observed=False)]

# Garde-fou à J+1 : biais sur les 180 jours connus à l'émission, avec les prévisions recalculées
g1, suivi = h[h.echeance_j == 1].sort_values("date_jour"), []
for j in np.sort(g1.date_jour.unique()):
    fin = j - np.timedelta64(2, "D")
    w = g1[(g1.date_jour <= fin) & (g1.date_jour > fin - np.timedelta64(FENETRE, "D"))]
    if len(w) < 300:
        suivi.append((j, len(w), np.nan, np.nan, False))
        continue
    s = (w.y - w.p).groupby(w.date_jour).sum()
    z = s.sum() / np.sqrt((s ** 2).sum())
    suivi.append((j, len(w), -s.sum() / len(w), z, abs(z) >= SEUIL_Z))
s = pd.DataFrame(suivi, columns=["date_jour", "n", "biais", "z", "appliquee"])
s.to_csv(V / "garde_fou_idf.csv", index=False, date_format="%Y-%m-%d", lineterminator="\n")
s26 = s[s.date_jour.dt.year == 2026]
R["garde_fou_idf_j1"] = {"jours": len(s26), "jours_corriges": int(s26.appliquee.sum()), "z_max": s26.z.abs().max(),
                         "biais_min": s26.biais.min(), "biais_max": s26.biais.max()}

# Couverture à J+1, année entière
# (les ex æquo de la climatologie, 46 valeurs distinctes seulement, sont comptés au prorata : même nombre de jours-zone surveillés pour les deux)
def tiers(q, y):
    u, inv = np.unique(-q, return_inverse=True)
    nb, feux = np.bincount(inv), np.bincount(inv, weights=y)
    pris = np.clip(len(q) / 3 - (np.cumsum(nb) - nb), 0, nb)
    return (feux * pris / nb).sum() / y.sum()


def trois(q, g):
    n = 0
    for _, x in g.assign(q=q).groupby("date_jour"):
        sup, ega = (x.q.values[:, None] < x.q.values[None, :]).sum(1), (x.q.values[:, None] == x.q.values[None, :]).sum(1)
        n += (x.y.values * np.clip((3 - sup) / ega, 0, 1)).sum()
    return n / g.y.sum()


j1 = j1.reset_index(drop=True)
blocs, ec = list(j1.groupby("date_jour").indices.values()), []
for _ in range(1000):
    i = np.concatenate([blocs[k] for k in rng.integers(0, len(blocs), len(blocs))])
    ec.append(tiers(j1.p.values[i], j1.y.values[i]) - tiers(j1.p_clim.values[i], j1.y.values[i]))
R["couverture_j1"] = {nom: {"tiers le plus dangereux": tiers(j1[col].values, j1.y.values), "trois zones par jour": trois(j1[col], j1)}
                      for nom, col in (("IDF", "p"), ("climatologie", "p_clim"))}
R["couverture_j1"]["ecart_tiers_IC95"] = list(np.percentile(ec, [2.5, 97.5]))

val = []
for e in (1, 3, 7):
    g = t26[t26.echeance_j == e]
    y, f = g.y.values, g.y.mean()
    for a in np.round(np.arange(0.02, 0.91, 0.02), 2):
        d = lambda q: np.where(q >= a, a, y).mean()
        cl0, pf = min(a, f), f * a
        val.append({"echeance_j": e, "rapport_cout_perte": a, "valeur_IDF": (cl0 - d(g.p.values)) / (cl0 - pf), "valeur_climatologie": (cl0 - d(g.p_clim.values)) / (cl0 - pf)})
v = pd.DataFrame(val)
v.to_csv(V / "valeur_cout_perte.csv", index=False, lineterminator="\n")
m = v[v.echeance_j == 1]
u = m[m.rapport_cout_perte.between(.1, .6)]
R["valeur_cout_perte_j1"] = {k: {"max": m[f"valeur_{k}"].max(), "moyenne_0.1_0.6": u[f"valeur_{k}"].mean()} for k in ("IDF", "climatologie")}

R = json.loads(json.dumps(R, default=float))
json.dump(R, open(Path(__file__).parent / "resultats_previsions.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
for x in R["par_echeance_2026"]:
    print(f"J+{x['echeance_j']} n={x['n']} AUC={x['AUC']:.3f} {x['AUC_IC95'][0]:.3f}-{x['AUC_IC95'][1]:.3f} Brier={x['brier']:.4f} gain={x['gain_brier_vs_climatologie']:.1%} "
          f"[{x['gain_brier_IC95'][0]:.1%} ; {x['gain_brier_IC95'][1]:.1%}] biais={x['biais']:+.1%}")
print(json.dumps({k: x for k, x in R.items() if k != "par_echeance_2026"}, ensure_ascii=False, indent=0))
