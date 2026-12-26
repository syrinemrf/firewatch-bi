# -*- coding: utf-8 -*-
"""Carte des six zones d'analyse et des détections retenues (base de test) sur le contour geoBoundaries."""
import json
import math
import matplotlib.ticker
from _commun import *

NOMS = {"N1": "Jendouba sud", "N2": "Béja", "N3": "Nabeul ouest", "N4": "Jendouba nord", "N5": "Bizerte", "N6": "Cap Bon"}
COUL = {"N1": BRIQUE, "N2": SARCELLE, "N3": MARINE, "N4": OLIVE, "N5": PRUNE, "N6": SABLE}
zones = requete("SELECT zone_code, latitude_meteo, longitude_meteo FROM dwh.d_zone ORDER BY 1")
det = requete("SELECT zone_code, latitude, longitude FROM dwh.v_detection_retenue")
nb = {z: sum(1 for d in det if d[0] == z) for z in NOMS}
geo = json.loads((ICI.parents[3] / "data" / "raw" / "geographie" / "geoboundaries_TUN_ADM0.geojson").read_text(encoding="utf-8"))
g = geo["features"][0]["geometry"]
polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]

fig, ax = plt.subplots(figsize=(13, 7.2))
ax.set_facecolor("#E4EEF1")
for p in polys:
    xs, ys = zip(*p[0])
    ax.fill(xs, ys, color=FOND, zorder=1)
    ax.plot(xs, ys, color=ARDOISE, linewidth=1.3, zorder=2)
for z in NOMS:
    pts = [(float(d[2]), float(d[1])) for d in det if d[0] == z]
    ax.scatter(*zip(*pts), s=7, color=COUL[z], alpha=0.55, linewidths=0, zorder=3)
decal = {"N1": (0, -0.1), "N2": (0, -0.1), "N3": (0, -0.1), "N4": (0, 0.085), "N5": (0, 0.085), "N6": (-0.09, 0.085)}
for z, la, lo in zones:
    la, lo = float(la), float(lo)
    ax.scatter([lo], [la], marker="^", s=260, color=COUL[z], edgecolors="white", linewidths=1.8, zorder=5)
    dx, dy = decal[z]
    ax.text(lo + dx, la + dy, f"{z} · {NOMS[z]}\n{milliers(nb[z])} détections", ha="center", va="center", fontsize=11.5,
            fontweight="bold", color=TEXTE, zorder=6, linespacing=1.2,
            bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor=COUL[z], linewidth=1.6, alpha=0.93))
ax.set_xlim(8.0, 11.0)
ax.set_ylim(36.0, 37.5)
ax.set_aspect(1 / math.cos(math.radians(36.75)))
virgule = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ","))
ax.xaxis.set_major_formatter(virgule)
ax.yaxis.set_major_formatter(virgule)
ax.set_xlabel("Longitude (degrés Est)")
ax.set_ylabel("Latitude (degrés Nord)")
ax.text(10.98, 37.47, "Mer Méditerranée", ha="right", va="top", fontsize=13, style="italic", color=MARINE)
ax.text(8.03, 36.03, "Algérie", ha="left", va="bottom", fontsize=13, style="italic", color=ARDOISE)
for s in ("top", "right"):
    ax.spines[s].set_visible(True)
fig.savefig(ICI / "carte_zones.png")
print(nb)
