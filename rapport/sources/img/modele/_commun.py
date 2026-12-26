# -*- coding: utf-8 -*-
"""Outils communs aux figures du chapitre 3 (FireWatch BI) : palette, style et lecture de la base de test.

La base de test locale (conteneur Docker fw_pg, base firewatch_bi) est lue en lecture seule par psql.
"""
import csv
import io
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ICI = Path(__file__).resolve().parent
BRIQUE, SARCELLE, MARINE, OLIVE = "#B4441B", "#3B7E8C", "#1F3A5F", "#6B8E23"
PRUNE, SABLE, ARDOISE, FOND, TEXTE = "#8E5EA2", "#C9A26B", "#5A6B7B", "#F6F3EF", "#2B2B2B"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 13, "text.color": TEXTE,
    "axes.edgecolor": ARDOISE, "axes.labelcolor": TEXTE, "xtick.color": TEXTE, "ytick.color": TEXTE,
    "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
    "savefig.dpi": 220, "savefig.bbox": "tight", "savefig.pad_inches": 0.12,
})


def requete(sql):
    """Exécute un SELECT sur la base de test et renvoie les lignes (listes de textes)."""
    r = subprocess.run(["docker", "exec", "fw_pg", "psql", "-U", "postgres", "-d", "firewatch_bi", "--csv", "-t", "-c", sql],
                       capture_output=True, check=True, encoding="utf-8")
    return [l for l in csv.reader(io.StringIO(r.stdout)) if l]


def milliers(n):
    """Entier avec une espace fine comme séparateur de milliers."""
    return f"{int(n):,}".replace(",", " ")


def boite(ax, x, y, l, h, texte, couleur, taille=12, texte_couleur="white", gras=True, alpha=1.0, bord=None, rayon=0.08):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x, y), l, h, boxstyle=f"round,pad=0,rounding_size={rayon}", linewidth=1.4 if bord else 0,
                                edgecolor=bord or couleur, facecolor=couleur, alpha=alpha, zorder=2))
    ax.text(x + l / 2, y + h / 2, texte, ha="center", va="center", fontsize=taille, color=texte_couleur,
            fontweight="bold" if gras else "normal", zorder=3, linespacing=1.25)


def fleche(ax, x1, y1, x2, y2, couleur=ARDOISE, style="-|>", epaisseur=2.0, courbure=0.0, pointille=False):
    from matplotlib.patches import FancyArrowPatch
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=18, linewidth=epaisseur, color=couleur,
                                 connectionstyle=f"arc3,rad={courbure}", linestyle="--" if pointille else "-", zorder=5,
                                 shrinkA=0, shrinkB=0))
