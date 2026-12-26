# -*- coding: utf-8 -*-
"""Détections retenues par mois et par satellite (base de test, vue dwh.v_detection_retenue)."""
import numpy as np
import matplotlib.ticker
from _commun import *

lignes = requete("SELECT annee, mois, satellite, count(*) FROM dwh.v_detection_retenue GROUP BY 1, 2, 3 ORDER BY 1, 2, 3")
sats = [("Suomi NPP", MARINE), ("NOAA-20", SARCELLE), ("NOAA-21", BRIQUE)]
mois = [(a, m) for a in (2024, 2025, 2026) for m in range(1, 13)]
val = {s: np.zeros(len(mois)) for s, _ in sats}
for a, m, s, n in lignes:
    val[s][mois.index((int(a), int(m)))] = int(n)

fig, ax = plt.subplots(figsize=(13, 5.6))
x = np.arange(len(mois))
bas = np.zeros(len(mois))
for s, c in sats:
    ax.bar(x, val[s], bottom=bas, color=c, width=0.82, label=f"{s} ({milliers(val[s].sum())})")
    bas += val[s]
hauts = set(int(i) for i in np.argsort(bas)[-4:])
for i in hauts:      # un pic encadré par deux barres étiquetées plus hautes n'est pas étiqueté (chevauchement)
    if any(j in hauts and bas[j] > bas[i] for j in (i - 1, i + 1)):
        continue
    ax.text(i, bas[i] + 40, milliers(bas[i]), ha="center", va="bottom", fontsize=11.5, fontweight="bold")
noms = "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split()
ax.set_xticks(x)
ax.set_xticklabels([noms[m - 1] for _, m in mois], rotation=90, fontsize=11)
for k, a in enumerate((2024, 2025, 2026)):
    ax.text(k * 12 + 5.5, -0.235, str(a), transform=ax.get_xaxis_transform(), ha="center", fontsize=14, fontweight="bold")
    if k:
        ax.axvline(k * 12 - 0.5, color=ARDOISE, linewidth=0.8, linestyle=":")
ax.set_ylabel("Détections retenues")
ax.set_xlim(-0.7, len(mois) - 0.3)
ax.set_ylim(0, bas.max() * 1.12)
ax.yaxis.grid(True, color="#DDD8D0", linewidth=0.8)
ax.set_axisbelow(True)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: milliers(v)))
ax.legend(title="Satellite (total retenu)", frameon=False, loc="upper left", fontsize=12, title_fontsize=12)
fig.savefig(ICI / "detections_mois_satellite.png")
print({s: int(v.sum()) for s, v in val.items()}, int(bas.sum()))
