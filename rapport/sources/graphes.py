import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, roc_auc_score
from sklearn.linear_model import LogisticRegression
from sqlalchemy import create_engine
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#E3E1DC", "grid.linewidth": .6, "axes.edgecolor": "#8A9199", "figure.dpi": 150})
ACC, NEU, EAU = "#B4441B", "#8A9199", "#3B7E8C"
OUT = "/home/claude/rapport/img/graphes/"
E = create_engine("postgresql+psycopg2://neon_user:x@127.0.0.1:5432/neon_test")

# 1. détections retenues par mois et par année
m = pd.read_sql("SELECT annee, mois, count(*) n FROM dwh.v_detection_retenue GROUP BY 1,2", E)
p = m.pivot(index="mois", columns="annee", values="n").reindex(range(1, 13)).fillna(0)
fig, ax = plt.subplots(figsize=(6.4, 2.8))
cols = {2024: "#C9CDD2", 2025: NEU, 2026: ACC}
w = .27
for i, a in enumerate(sorted(p.columns)):
    ax.bar(np.arange(1, 13) + (i - 1) * w, p[a], w * .92, color=cols[a], label=str(a))
ax.set_xticks(range(1, 13), ["janv", "févr", "mars", "avr", "mai", "juin", "juil", "août", "sept", "oct", "nov", "déc"])
ax.set_ylabel("détections retenues"); ax.legend(frameon=False, ncol=3, loc="upper left")
fig.tight_layout(); fig.savefig(OUT + "detections_mois.pdf"); plt.close(fig)

# 2. devenir des détections brutes
q = pd.read_sql("""SELECT CASE WHEN est_retenue = 1 THEN 'Retenues (feux de végétation)'
                               WHEN NOT est_dans_pays THEN 'Hors du pays (R12)'
                               WHEN type_infere THEN 'Source fixe déduite (R9)'
                               WHEN type_point = 2 THEN 'Source terrestre fixe (NASA)'
                               WHEN type_point = 3 THEN 'En mer' ELSE 'Autre' END motif, count(*) n
                   FROM dwh.f_detection GROUP BY 1 ORDER BY 2""", E)
fig, ax = plt.subplots(figsize=(6.4, 2.4))
ax.barh(q.motif, q.n, color=[ACC if "Retenues" in s else NEU for s in q.motif], height=.6)
for y, v in enumerate(q.n): ax.text(v + 40, y, f"{v:,}".replace(",", " "), va="center", fontsize=8)
ax.set_xlabel("détections"); ax.grid(axis="y", visible=False); ax.set_xlim(0, q.n.max() * 1.15)
fig.tight_layout(); fig.savefig(OUT + "devenir_detections.pdf"); plt.close(fig)

# 3. courbes ROC 2026
d = pd.read_sql("""SELECT date_jour, zone_code, statut_meteo, tmax_c::float8 tmax_c, humidite_min_pct::float8 humidite_min_pct,
                          vent_max_kmh::float8 vent_max_kmh, score_vigilance, indice_hdw::float8 indice_hdw, nb_detections
                   FROM dwh.v_jour_zone WHERE date_jour <= '2026-11-23'""", E)
d["date_jour"] = pd.to_datetime(d.date_jour); d["y"] = (d.nb_detections > 0).astype(int)
fw = pd.read_csv("/home/claude/FireWatchBI/recherche/fwi_calcule.csv", parse_dates=["date_jour"])
d = d.merge(fw, on=["date_jour", "zone_code"])
d["saison_cos"] = np.cos(2 * np.pi * (d.date_jour.dt.dayofyear - 213) / 365.25)
Z = []
for z in ["N2", "N3", "N4", "N5", "N6"]:
    d["zone_" + z] = (d.zone_code == z).astype(int); Z.append("zone_" + z)
tr, te = d.date_jour.dt.year <= 2025, d.date_jour.dt.year == 2026
def lp(cols):
    mu, sd = d.loc[tr, cols].mean(), d.loc[tr, cols].std().replace(0, 1)
    X = (d[cols] - mu) / sd
    return LogisticRegression(max_iter=3000).fit(X[tr], d.y[tr]).predict_proba(X[te])[:, 1]
