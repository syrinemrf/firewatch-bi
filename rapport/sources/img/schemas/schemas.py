# -*- coding: utf-8 -*-
"""Schémas des chapitres 1 et 2 du rapport FireWatch BI (matplotlib).
Usage : python schemas.py   (les PNG sont écrits à côté de ce script, 220 dpi)"""
import math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

ICI = os.path.dirname(os.path.abspath(__file__))
BRIQUE, SARCELLE, MARINE, OLIVE = "#B4441B", "#3B7E8C", "#1F3A5F", "#6B8E23"
PRUNE, SABLE, ARDOISE, FOND, TEXTE = "#8E5EA2", "#C9A26B", "#5A6B7B", "#F6F3EF", "#2B2B2B"
plt.rcParams["font.family"] = "DejaVu Sans"


def clair(c, t=0.86):
    r, g, b = matplotlib.colors.to_rgb(c)
    return (r + (1 - r) * t, g + (1 - g) * t, b + (1 - b) * t)


def toile(w, h, L=100.0):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, L); ax.set_ylim(0, L * h / w); ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax


def boite(ax, x, y, w, h, titre, corps="", c=MARINE, plein=False, ft=13, fc=11, r=1.2, bandeau=True):
    """Boîte arrondie : bandeau de titre coloré + corps sur fond clair."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=c if plein else clair(c), ec=c, lw=1.8, zorder=2))
    if plein or not corps:
        col = "white" if plein else TEXTE
        if corps:
            ax.text(x + w / 2, y + h * 0.68, titre, ha="center", va="center", fontsize=ft, fontweight="bold", color=col, zorder=4)
            ax.text(x + w / 2, y + h * 0.32, corps, ha="center", va="center", fontsize=fc, color=col, zorder=4, linespacing=1.25)
        else:
            ax.text(x + w / 2, y + h / 2, titre, ha="center", va="center", fontsize=ft, fontweight="bold", color=col, zorder=4, linespacing=1.2)
        return
    nl = titre.count("\n") + 1
    hb = 3.0 + 2.3 * nl if bandeau is True else bandeau
    ax.add_patch(FancyBboxPatch((x, y + h - hb), w, hb, boxstyle=f"round,pad=0,rounding_size={r}", fc=c, ec=c, lw=1.8, zorder=3))
    ax.add_patch(plt.Rectangle((x, y + h - hb), w, hb / 2, fc=c, ec=c, lw=0, zorder=3))
    ax.text(x + w / 2, y + h - hb / 2, titre, ha="center", va="center", fontsize=ft, fontweight="bold", color="white", zorder=4, linespacing=1.15)
    ax.text(x + w / 2, y + (h - hb) / 2, corps, ha="center", va="center", fontsize=fc, color=TEXTE, zorder=4, linespacing=1.35)


def fleche(ax, a, b, c=ARDOISE, lw=2.4, rad=0.0, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=22, lw=lw, color=c,
                                 connectionstyle=f"arc3,rad={rad}", zorder=5, shrinkA=0, shrinkB=0, linestyle=ls))


def sauver(fig, nom):
    fig.savefig(os.path.join(ICI, nom), dpi=220, facecolor="white")
    plt.close(fig)
    print("écrit", nom)


# ---------------------------------------------------------------- 1. solution
def solution():
    fig, ax = toile(13, 7.6)          # 100 x 58.5
    ax.text(50, 56, "FireWatch BI : de la source à la décision", ha="center", va="center", fontsize=17, fontweight="bold", color=MARINE)
    # étiquettes de colonnes
    for x, t in [(11, "1. Sources ouvertes"), (38.5, "2. Intégration"), (64.5, "3. Entrepôt"), (88, "4. Restitution")]:
        ax.text(x, 51.2, t, ha="center", va="center", fontsize=13, fontweight="bold", color=ARDOISE)
    boite(ax, 1, 37.5, 20, 11.5, "NASA FIRMS", "VIIRS 375 m\nSuomi NPP, NOAA-20,\nNOAA-21", c=BRIQUE, fc=10.5)
    boite(ax, 1, 24, 20, 11.5, "Open-Meteo", "réanalyse ERA5,\nprévision ECMWF IFS\nà 7 jours", c=SARCELLE, fc=10.5)
    boite(ax, 1, 10.5, 20, 11.5, "Simulations", "propagation d'un feu\n(modèle U-Net,\nscénarios météo)", c=PRUNE, fc=10.5)
    # Talend + Kafka
    ax.add_patch(FancyBboxPatch((26, 10.5), 25, 38.5, boxstyle="round,pad=0,rounding_size=1.4", fc=clair(MARINE, 0.93), ec=MARINE, lw=2.2, zorder=1))
    ax.text(38.5, 46.2, "Talend Open Studio", ha="center", va="center", fontsize=14, fontweight="bold", color=MARINE)
    boite(ax, 28, 33.5, 21, 10, "Collecte par API", "jobs J0 : appels REST,\nfusion avec l'historique", c=MARINE, fc=10.5, ft=12)
    boite(ax, 28, 22.5, 21, 9.5, "Apache Kafka", "sujets firewatch.detections\net firewatch.meteo", c=OLIVE, fc=10, ft=12)
    boite(ax, 28, 12, 21, 9, "Transformation (tMap)", "règles de qualité, mesures,\nindice de danger", c=MARINE, fc=10.5, ft=12)
    fleche(ax, (38.5, 33.5), (38.5, 32.1), lw=2); fleche(ax, (38.5, 22.5), (38.5, 21.1), lw=2)
    # entrepôt
    ax.add_patch(FancyBboxPatch((56, 10.5), 17, 38.5, boxstyle="round,pad=0,rounding_size=1.4", fc=clair(SARCELLE, 0.93), ec=SARCELLE, lw=2.2, zorder=1))
    ax.text(64.5, 45.4, "PostgreSQL 17\nhébergé sur Neon", ha="center", va="center", fontsize=13, fontweight="bold", color=SARCELLE, linespacing=1.2)
    boite(ax, 58, 32.5, 13, 8.5, "stg", "zone de transit", c=SARCELLE, fc=10.5, ft=12)
    boite(ax, 58, 22.3, 13, 8.5, "dwh", "faits, dimensions,\nvues v_*", c=SARCELLE, fc=10, ft=12)
    boite(ax, 58, 12, 13, 8.5, "ops", "lots, rejets,\ncontrôles", c=SARCELLE, fc=10, ft=12)
    # Power BI
    boite(ax, 78, 28, 20, 21, "Power BI", "7 pages :\nsynthèse, prévision,\ntemps réel, activité,\nfiabilité, scénarios,\nqualité", c=SABLE, fc=10.5)
    boite(ax, 78, 10.5, 20, 14.5, "Décideur", "où renforcer\nla surveillance\ndans les 7 jours ?", c=BRIQUE, fc=10.5)
    fleche(ax, (88, 28), (88, 25.1), lw=2)
    for y in (43.2, 29.8, 16.2):
        fleche(ax, (21, y), (25.9, y))
    fleche(ax, (51, 29.8), (55.9, 29.8)); fleche(ax, (73, 38.5), (77.9, 38.5))
    # bandeau bas
    ax.add_patch(FancyBboxPatch((1, 1), 97, 6.6, boxstyle="round,pad=0,rounding_size=1.2", fc=MARINE, ec=MARINE, zorder=2))
    ax.text(49.5, 4.3, "GitHub Actions : chaîne exécutée toutes les heures    |    contrôles croisés Java / SQL    |    prévisions archivées puis vérifiées",
            ha="center", va="center", fontsize=11.5, color="white", fontweight="bold", zorder=4)
    sauver(fig, "solution_firewatch.png")


# ---------------------------------------------------------------- 2. Kanban
def kanban():
    fig, ax = toile(13, 8.9)          # 100 x 68.5
    ax.text(50, 66, "Kanban appliqué au projet FireWatch BI", ha="center", va="center", fontsize=17, fontweight="bold", color=MARINE)
    ax.text(1, 61.6, "Tableau Kanban pendant la dernière phase (fin décembre 2026)", fontsize=13, fontweight="bold", color=ARDOISE, va="center")
    cols = [("À faire", ARDOISE, ["Publication du rapport\nPower BI", "Préparation de\nla soutenance"]),
            ("En cours (limite : 4)", BRIQUE, ["Rédaction du rapport", "Boucle de vérification\nde l'indice", "Pages Power BI\nde décision"]),
            ("En test", SARCELLE, ["Collecte multi-satellite\net Kafka"]),
            ("Terminé", OLIVE, ["Modèle en constellation", "Jobs J0 à J4 et\ncontrôles croisés", "Simulations et SHAP (J5)",
                                 "Chaîne temps réel et\ndéploiement", "Audit et correctifs\nde la chaîne ETL"])]
    w = 23.5
    for i, (t, c, cartes) in enumerate(cols):
        x = 1 + i * 24.75
        ax.add_patch(FancyBboxPatch((x, 24), w, 35, boxstyle="round,pad=0,rounding_size=1.2", fc=clair(c, 0.92), ec=c, lw=1.8, zorder=2))
        ax.add_patch(FancyBboxPatch((x, 54.4), w, 4.6, boxstyle="round,pad=0,rounding_size=1.2", fc=c, ec=c, lw=1.8, zorder=3))
        ax.add_patch(plt.Rectangle((x, 54.4), w, 2.2, fc=c, ec=c, lw=0, zorder=3))
        ax.text(x + w / 2, 56.7, t, ha="center", va="center", fontsize=12.5, fontweight="bold", color="white", zorder=4)
        for k, carte in enumerate(cartes):
            y = 48.2 - k * 5.9
            ax.add_patch(FancyBboxPatch((x + 1.2, y), w - 2.4, 5.1, boxstyle="round,pad=0,rounding_size=0.7", fc="white", ec=c, lw=1.3, zorder=4))
            ax.text(x + w / 2, y + 2.55, carte, ha="center", va="center", fontsize=10.2, color=TEXTE, zorder=5, linespacing=1.15)
    for i in range(3):
        fleche(ax, (1 + i * 24.75 + w + 0.1, 41.5), (1 + (i + 1) * 24.75 - 0.1, 41.5), lw=2)
    ax.text(50, 21.6, "une carte avance dès qu'une place se libère ; au plus deux tâches en cours par personne",
            ha="center", va="center", fontsize=11, color=BRIQUE, fontweight="bold")
    ax.text(1, 18.4, "Les cinq phases du projet (27 octobre au 31 décembre 2026)", fontsize=13, fontweight="bold", color=ARDOISE, va="center")
    sp = [("Phase 0", "Cadrage", "27/10 au 08/11", "sujet, existant,\ntableau des tâches", ARDOISE),
          ("Phase 1", "Entrepôt et ETL", "09/11 au 22/11", "constellation,\njobs J0 à J4", SARCELLE),
          ("Phase 2", "Analytique\net temps réel", "23/11 au 06/12", "simulations, indice,\nchaîne temps réel", MARINE),
          ("Phase 3", "Fiabilisation\net Power BI", "13/12 au 20/12", "corrections,\nmodèle et mesures DAX", OLIVE),
          ("Phase 4", "Innovation\net livraison", "21/12 au 31/12", "multi-satellite, Kafka,\nvérification, rapport", BRIQUE)]
    for x, (n, t, d, c, col) in zip([1, 20.8, 40.6, 60.4, 80.2], sp):
        ww = 18.8
        ax.add_patch(FancyBboxPatch((x, 0.6), ww, 15.6, boxstyle="round,pad=0,rounding_size=1.2", fc=clair(col), ec=col, lw=1.8, zorder=2))
        ax.add_patch(FancyBboxPatch((x, 10.6), ww, 5.6, boxstyle="round,pad=0,rounding_size=1.2", fc=col, ec=col, lw=1.8, zorder=3))
        ax.add_patch(plt.Rectangle((x, 10.6), ww, 2.5, fc=col, ec=col, lw=0, zorder=3))
        ax.text(x + ww / 2, 14.4, n, ha="center", va="center", fontsize=12.5, fontweight="bold", color="white", zorder=4)
        ax.text(x + ww / 2, 12.0, d, ha="center", va="center", fontsize=10.5, color="white", zorder=4)
        ax.text(x + ww / 2, 8.0, t, ha="center", va="center", fontsize=11, fontweight="bold", color=TEXTE, zorder=4, linespacing=1.15)
        ax.text(x + ww / 2, 3.3, c, ha="center", va="center", fontsize=10, color=TEXTE, zorder=4, linespacing=1.25)
    sauver(fig, "kanban_tableau.png")


# ---------------------------------------------------------------- 3. GIMSI
def gimsi():
    fig, ax = toile(13, 8.4)          # 100 x 64.6
    ax.text(50, 62, "Les dix étapes de GIMSI appliquées à FireWatch BI", ha="center", va="center", fontsize=17, fontweight="bold", color=MARINE)
    et = [("1. Environnement", "feux de végétation,\nnord de la Tunisie,\ndonnées ouvertes", BRIQUE),
          ("2. Identification", "acteurs : prévention,\nanalyste, administrateur\nde données", BRIQUE),
          ("3. Objectifs", "anticiper le danger,\nsuivre l'activité,\nfiabiliser les données", SARCELLE),
          ("4. Tableau de bord", "sept pages, une par\nquestion de décision", SARCELLE),
          ("5. Indicateurs", "KPI stratégiques,\nopérationnels\net techniques", SARCELLE),
          ("6. Collecte", "API NASA FIRMS\net Open-Meteo,\njobs Talend, Kafka", SARCELLE),
          ("7. Système de\ntableau de bord", "vues dwh.v_*,\nmodèle sémantique,\nmesures DAX", SARCELLE),
          ("8. Progiciels", "Talend, PostgreSQL,\nPower BI", OLIVE),
          ("9. Intégration\net déploiement", "GitHub Actions,\nNeon, Docker,\nservice Power BI", OLIVE),
          ("10. Audit", "contrôles croisés,\nvérification\ndes prévisions", PRUNE)]
    w, h = 18.2, 21
    for i, (t, c, col) in enumerate(et):
        lig, colo = divmod(i, 5)
        x = 1 + colo * 19.95; y = 30.5 - lig * 25.5
        boite(ax, x, y, w, h, t, c, c=col, fc=12, ft=12.5, bandeau=7.6)
        if colo < 4:
            fleche(ax, (x + w, y + h / 2 - 3), (x + 19.95, y + h / 2 - 3), lw=2)
    # passage ligne 1 -> ligne 2
    ax.plot([89.9, 89.9, 10.1, 10.1], [30.5, 28.3, 28.3, 27.4], color=ARDOISE, lw=2, zorder=5)
    fleche(ax, (10.1, 27.6), (10.1, 26.1), lw=2)
    # légende des phases
    leg = [("Identification (1, 2) : chapitre 1", BRIQUE), ("Conception (3 à 7) : chapitres 2 et 3", SARCELLE),
           ("Mise en œuvre (8, 9) : chapitres 1, 3 et 4", OLIVE), ("Amélioration permanente (10) : chapitres 3 et 4", PRUNE)]
    for (t, col), (x, y) in zip(leg, [(2, 55.4), (52, 55.4), (2, 1.9), (52, 1.9)]):
        ax.add_patch(FancyBboxPatch((x, y - 0.9), 2.6, 1.8, boxstyle="round,pad=0,rounding_size=0.4", fc=col, ec=col))
        ax.text(x + 3.6, y, t, va="center", fontsize=11.5, color=TEXTE)
    sauver(fig, "gimsi_etapes.png")


# ---------------------------------------------------------------- 4. CRISP-DM
def crispdm():
    fig, ax = toile(11.5, 11)         # 100 x 95.6
    cx, cy, rx, ry = 50, 47.5, 33, 34
    ax.text(50, 92.6, "Cycle CRISP-DM appliqué à l'indice de danger", ha="center", va="center", fontsize=17, fontweight="bold", color=MARINE)
    ph = [("1. Compréhension\nmétier", "où le feu est-il probable\ndans les 7 jours ?", BRIQUE),
          ("2. Compréhension\ndes données", "détections VIIRS,\nmétéo par zone et par jour", SARCELLE),
          ("3. Préparation\ndes données", "règles de qualité,\njours-zone, variables", OLIVE),
          ("4. Modélisation", "modèle probabiliste\nd'occurrence du feu", MARINE),
          ("5. Évaluation", "année de test jamais vue :\nAUC, score de Brier", PRUNE),
          ("6. Déploiement", "calcul dans Talend,\nrestitution dans Power BI", ARDOISE)]
    ang = [90, 30, -30, -90, -150, 150]
    w, h = 29, 14
    for a, (t, c, col) in zip(ang, ph):
        x = cx + rx * math.cos(math.radians(a)); y = cy + ry * math.sin(math.radians(a))
        boite(ax, x - w / 2, y - h / 2, w, h, t, c, c=col, fc=11, ft=12, bandeau=6.6)
    dx = rx * math.cos(math.radians(30)); dy = ry * 0.5
    k = dict(c=BRIQUE, lw=3.2)
    fleche(ax, (cx + w / 2 + 0.6, cy + ry), (cx + dx, cy + dy + h / 2 + 0.6), rad=-0.32, **k)      # 1 -> 2
    fleche(ax, (cx + dx, cy + dy - h / 2 - 0.6), (cx + dx, cy - dy + h / 2 + 0.6), **k)            # 2 -> 3
    fleche(ax, (cx + dx, cy - dy - h / 2 - 0.6), (cx + w / 2 + 0.6, cy - ry), rad=-0.32, **k)      # 3 -> 4
    fleche(ax, (cx - w / 2 - 0.6, cy - ry), (cx - dx, cy - dy - h / 2 - 0.6), rad=-0.32, **k)      # 4 -> 5
    fleche(ax, (cx - dx, cy - dy + h / 2 + 0.6), (cx - dx, cy + dy - h / 2 - 0.6), **k)            # 5 -> 6
    fleche(ax, (cx - dx, cy + dy + h / 2 + 0.6), (cx - w / 2 - 0.6, cy + ry), rad=-0.32, **k)      # 6 -> 1
    ax.add_patch(Circle((cx, cy), 11, fc=clair(SABLE, 0.55), ec=SABLE, lw=2.5, zorder=3))
    ax.text(cx, cy, "Données de\nl'entrepôt\nFireWatch BI", ha="center", va="center", fontsize=12.5, fontweight="bold", color=TEXTE, zorder=4, linespacing=1.25)
    ax.text(50, 2.4, "Après le déploiement, chaque prévision archivée est comparée aux feux observés.",
            ha="center", va="center", fontsize=11.5, color=BRIQUE, fontweight="bold")
    sauver(fig, "crisp_dm.png")


# ---------------------------------------------------------------- 5. chaîne BI
def chaine_bi():
    fig, ax = toile(13, 6.6)          # 100 x 50.8
    ax.text(50, 48.2, "La chaîne décisionnelle de FireWatch BI", ha="center", va="center", fontsize=17, fontweight="bold", color=MARINE)
    cs = [("Sources", "API NASA FIRMS\nAPI Open-Meteo\nfichiers CSV\nsimulations", BRIQUE),
          ("Collecte\net flux", "jobs Talend J0\nsujets Kafka\nfichiers\nd'atterrissage", OLIVE),
          ("Zone de transit", "schéma stg\ndonnées brutes\nen texte,\nun lot par fichier", ARDOISE),
          ("Entrepôt", "schéma dwh\nfaits et dimensions\nmesures calculées\nvues analytiques", SARCELLE),
          ("Restitution", "Power BI\nmodèle sémantique\nmesures DAX\nsept pages", SABLE)]
    w = 17.2
    for i, (t, c, col) in enumerate(cs):
        x = 1 + i * 20.2
        boite(ax, x, 16, w, 28, t, c, c=col, fc=12.5, ft=13.5, bandeau=7.8)
        if i < 4:
            fleche(ax, (x + w, 27), (x + 20.2, 27), lw=2.6)
    for x, t in [(19.7, "extraire"), (39.9, "charger"), (60.1, "transformer\n(tMap)"), (80.3, "importer")]:
        ax.text(x, 13.2, t, ha="center", va="top", fontsize=10.5, color=ARDOISE, style="italic", linespacing=1.1)
    ax.add_patch(FancyBboxPatch((1, 1), 98, 6.4, boxstyle="round,pad=0,rounding_size=1.2", fc=MARINE, ec=MARINE, zorder=2))
    ax.text(50, 4.2, "Schéma ops : traçabilité des lots, des rejets et des contrôles de qualité à chaque étape",
            ha="center", va="center", fontsize=12, color="white", fontweight="bold", zorder=4)
    sauver(fig, "chaine_bi.png")


# ---------------------------------------------------------------- 6. ETL / ELT
def etl_elt():
    fig, ax = toile(13, 7.8)          # 100 x 60
    ax.text(50, 57.4, "ETL, ELT et approche retenue", ha="center", va="center", fontsize=17, fontweight="bold", color=MARINE)

    def ligne(y, nom, sous, col, cases, etiq):
        ax.add_patch(FancyBboxPatch((1, y), 15, 13, boxstyle="round,pad=0,rounding_size=1.2", fc=col, ec=col, zorder=2))
        ax.text(8.5, y + 8.2, nom, ha="center", va="center", fontsize=15, fontweight="bold", color="white", zorder=4)
        ax.text(8.5, y + 3.8, sous, ha="center", va="center", fontsize=9.5, color="white", zorder=4, linespacing=1.15)
        n = len(cases); w = (80 - (n - 1) * 8.5) / n
        for i, (t, c, cle) in enumerate(cases):
            x = 19 + i * (w + 8.5)
            boite(ax, x, y, w, 13, t, c, c=(col if cle else ARDOISE), plein=cle, ft=12.5, fc=10.5)
            if i < n - 1:
                fleche(ax, (x + w, y + 6.5), (x + w + 8.5, y + 6.5), lw=2.4)
                ax.text(x + w + 4.1, y + 8.3, etiq[i], ha="center", va="bottom", fontsize=10, color=ARDOISE, style="italic")

    ligne(39, "ETL", "transformer\navant de charger", BRIQUE,
          [("Sources", "fichiers, API", False), ("Moteur d'intégration", "transformation hors de la base", True), ("Entrepôt", "données prêtes", False)],
          ["extraire", "charger"])
    ligne(21.5, "ELT", "charger\navant de transformer", SARCELLE,
          [("Sources", "fichiers, API", False), ("Base cible", "données brutes", False), ("Moteur SQL", "transformation dans la base", True)],
          ["extraire", "transformer"])
    ligne(4, "FireWatch BI", "approche\nhybride", MARINE,
          [("Sources", "API, Kafka", False), ("Transit stg", "chargement brut", False), ("tMap Talend", "règles et mesures", True), ("Entrepôt dwh", "faits, vues SQL", False)],
          ["extraire", "transformer", "charger"])
    ax.plot([1, 99], [36.2, 36.2], color=clair(ARDOISE, 0.6), lw=1.2); ax.plot([1, 99], [18.7, 18.7], color=clair(ARDOISE, 0.6), lw=1.2)
    sauver(fig, "etl_elt.png")


# ---------------------------------------------------------------- 7. BI prédictive
def bi_predictive():
    fig, ax = toile(13, 6.9)          # 100 x 53.1
    ax.text(50, 50.4, "Du constat à la décision : trois niveaux d'analyse", ha="center", va="center", fontsize=17, fontweight="bold", color=MARINE)
    nv = [("BI descriptive", "Que s'est-il passé ?", "détections retenues,\npuissance des feux,\ncomparaison des années\net des zones", SARCELLE, 6),
          ("BI prédictive", "Que va-t-il se passer ?", "probabilité de feu\npar zone, de J à J+7,\nextension simulée\nd'un feu", MARINE, 11.5),
          ("BI prescriptive", "Que faut-il faire ?", "zones où renforcer\nla surveillance,\nfiabilité affichée\nde chaque prévision", BRIQUE, 17)]
    w = 28
    for i, (t, q, c, col, y) in enumerate(nv):
        x = 2 + i * 34
        ax.add_patch(FancyBboxPatch((x, y), w, 27, boxstyle="round,pad=0,rounding_size=1.3", fc=clair(col), ec=col, lw=2, zorder=2))
        ax.add_patch(FancyBboxPatch((x, y + 17.5), w, 9.5, boxstyle="round,pad=0,rounding_size=1.3", fc=col, ec=col, lw=2, zorder=3))
        ax.add_patch(plt.Rectangle((x, y + 17.5), w, 4, fc=col, ec=col, lw=0, zorder=3))
        ax.text(x + w / 2, y + 24, t, ha="center", va="center", fontsize=14, fontweight="bold", color="white", zorder=4)
        ax.text(x + w / 2, y + 20.2, q, ha="center", va="center", fontsize=11.5, color="white", style="italic", zorder=4)
        ax.text(x + w / 2, y + 8.7, c, ha="center", va="center", fontsize=11.5, color=TEXTE, zorder=4, linespacing=1.35)
        if i < 2:
            fleche(ax, (x + w, y + 16), (x + 34, y + 18.5), lw=2.8, c=ARDOISE)
    fleche(ax, (2, 2.6), (98, 2.6), c=SABLE, lw=3)
    ax.text(50, 4.6, "valeur pour la décision et anticipation croissantes", ha="center", va="bottom", fontsize=11.5, color=ARDOISE, fontweight="bold")
    sauver(fig, "bi_predictive.png")


if __name__ == "__main__":
    solution(); kanban(); gimsi(); crispdm(); chaine_bi(); etl_elt(); bi_predictive()
