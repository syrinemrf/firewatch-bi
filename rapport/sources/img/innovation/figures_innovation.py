# -*- coding: utf-8 -*-
"""Figures du chapitre 4 (innovation). Toutes les valeurs viennent de recherche/resultats_etude.json,
recherche/idf_modele.json et data/verification/*.csv : rien n'est saisi à la main.
Usage : python figures_innovation.py"""
import json, os, math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.abspath(os.path.join(ICI, "..", "..", "..", ".."))
R = json.load(open(os.path.join(RACINE, "recherche", "resultats_etude.json"), encoding="utf-8"))
P = json.load(open(os.path.join(RACINE, "recherche", "resultats_previsions.json"), encoding="utf-8"))  # J+1 à J+7, prévisions recalculées
M = json.load(open(os.path.join(RACINE, "recherche", "idf_modele.json"), encoding="utf-8"))
V = os.path.join(RACINE, "data", "verification")

BRIQUE, SARCELLE, MARINE, OLIVE, PRUNE, SABLE, ARDOISE = "#B4441B", "#3B7E8C", "#1F3A5F", "#6B8E23", "#8E5EA2", "#C9A26B", "#5A6B7B"
TEXTE, GRILLE, CLAIR = "#2B2B2B", "#DDD8CF", "#F6F3EF"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.edgecolor": "#8A9199", "axes.labelcolor": TEXTE,
                     "xtick.color": TEXTE, "ytick.color": TEXTE, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 14, "axes.titleweight": "bold", "figure.dpi": 200, "savefig.bbox": "tight"})

def fr(x, n=3):
    return f"{x:.{n}f}".replace(".", ",")

def pct(x, n=1):
    return f"{100 * x:.{n}f}".replace(".", ",") + " %"

def sauver(fig, nom):
    fig.savefig(os.path.join(ICI, nom), facecolor="white")
    plt.close(fig)
    print(nom)

# 1. comparaison des indicateurs (AUC 2026 et intervalle de confiance)
ind = R["test_2026"]["indicateurs"]
libelles = {
    "Score de vigilance": "Score de vigilance à seuils",
    "Indice HDW": "Indice HDW (chaleur, sécheresse, vent)",
    "FWI canadien (brut)": "FWI canadien brut",
    "FWI calibré": "FWI canadien calibré sur la zone",
    "Première version": "Première version de l'indice\n(météo, saison, zone)",
    "Climatologie": "Climatologie par zone et par mois",
    "Saison propre": "Saison propre à chaque zone",
    "Saison par zone + météo": "Saison par zone + météo",
    "IDF FireWatch": "IDF FireWatch\n(saison par zone + météo + activité satellite)",
}
lignes = []
for i in ind:
    for cle, lib in libelles.items():
        if i["indicateur"].startswith(cle):
            lignes.append((lib, i["AUC"], i["AUC_IC95"], cle))
fig, ax = plt.subplots(figsize=(10, 6.2))
y = np.arange(len(lignes))
coul = [BRIQUE if l[3] == "IDF FireWatch" else (MARINE if l[3] == "Climatologie" else SARCELLE) for l in lignes]
auc = [l[1] for l in lignes]
err = [[l[1] - l[2][0] for l in lignes], [l[2][1] - l[1] for l in lignes]]
ax.barh(y, [a - 0.5 for a in auc], left=0.5, color=coul, height=0.62, xerr=err, error_kw=dict(ecolor=TEXTE, capsize=3, lw=1))
for k, l in enumerate(lignes):
    ax.text(l[2][1] + 0.008, k, fr(l[1]), va="center", fontsize=12, fontweight="bold" if l[3] == "IDF FireWatch" else "normal")
ax.set_yticks(y); ax.set_yticklabels([l[0] for l in lignes]); ax.invert_yaxis()
ax.set_xticks([.5, .6, .7, .8, .9]); ax.set_xticklabels(["0,5", "0,6", "0,7", "0,8", "0,9"])
ax.set_xlim(0.5, 0.97); ax.set_xlabel("AUC sur 2026, année de test (0,5 = hasard, 1 = parfait)")
ax.xaxis.grid(True, color=GRILLE); ax.set_axisbelow(True)
ax.set_title("Pouvoir de discrimination des indicateurs comparés", loc="left")
sauver(fig, "comparaison_indicateurs.png")

