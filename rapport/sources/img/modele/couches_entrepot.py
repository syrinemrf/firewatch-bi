# -*- coding: utf-8 -*-
"""Schéma global de l'entrepôt : couches stg, dwh et ops, architecture ascendante (data marts puis entrepôt)."""
from _commun import *

fig, ax = plt.subplots(figsize=(15, 9.6))
ax.set_xlim(0, 15)
ax.set_ylim(0, 9.6)
ax.axis("off")


def cadre(x, y, l, h, titre, couleur, clair):
    boite(ax, x, y, l, h, "", clair, bord=couleur, rayon=0.12)
    ax.text(x + 0.18, y + h - 0.16, titre, ha="left", va="top", fontsize=13.5, fontweight="bold", color=couleur, zorder=4)


# 1. Sources et zone d'atterrissage
cadre(0.2, 7.55, 14.6, 1.9, "1. Sources et zone d'atterrissage (fichiers CSV et GeoJSON)", ARDOISE, "#EEF0F2")
for i, (t, c) in enumerate([("NASA FIRMS\ndétections VIIRS 375 m\n3 satellites", BRIQUE), ("Open-Meteo\nmétéo quotidienne\net prévision à 7 jours", SARCELLE),
                            ("geoBoundaries\ncontour de la Tunisie", OLIVE), ("FireSpreadNet\nsimulations de propagation\n(4 fichiers)", PRUNE)]):
    boite(ax, 0.5 + i * 3.6, 7.72, 3.25, 1.2, t, c, taille=10.8)

# 2. stg
cadre(0.2, 5.55, 10.9, 1.7, "2. Schéma stg : zone de transit (copie fidèle, colonnes en texte)", SABLE, "#F8F1E6")
for i, t in enumerate(["nasa_detection\n_brut", "meteo_jour\n_brut", "contour_pays", "simulation_*_brut\n(4 tables)", "prevision_idf\n_brut"]):
    boite(ax, 0.42 + i * 2.14, 5.72, 1.98, 0.95, t, SABLE, taille=9.3, texte_couleur=TEXTE)

# 3. dwh : data marts
cadre(0.2, 2.55, 10.9, 2.7, "3. Schéma dwh : data marts en étoile reliés par les dimensions conformes", BRIQUE, "#FAEEE8")
marts = [("Data mart Détections\nF_DETECTION\n+ D_HEURE, D_SATELLITE", BRIQUE), ("Data mart Danger\nF_METEO_JOUR, F_PREVISION_IDF\nF_GARDE_FOU", MARINE),
         ("Data mart Simulation\nF_SIMULATION_PAS\nF_SIMULATION_SHAP\n+ D_SCENARIO, D_MODELE", PRUNE)]
for i, (t, c) in enumerate(marts):
    boite(ax, 0.42 + i * 3.56, 3.55, 3.4, 1.25, t, c, taille=9.6)
boite(ax, 0.42, 2.72, 10.52, 0.68, "Dimensions conformes partagées : D_DATE et D_ZONE", SARCELLE, taille=12.5)

# 4. vues
cadre(0.2, 0.15, 10.9, 2.1, "4. Vues dwh.v_* : seule couche lue par la restitution (25 vues)", SARCELLE, "#E6F0F2")
for i, t in enumerate(["v_detection_retenue\nv_jour_zone_satellite", "v_danger_jour\nv_prevision_en_vigueur", "v_fiabilite_echeance\nv_garde_fou",
                       "v_simulation_resume\nv_simulation_shap", "v_fraicheur\nv_controle_qualite"]):
    boite(ax, 0.42 + i * 2.14, 0.33, 1.98, 1.3, t, "white", taille=8.6, texte_couleur=TEXTE, bord=SARCELLE, gras=False)

# ops
cadre(11.5, 2.55, 3.3, 4.7, "Schéma ops : pilotage", MARINE, "#E8ECF2")
for i, t in enumerate(["lot\nun lot par fichier chargé", "rejet\nligne écartée et sa cause", "controle_qualite\ncontrôles croisés Java / SQL", "sim_execution\nexécutions de simulation"]):
    boite(ax, 11.72, 5.72 - i * 1.0, 2.86, 0.85, t, MARINE, taille=10)

# Power BI
boite(ax, 11.5, 0.15, 3.3, 2.1, "Power BI\n19 tables\n97 mesures DAX\n7 pages", OLIVE, taille=13)

# Flèches
for x in (2.1, 5.7, 9.3):
    fleche(ax, x, 7.55, x, 7.27)
fleche(ax, 12.0, 7.55, 10.6, 7.27)
ax.text(6.0, 7.41, "Talend J1, J4 et J5", ha="left", va="center", fontsize=11, color=TEXTE, fontweight="bold")
fleche(ax, 1.0, 5.55, 1.0, 5.27)
ax.text(1.3, 5.4, "Talend J2, J3 et J5 (tMap : nettoyage, clés, mesures)", ha="left", va="center", fontsize=11, color=TEXTE, fontweight="bold")
fleche(ax, 1.0, 2.55, 1.0, 2.27)
ax.text(1.3, 2.4, "jointures et agrégations des mesures stockées", ha="left", va="center", fontsize=11, color=TEXTE, fontweight="bold")
fleche(ax, 11.1, 1.2, 11.5, 1.2)
fleche(ax, 11.1, 6.2, 11.5, 6.2, couleur=MARINE, style="<|-|>", pointille=True)
fleche(ax, 11.1, 3.9, 11.5, 3.9, couleur=MARINE, style="<|-|>", pointille=True)
fleche(ax, 13.15, 2.55, 13.15, 2.27, couleur=MARINE, pointille=True)
fig.savefig(ICI / "couches_entrepot.png")