sc = {"IDF FireWatch": (lp(["tmax_c", "humidite_min_pct", "vent_max_kmh", "saison_cos"] + Z), ACC, "-"),
      "FWI calibré": (lp(["fwi", "saison_cos"] + Z), EAU, "-"),
      "Indice HDW": (d.loc[te, "indice_hdw"], NEU, "--"),
      "FWI brut": (d.loc[te, "fwi"], "#C9CDD2", "--"),
      "Score de vigilance": (d.loc[te, "score_vigilance"].astype(float), "#5C6670", ":")}
y = d.loc[te, "y"]
fig, ax = plt.subplots(figsize=(4.2, 3.6))
for k, (s, c, ls) in sc.items():
    f, t, _ = roc_curve(y, s); ax.plot(f, t, color=c, ls=ls, lw=2 if k == "IDF FireWatch" else 1.4, label=f"{k} ({roc_auc_score(y, s):.3f})".replace(".", ","))
ax.plot([0, 1], [0, 1], color="#E3E1DC", lw=1)
ax.set_xlabel("taux de fausses alertes"); ax.set_ylabel("part des jours à feu détectés"); ax.legend(frameon=False, fontsize=7, loc="lower right")
fig.tight_layout(); fig.savefig(OUT + "roc_2026.pdf"); plt.close(fig)

# 4. fiabilité par classe (2026)
pidf = sc["IDF FireWatch"][0]
t = pd.DataFrame({"p": pidf, "y": y.values}); t["c"] = pd.cut(t.p, [0, .05, .15, .3, .5, 1], labels=["très faible", "faible", "modéré", "élevé", "très élevé"])
g = t.groupby("c", observed=True).agg(n=("y", "size"), a=("p", "mean"), o=("y", "mean"))
fig, ax = plt.subplots(figsize=(4.2, 3.6))
ax.plot([0, .7], [0, .7], color="#E3E1DC", lw=1)
ax.plot(g.a * 100, g.o * 100, "-o", color=ACC, ms=6)
for c, r in g.iterrows(): ax.annotate(f"{c}\n(n={r.n})", (r.a * 100, r.o * 100), textcoords="offset points", xytext=(6, -14), fontsize=7)
ax.set_xlabel("probabilité annoncée (%)"); ax.set_ylabel("fréquence observée (%)"); ax.set_xlim(0, 70); ax.set_ylim(0, 70)
fig.tight_layout(); fig.savefig(OUT + "fiabilite_2026.pdf"); plt.close(fig)
print(g)

# 5. validation par année
ev = json.load(open("/home/claude/FireWatchBI/recherche/evaluation_idf.json"))
lo = pd.DataFrame(ev["validation_par_annee"]).set_index("annee_test")
keys = [("Score de vigilance (0-4)", "#5C6670"), ("Indice HDW", NEU), ("FWI canadien (brut)", "#C9CDD2"), ("FWI calibré (FWI + saison + zone)", EAU), ("IDF FireWatch", ACC)]
fig, ax = plt.subplots(figsize=(6.4, 2.8)); w = .16
for i, (k, c) in enumerate(keys):
    ax.bar(np.arange(3) + (i - 2) * w, lo[k], w * .92, color=c, label=k.replace(" (FWI + saison + zone)", ""))
ax.set_xticks(range(3), [f"test {a}" for a in lo.index]); ax.set_ylim(.5, .9); ax.set_ylabel("AUC")
ax.legend(frameon=False, ncol=3, fontsize=7, loc="upper left"); fig.tight_layout(); fig.savefig(OUT + "validation_annees.pdf"); plt.close(fig)

# 6. coefficients du modèle
mo = json.load(open("/home/claude/FireWatchBI/recherche/idf_modele.json"))
lab = {"tmax_c": "Température max.", "humidite_min_pct": "Humidité min.", "vent_max_kmh": "Vent max.", "saison_cos": "Saisonnalité"}
co = pd.Series({lab[k]: v["coef"] for k, v in mo["variables"].items()}).sort_values()
fig, ax = plt.subplots(figsize=(4.2, 2.4))
ax.barh(co.index, co.values, color=[ACC if v > 0 else EAU for v in co.values], height=.55); ax.axvline(0, color=NEU, lw=.8)
ax.set_xlabel("coefficient standardisé (log-cote)"); ax.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig(OUT + "coefficients_idf.pdf"); plt.close(fig)
print("ok")