# 2. erreur de Brier des indicateurs probabilistes
pb = [(l, i) for i in ind for c, l in libelles.items() if i["indicateur"].startswith(c) and "brier" in i]
fig, ax = plt.subplots(figsize=(10, 4.6))
y = np.arange(len(pb))
coul = [BRIQUE if "IDF FireWatch" in l else (MARINE if "Climatologie" in l else SARCELLE) for l, _ in pb]
b = [i["brier"] for _, i in pb]
err = [[i["brier"] - i["brier_IC95"][0] for _, i in pb], [i["brier_IC95"][1] - i["brier"] for _, i in pb]]
ax.barh(y, b, color=coul, height=0.62, xerr=err, error_kw=dict(ecolor=TEXTE, capsize=3, lw=1))
for k, (_, i) in enumerate(pb):
    ax.text(i["brier_IC95"][1] + 0.003, k, fr(i["brier"], 4), va="center", fontsize=12)
ax.set_yticks(y); ax.set_yticklabels([l for l, _ in pb]); ax.invert_yaxis()
ax.set_xticks([0, .05, .1, .15, .2]); ax.set_xticklabels(["0", "0,05", "0,10", "0,15", "0,20"])
ax.set_xlim(0, 0.2); ax.set_xlabel("Score de Brier sur 2026 (plus bas = meilleur)")
ax.xaxis.grid(True, color=GRILLE); ax.set_axisbelow(True)
ax.set_title("Erreur des probabilités annoncées", loc="left")
sauver(fig, "brier_indicateurs.png")

# 3. fiabilité par classe de danger
fc = P["fiabilite_par_classe_j1"]
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(fc)); w = 0.38
ax.bar(x - w / 2, [c["annonce"] for c in fc], w, color=BRIQUE, label="Probabilité annoncée par l'indice")
ax.bar(x + w / 2, [c["observe"] for c in fc], w, color=SARCELLE, label="Fréquence de feu observée")
for k, c in enumerate(fc):
    ax.text(k - w / 2, c["annonce"] + 0.012, pct(c["annonce"], 0), ha="center", fontsize=11)
    ax.text(k + w / 2, c["observe"] + 0.012, pct(c["observe"], 0), ha="center", fontsize=11)
ax.set_xticks(x); ax.set_xticklabels([f"{c['classe']}\n({c['n']} jours-zone)" for c in fc])
ax.set_ylim(0, 0.9); ax.set_yticks([0, .2, .4, .6, .8]); ax.set_yticklabels(["0 %", "20 %", "40 %", "60 %", "80 %"])
ax.yaxis.grid(True, color=GRILLE); ax.set_axisbelow(True); ax.legend(frameon=False, loc="upper left")
ax.set_title("Fiabilité par classe de danger, prévisions à J+1 de 2026", loc="left")
sauver(fig, "fiabilite_classes.png")

