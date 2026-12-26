# -*- coding: utf-8 -*-
"""Devenir des détections brutes après les règles de qualité (base de test, table dwh.f_detection)."""
import matplotlib.ticker
from _commun import *

sql = """SELECT CASE WHEN est_retenue = 1 THEN 'retenue'
                     WHEN NOT est_dans_pays THEN 'hors'
                     WHEN type_point = 2 AND type_infere THEN 'fixe_r9'
                     WHEN type_point = 2 THEN 'fixe_nasa'
                     ELSE 'mer' END, count(*) FROM dwh.f_detection GROUP BY 1"""
n = {k: int(v) for k, v in requete(sql)}
total = sum(n.values())
lignes = [
    ("Retenues : feux de végétation\nsitués en Tunisie", n["retenue"], OLIVE),
    ("Écartées : source fixe signalée\npar la NASA (type 2)", n["fixe_nasa"], ARDOISE),
    ("Écartées : hors du contour\nde la Tunisie (règle R12)", n["hors"], SARCELLE),
    ("Écartées : source fixe reconnue\nen temps réel (règle R9)", n["fixe_r9"], PRUNE),
    ("Écartées : point en mer\nou hors terre (type 3)", n["mer"], SABLE),
]
fig, ax = plt.subplots(figsize=(12, 5.4))
y = range(len(lignes))[::-1]
ax.barh(list(y), [v for _, v, _ in lignes], color=[c for _, _, c in lignes], height=0.66)
for yi, (_, v, _) in zip(y, lignes):
    ax.text(v + total * 0.008, yi, f"{milliers(v)}  ({100 * v / total:.1f} %)".replace(".", ","), va="center", fontsize=13, fontweight="bold")
ax.set_yticks(list(y))
ax.set_yticklabels([t for t, _, _ in lignes], fontsize=12.5)
ax.set_xlim(0, n["retenue"] * 1.22)
ax.set_xlabel(f"Nombre de détections (total : {milliers(total)} détections brutes)")
ax.xaxis.grid(True, color="#DDD8D0", linewidth=0.8)
ax.set_axisbelow(True)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: milliers(v)))
ax.spines["left"].set_visible(False)
ax.tick_params(axis="y", length=0)
fig.savefig(ICI / "devenir_detections.png")
print(n, total)
