# -*- coding: utf-8 -*-
"""Enchaînement des jobs Talend : J_TEMPS_REEL (collecte, Kafka, fichiers) puis J_PIPELINE (J1 à J5)."""
from _commun import *

fig, ax = plt.subplots(figsize=(15, 9.8))
ax.set_xlim(0, 15)
ax.set_ylim(0, 9.8)
ax.axis("off")


def cadre(x, y, l, h, titre, couleur, clair, droite=False):
    boite(ax, x, y, l, h, "", clair, bord=couleur, rayon=0.12)
    ax.text(x + l - 0.18 if droite else x + 0.18, y + h - 0.16, titre, ha="right" if droite else "left", va="top", fontsize=13.5, fontweight="bold", color=couleur, zorder=4)


cadre(0.15, 4.0, 14.7, 5.65, "J_TEMPS_REEL : collecte toutes les heures (4 tRunJob enchaînés par OnSubjobOk)", BRIQUE, "#FBF3EF")
cadre(0.15, 0.15, 14.7, 3.55, "J_PIPELINE : alimentation de l'entrepôt (5 tRunJob enchaînés par OnSubjobOk)", MARINE, "#EEF1F6", droite=True)

# Sources
boite(ax, 0.4, 7.15, 2.3, 1.1, "API NASA FIRMS\nS-NPP, NOAA-20,\nNOAA-21", ARDOISE, taille=10.5)
boite(ax, 0.4, 5.05, 2.3, 1.1, "API Open-Meteo\nERA5, ECMWF IFS,\nprévision à 7 jours", ARDOISE, taille=10.5)
# J0
boite(ax, 3.2, 7.15, 2.3, 1.1, "1. J0_nasa_nrt\n(tJava)", BRIQUE, taille=11.5)
boite(ax, 3.2, 5.05, 2.3, 1.1, "2. J0_meteo\n(tJava)", BRIQUE, taille=11.5)
# Kafka
boite(ax, 6.0, 4.85, 3.0, 3.6, "", "#F3ECF6", bord=PRUNE, rayon=0.12)
ax.text(7.5, 8.27, "Apache Kafka", ha="center", va="top", fontsize=13, fontweight="bold", color=PRUNE, zorder=4)
boite(ax, 6.2, 7.0, 2.6, 0.8, "sujet\nfirewatch.detections", PRUNE, taille=10.5)
boite(ax, 6.2, 5.9, 2.6, 0.8, "sujet\nfirewatch.meteo", PRUNE, taille=10.5)
ax.text(7.5, 5.35, "groupe de consommateurs\nfirewatch-atterrissage", ha="center", va="center", fontsize=10, color=TEXTE, zorder=4)
# consommateur
boite(ax, 9.5, 6.1, 2.4, 1.1, "3. J0_kafka_fichiers\n(tJava)", BRIQUE, taille=11.5)
# fichiers
boite(ax, 12.35, 5.75, 2.3, 1.8, "Fichiers\nd'atterrissage\n(CSV fusionnés\npar clé naturelle)", SABLE, taille=10.5, texte_couleur=TEXTE)

fleche(ax, 2.7, 7.7, 3.2, 7.7)
fleche(ax, 2.7, 5.6, 3.2, 5.6)
fleche(ax, 5.5, 7.6, 6.2, 7.45)
fleche(ax, 5.5, 5.75, 6.2, 6.2)
ax.text(5.85, 6.72, "publie", ha="center", fontsize=10.5, fontweight="bold")
fleche(ax, 8.8, 7.4, 9.5, 6.95)
fleche(ax, 8.8, 6.3, 9.5, 6.45)
ax.text(9.2, 7.45, "consomme", ha="left", fontsize=10.5, fontweight="bold")
fleche(ax, 11.9, 6.65, 12.35, 6.65)
# mode direct
fleche(ax, 4.35, 8.25, 13.5, 7.55, couleur=ARDOISE, courbure=-0.16, pointille=True, epaisseur=1.6)
ax.text(9.3, 8.93, "mode direct de secours : écriture directe si aucun courtier ne répond", ha="center", fontsize=10.5, color=ARDOISE, style="italic")

# Pipeline
jobs = [("J1_charger_stg", "fichiers vers stg\nlots dans ops.lot"), ("J2_f_detection", "nettoyage, R9, R12\nmesures, F_DETECTION"),
        ("J3_f_meteo_jour", "indicateurs, indice\nF_METEO_JOUR"), ("J4_regles", "contrôles croisés\nboucle de vérification"),
        ("J5_simulation", "dimensions et faits\nde simulation")]
for i, (n, d) in enumerate(jobs):
    x = 0.4 + i * 2.42
    boite(ax, x, 2.2, 2.12, 0.7, n, MARINE, taille=10.8)
    boite(ax, x, 1.1, 2.12, 1.05, d, "white", taille=9.6, texte_couleur=TEXTE, bord=MARINE, gras=False, rayon=0.05)
    if i:
        fleche(ax, x - 0.3, 2.55, x, 2.55, couleur=MARINE)
ax.text(0.4, 0.55, "4. J_PIPELINE est le quatrième sous-job de J_TEMPS_REEL. Un passage complet dure environ 1 min 15.", ha="left", va="center",
        fontsize=11, color=TEXTE)
boite(ax, 12.7, 1.1, 1.95, 1.8, "Entrepôt\nPostgreSQL\n(Neon)\nstg, dwh, ops", SARCELLE, taille=11)
fleche(ax, 12.2, 2.0, 12.7, 2.0, couleur=MARINE)
ax.plot([13.5, 13.5, 1.45, 1.45], [5.75, 4.3, 4.3, 3.3], color=SABLE, linewidth=2.8, zorder=5, solid_joinstyle="round")
fleche(ax, 1.45, 3.4, 1.45, 2.9, couleur=SABLE, epaisseur=2.8)
ax.text(7.3, 4.3, "J1 lit les fichiers d'atterrissage", ha="center", va="center", fontsize=10.5, fontweight="bold",
        bbox=dict(facecolor="white", edgecolor=SABLE, pad=3), zorder=6)
fig.savefig(ICI / "chaine_talend.png")