# 4. gain selon l'échéance
pe = P["par_echeance_2026"]
fig, ax = plt.subplots(figsize=(10, 4.8))
x = [p["echeance_j"] for p in pe]
g = [p["gain_brier_vs_climatologie"] for p in pe]
err = [[p["gain_brier_vs_climatologie"] - p["gain_brier_IC95"][0] for p in pe], [p["gain_brier_IC95"][1] - p["gain_brier_vs_climatologie"] for p in pe]]
ax.bar(x, g, color=BRIQUE, width=0.62, yerr=err, error_kw=dict(ecolor=TEXTE, capsize=4, lw=1))
for p in pe:
    ax.text(p["echeance_j"], 0.006, pct(p["gain_brier_vs_climatologie"]), ha="center", color="white", fontsize=11, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels([f"J+{k}" for k in x]); ax.set_ylim(0, 0.25)
ax.set_yticks([0, .05, .1, .15, .2, .25]); ax.set_yticklabels(["0 %", "5 %", "10 %", "15 %", "20 %", "25 %"])
ax.set_ylabel("Erreur de Brier en moins\nque la climatologie"); ax.set_xlabel("Échéance de la prévision (jours d'avance)")
ax.yaxis.grid(True, color=GRILLE); ax.set_axisbelow(True)
ax.set_title("Gain de l'indice sur la climatologie selon l'échéance (2026)", loc="left")
sauver(fig, "gain_echeance.png")

# 5. validation croisée par année
va = R["validation_par_annee"]
fig, ax = plt.subplots(figsize=(10, 4.8))
x = np.arange(len(va)); w = 0.26
series = [("AUC_FWI_calibre", "FWI calibré", SABLE), ("AUC_climatologie", "Climatologie par zone et par mois", MARINE), ("AUC_IDF", "IDF FireWatch", BRIQUE)]
for k, (cle, lib, c) in enumerate(series):
    ax.bar(x + (k - 1) * w, [v[cle] for v in va], w, color=c, label=lib)
    for j, v in enumerate(va):
        ax.text(j + (k - 1) * w, v[cle] + 0.006, fr(v[cle]), ha="center", fontsize=10.5)
ax.set_xticks(x); ax.set_xticklabels([f"Test sur {v['annee_test']}" for v in va])
ax.set_yticks([.6, .7, .8, .9]); ax.set_yticklabels(["0,6", "0,7", "0,8", "0,9"])
ax.set_ylim(0.6, 0.98); ax.set_ylabel("AUC"); ax.set_xlabel("Modèle appris sur les deux autres années"); ax.yaxis.grid(True, color=GRILLE); ax.set_axisbelow(True)
ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.02))
ax.set_title("Validation croisée par année", loc="left", pad=28)
sauver(fig, "validation_annees.png")

# 6. garde-fou : biais glissant de l'ancien indice et de l'IDF
ga = pd.read_csv(os.path.join(V, "garde_fou_ancien_indice.csv"), parse_dates=["date_jour"])
gi = pd.read_csv(os.path.join(V, "garde_fou_idf.csv"), parse_dates=["date_jour"])
ga = ga[ga.date_jour >= "2026-01-01"]; gi = gi[gi.date_jour >= "2026-01-01"]
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.axhline(0, color=TEXTE, lw=0.8)
ax.plot(ga.date_jour, ga.biais, color=SARCELLE, lw=2.6, label="Ancien indice, calé sur un seul satellite : biais significatif, corrigé")
ax.plot(gi.date_jour, gi.biais, color=BRIQUE, lw=2.6, label="IDF FireWatch : biais non significatif, aucune correction")
mois = pd.date_range("2026-01-01", "2026-12-01", freq="MS")
ax.set_xticks(mois); ax.set_xticklabels(["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."])
ax.set_ylim(-0.30, 0.10)
ax.set_yticks([-.3, -.2, -.1, 0, .1]); ax.set_yticklabels(["-30 %", "-20 %", "-10 %", "0 %", "+10 %"])
ax.set_ylabel("Biais mesuré sur 180 jours\n(annoncé moins observé)"); ax.set_xlabel("2026")
ax.yaxis.grid(True, color=GRILLE); ax.set_axisbelow(True); ax.legend(frameon=False, loc="upper left")
ax.set_title("Ce que mesure le garde-fou, jour après jour", loc="left")
sauver(fig, "garde_fou_biais.png")

# 7. garde-fou : effet sur l'erreur
gf = {(g["indice"][:6], g["echeance_j"]): g for g in R["garde_fou"]["resultats_2026"]}
anc = gf[("ancien", 1)]
fig, ax = plt.subplots(figsize=(10, 4.4))
noms = ["Ancien indice\nsans garde-fou", "Ancien indice\navec garde-fou", "IDF FireWatch\nsans garde-fou", "IDF FireWatch\navec garde-fou"]
b1 = P["par_echeance_2026"][0]["brier"]
assert P["garde_fou_idf_j1"]["jours_corriges"] == 0        # jamais déclenché : même erreur avec et sans
vals = [anc["brier_sans_garde_fou"], anc["brier_avec_garde_fou"], b1, b1]
ax.bar(range(4), vals, color=[SARCELLE, SARCELLE, BRIQUE, BRIQUE], width=0.6)
ax.axhline(anc["brier_climatologie"], color=MARINE, lw=1.6, ls="--")
ax.text(3.42, anc["brier_climatologie"] + 0.003, "climatologie", color=MARINE, ha="right", fontsize=11)
for k, v in enumerate(vals):
    ax.text(k, v + 0.004, fr(v, 4), ha="center", fontsize=12)
