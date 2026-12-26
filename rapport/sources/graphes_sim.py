import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#E3E1DC", "grid.linewidth": .6, "axes.edgecolor": "#8A9199"})
E = create_engine("postgresql+psycopg2://neon_user:x@127.0.0.1:5432/neon_test")
COUL = {"OBS": "#257DE0", "VENT_FORT": "#F47230", "VENT_TRES_FORT": "#EE7FAC", "CANICULE": "#F2A600", "HUMIDE": "#00B894"}
p = pd.read_sql("""SELECT scenario_code, scenario_libelle, indice_pas, surface_depuis_depart_ha::float8 s FROM dwh.v_simulation_pas
                   WHERE execution_code LIKE 'SIM-20240702-N2-%%' ORDER BY indice_pas""", E)
fig, ax = plt.subplots(figsize=(6.2, 2.8))
for s in ["OBS", "VENT_FORT", "VENT_TRES_FORT", "CANICULE", "HUMIDE"]:
    g = p[p.scenario_code == s]
    ax.plot(g.indice_pas, g.s, "-o", ms=4, color=COUL[s], lw=2, ls="--" if s == "OBS" else "-", label=g.scenario_libelle.iloc[0])
ax.set_xlabel("jour simulé"); ax.set_ylabel("surface cumulée (ha)"); ax.legend(frameon=False, ncol=3, fontsize=7, loc="center right")
fig.tight_layout(); fig.savefig("/home/claude/rapport/img/graphes/scenarios_20240702.pdf")
print(p.groupby("scenario_code").s.max())

sh = pd.read_sql("""SELECT s.scenario_code, s.libelle variable, avg(s.abs_shap_ha)::float8 m
                    FROM dwh.v_simulation_shap s GROUP BY 1,2""", E)
piv = sh.pivot(index="variable", columns="scenario_code", values="m").fillna(0)
piv = piv.loc[piv.mean(axis=1).sort_values().index]
import numpy as np
fig, ax = plt.subplots(figsize=(6.2, 3.0)); w = .16
ordre = [c for c in ["OBS", "VENT_FORT", "VENT_TRES_FORT", "CANICULE", "HUMIDE"] if c in piv.columns]
lib = {"OBS": "Météo observée", "VENT_FORT": "Vent fort", "VENT_TRES_FORT": "Vent très fort", "CANICULE": "Canicule et air sec", "HUMIDE": "Après la pluie"}
for i, c in enumerate(ordre):
    ax.barh(np.arange(len(piv)) + (i - 2) * w, piv[c], w * .92, color=COUL[c], label=lib[c])
ax.set_yticks(range(len(piv)), piv.index); ax.set_xlabel("|SHAP| moyen (hectares au jour 1)"); ax.grid(axis="y", visible=False)
ax.legend(frameon=False, fontsize=7, loc="lower right")
fig.tight_layout(); fig.savefig("/home/claude/rapport/img/graphes/shap_scenarios.pdf")
print(piv.round(0))