ax.set_xticks(range(4)); ax.set_xticklabels(noms); ax.set_ylim(0, 0.22)
ax.set_yticks([0, .05, .1, .15, .2]); ax.set_yticklabels(["0", "0,05", "0,10", "0,15", "0,20"])
ax.set_ylabel("Score de Brier à J+1 (2026)"); ax.yaxis.grid(True, color=GRILLE); ax.set_axisbelow(True)
ax.set_title("Le garde-fou corrige un indice biaisé et laisse intact un indice juste", loc="left")
sauver(fig, "garde_fou_effet.png")

# 8. valeur économique (coût / perte)
cp = pd.read_csv(os.path.join(V, "valeur_cout_perte.csv"))
cp = cp[(cp.echeance_j == 1) & (cp.rapport_cout_perte <= 0.8)]
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.plot(cp.rapport_cout_perte, cp.valeur_IDF, color=BRIQUE, lw=2.8, label="IDF FireWatch")
ax.plot(cp.rapport_cout_perte, cp.valeur_climatologie, color=MARINE, lw=2.8, ls="--", label="Climatologie par zone et par mois")
ax.axhline(0, color=TEXTE, lw=0.8)
ax.set_ylim(-0.15, 0.75); ax.set_xlim(0, 0.8)
ax.set_xticks([0, .1, .2, .3, .4, .5, .6, .7, .8]); ax.set_xticklabels(["0", "0,1", "0,2", "0,3", "0,4", "0,5", "0,6", "0,7", "0,8"])
ax.set_yticks([0, .2, .4, .6]); ax.set_yticklabels(["0", "0,2", "0,4", "0,6"])
ax.set_xlabel("Rapport coût / perte du décideur (coût d'une mobilisation rapporté à la perte évitée)")
ax.set_ylabel("Valeur économique relative\n(1 = prévision parfaite)")
ax.yaxis.grid(True, color=GRILLE); ax.set_axisbelow(True); ax.legend(frameon=False, loc="upper right")
ax.set_title("Valeur de la prévision à J+1 pour la décision de mobilisation (2026)", loc="left")
sauver(fig, "valeur_cout_perte.png")

# 9. apport de chaque satellite
ms = R["multi_satellite"]
fig, ax = plt.subplots(figsize=(10, 4.2))
noms = ["Suomi NPP seul", "NOAA-20 seul", "NOAA-21 seul", "Les trois satellites"]
vals = [ms["vus_par_S-NPP"], ms["vus_par_NOAA-20"], ms["vus_par_NOAA-21"], ms["jours_zone_avec_feu"]]
ax.barh(range(4), vals, color=[SARCELLE, SARCELLE, SARCELLE, BRIQUE], height=0.6)
for k, v in enumerate(vals):
    ax.text(v + 15, k, f"{v:,}".replace(",", " ") + f"  ({pct(v / ms['jours_zone_avec_feu'], 0)})", va="center", fontsize=12)
ax.set_yticks(range(4)); ax.set_yticklabels(noms); ax.invert_yaxis(); ax.set_xlim(0, 1950)
ax.set_xlabel(f"Jours-zone avec au moins un feu détecté ({ms['periode'].replace(' au ', ' au ')})")
ax.xaxis.grid(True, color=GRILLE); ax.set_axisbelow(True)
ax.set_title("Aucun satellite ne voit seul tous les jours de feu", loc="left")
sauver(fig, "apport_satellites.png")

# 10. saison propre à chaque zone (à météo moyenne, sans feu récent)
zones = {"N1": "N1 Jendouba sud", "N2": "N2 Béja", "N3": "N3 Nabeul ouest", "N4": "N4 Jendouba nord", "N5": "N5 Bizerte", "N6": "N6 Cap Bon"}
coul = [BRIQUE, SARCELLE, MARINE, OLIVE, PRUNE, SABLE]
j = np.arange(1, 366)
a = 2 * math.pi * (j - 213) / 365.25
moy = M["moyennes"]
base = M["b0"] + M["meteo"]["tmax_c"] * moy["tmax_c"] + M["meteo"]["humidite_min_pct"] * moy["humidite_min_pct"]
fig, ax = plt.subplots(figsize=(10, 4.8))
for (z, lib), c in zip(zones.items(), coul):
    lg = base + M["zone"][z] + M["cos"][z] * np.cos(a) + M["sin"][z] * np.sin(a)
    ax.plot(j, 1 / (1 + np.exp(-lg)), color=c, lw=2.4, label=lib)
ax.set_xticks([1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335])
ax.set_xticklabels(["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."])
ax.set_yticks([0, .2, .4, .6, .8]); ax.set_yticklabels(["0 %", "20 %", "40 %", "60 %", "80 %"]); ax.set_xlim(1, 365)
ax.set_ylabel("Probabilité de feu\nà météo moyenne, sans feu récent")
ax.yaxis.grid(True, color=GRILLE); ax.set_axisbelow(True); ax.legend(frameon=False, ncol=2, loc="upper left")
ax.set_title("Chaque zone a sa propre saison des feux", loc="left")
sauver(fig, "saison_par_zone.png")

# ---------- schémas ----------
def boite(ax, x, y, w, h, titre, lignes=(), c=SARCELLE, fs=11.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=c, ec="none"))
    if lignes:
        ax.text(x + w / 2, y + h - 0.2, titre, ha="center", va="top", color="white", fontsize=fs, fontweight="bold")
        ax.text(x + w / 2, y + h - 0.62, "\n".join(lignes), ha="center", va="top", color="white", fontsize=fs - 1.8, linespacing=1.35)
    else:
        ax.text(x + w / 2, y + h / 2, titre, ha="center", va="center", color="white", fontsize=fs, fontweight="bold")

def fleche(ax, p1, p2, txt=None, c=ARDOISE, rad=0.0, dy=0.14):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=18, lw=2, color=c, connectionstyle=f"arc3,rad={rad}"))
    if txt:
        ax.text((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + dy, txt, ha="center", va="bottom", fontsize=10, color=TEXTE)

# 11. boucle de l'indice auto-vérifié
fig, ax = plt.subplots(figsize=(12, 6.2)); ax.set_xlim(0, 12); ax.set_ylim(0, 6.2); ax.axis("off")
boite(ax, 0.2, 4.2, 2.7, 1.7, "Trois sources", ["saison propre à la zone", "météo observée et prévue", "feux récents vus par satellite"], MARINE)
boite(ax, 3.7, 4.2, 2.8, 1.7, "1. Prévoir", ["tMap du job J3 (Talend)", "probabilité de feu par zone", "du jour même à J+7"], BRIQUE)
boite(ax, 7.3, 4.2, 2.2, 1.7, "2. Archiver", ["f_prevision_idf :", "zone, jour visé,", "jour d'émission"], SARCELLE)
boite(ax, 10.1, 4.2, 1.75, 1.7, "Décider", ["Power BI :", "seuil d'alerte,", "plan à 7 jours"], OLIVE)
boite(ax, 7.3, 1.1, 2.2, 1.7, "3. Vérifier", ["vues SQL : Brier,", "AUC, biais,", "par échéance"], SARCELLE)
boite(ax, 3.7, 1.1, 2.8, 1.7, "4. Garde-fou", ["biais sur 180 jours,", "correction seulement", "si l'écart est significatif"], PRUNE)
boite(ax, 10.1, 1.1, 1.75, 1.7, "Observation", ["feu vu ou non", "par satellite", "ce jour-là"], MARINE)
fleche(ax, (2.95, 5.05), (3.65, 5.05)); fleche(ax, (6.55, 5.05), (7.25, 5.05)); fleche(ax, (9.55, 5.05), (10.05, 5.05))
fleche(ax, (8.4, 4.15), (8.4, 2.85)); ax.text(8.55, 3.5, "quand le jour visé\nest passé", fontsize=10.5, color=TEXTE, va="center")
fleche(ax, (10.05, 1.95), (9.55, 1.95))
fleche(ax, (7.25, 1.95), (6.55, 1.95))
fleche(ax, (5.1, 2.85), (5.1, 4.15)); ax.text(4.95, 3.5, "correction du niveau\nde l'indice", fontsize=10.5, color=TEXTE, va="center", ha="right")
ax.text(0.2, 1.95, "La boucle tourne à chaque\npassage de la chaîne :\nl'indice est jugé sur ses\npropres prévisions passées.", fontsize=11, color=TEXTE, style="italic", va="center")
sauver(fig, "boucle_idf.png")

# 12. architecture temps réel et déploiement
fig, ax = plt.subplots(figsize=(12, 6.0)); ax.set_xlim(0, 12); ax.set_ylim(0, 6.0); ax.axis("off")
ax.add_patch(FancyBboxPatch((2.75, 0.55), 6.0, 5.0, boxstyle="round,pad=0.02,rounding_size=0.15", fc=CLAIR, ec=ARDOISE, lw=1.4, ls="--"))
ax.text(5.75, 5.22, "GitHub Actions : un passage par heure", ha="center", fontsize=12, color=ARDOISE, fontweight="bold")
boite(ax, 0.15, 3.25, 2.2, 1.5, "NASA FIRMS", ["3 satellites VIIRS,", "détections en", "temps quasi réel"], MARINE)
boite(ax, 0.15, 1.05, 2.2, 1.5, "Open-Meteo", ["météo observée", "et prévision", "ECMWF à 7 jours"], MARINE)
boite(ax, 3.0, 3.25, 2.45, 1.5, "Jobs de collecte", ["J0_nasa_nrt, J0_meteo", "(tJava, client Kafka)"], BRIQUE)
boite(ax, 3.0, 1.05, 2.45, 1.5, "Apache Kafka", ["firewatch.detections", "firewatch.meteo"], PRUNE)
boite(ax, 6.05, 1.05, 2.45, 1.5, "J0_kafka_fichiers", ["consomme, fusionne,", "fichiers d'atterrissage"], BRIQUE)
boite(ax, 6.05, 3.25, 2.45, 1.5, "Jobs J1 à J5", ["transit, faits, indice,", "contrôles, garde-fou"], BRIQUE)
boite(ax, 9.35, 3.25, 2.5, 1.5, "Neon (PostgreSQL)", ["entrepôt de production,", "schémas stg, dwh, ops"], SARCELLE)
boite(ax, 9.35, 1.05, 2.5, 1.5, "Power BI", ["7 pages, seuil d'alerte,", "actualisation planifiée"], OLIVE)
fleche(ax, (2.4, 4.0), (2.95, 4.0)); fleche(ax, (2.4, 2.1), (2.95, 3.5))
fleche(ax, (4.22, 3.2), (4.22, 2.6)); ax.text(4.35, 2.9, "publie", fontsize=10.5, color=TEXTE, va="center")
fleche(ax, (5.5, 1.8), (6.0, 1.8))
fleche(ax, (7.27, 2.6), (7.27, 3.2))
fleche(ax, (8.55, 4.0), (9.3, 4.0)); ax.text(8.92, 4.12, "charge", fontsize=9, color=TEXTE, ha="center", va="bottom")
fleche(ax, (10.6, 3.2), (10.6, 2.6)); ax.text(10.75, 2.9, "importe", fontsize=10.5, color=TEXTE, va="center")
ax.add_patch(FancyArrowPatch((5.5, 4.3), (6.0, 4.3), arrowstyle="-|>", mutation_scale=14, lw=1.4, color=ARDOISE, ls="--"))
ax.text(5.75, 4.86, "secours : mode direct si Kafka est injoignable", ha="center", fontsize=10, color=ARDOISE, style="italic")
sauver(fig, "architecture_temps_reel.png")
