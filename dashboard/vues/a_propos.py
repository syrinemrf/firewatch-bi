import streamlit as st

from lib.db import requete, valeur
from lib.ui import ACCENT, EAU, NEUTRE, entete, palette, source

p = entete("À propos du projet",
           "Architecture, méthodologie et innovations. FireWatch BI est un observatoire décisionnel des feux de végétation "
           "dans le nord de la Tunisie, conçu comme projet de fin d'études en Business Intelligence.")

# ------------------------------------------------------------------ architecture
st.markdown("### Architecture déployée")
st.markdown(f"""
<div style="border:1px solid {p['bord']};border-radius:8px;padding:16px 20px;background:{p['carte']};font-family:monospace;font-size:.82rem;line-height:1.9">
<b>Sources</b><br>
&nbsp;&nbsp;NASA FIRMS (VIIRS S-NPP 375 m) ───┐<br>
&nbsp;&nbsp;Open-Meteo (ERA5 + ECMWF IFS) ────┤<br>
&nbsp;&nbsp;FireSpreadNet (U-Net + Attention) ──┘<br>
<br>
<b>ETL (Talend Open Studio 8)</b><br>
&nbsp;&nbsp;J0 : collecte feux + météo ──▶ J1 : chargement zones<br>
&nbsp;&nbsp;J2 : fait détections ──▶ J3 : fait météo + IDF<br>
&nbsp;&nbsp;J4 : contrôle qualité ──▶ J5 : simulations + SHAP<br>
<br>
<b>Entrepôt (PostgreSQL / Neon)</b><br>
&nbsp;&nbsp;stg (staging) ──▶ dwh (constellation) ──▶ ops (traçabilité)<br>
<br>
<b>Restitution</b><br>
&nbsp;&nbsp;Streamlit (6 pages, temps réel) + Power BI Desktop (5 pages)<br>
<br>
<b>Automatisation</b><br>
&nbsp;&nbsp;GitHub Actions (toutes les 3 h) + tâche planifiée Windows (30 min)
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ innovations
st.markdown("### Innovations")
c1, c2 = st.columns(2)
with c1:
    st.markdown(f"""
<div style="border:1px solid {p['bord']};border-radius:8px;padding:14px 16px;background:{p['carte']};min-height:320px">
<div style="font-size:.74rem;text-transform:uppercase;letter-spacing:.05em;color:{p['doux']};font-weight:600">Contribution 1</div>
<div style="font-size:1.1rem;font-weight:650;margin:4px 0 8px">Indice de Danger FireWatch (IDF)</div>
<div style="font-size:.88rem;line-height:1.6;color:{p['texte']}">
<b>Régression logistique explicable</b> entraînée sur 2024-2025 (4 386 jours-zone) et évaluée sur 2026 (année jamais vue).
Prédit la probabilité qu'au moins un feu soit détecté dans une zone un jour donné.<br><br>
<b>Variables :</b> température max, humidité min, vent max, saisonnalité, effet zone.<br>
<b>Sortie :</b> probabilité calibrée + 5 classes de danger (très faible → très élevé).<br>
<b>Explicabilité :</b> chaque prévision est décomposée en contributions individuelles stockées dans l'entrepôt.<br>
<b>Avantage :</b> surpasse un score de vigilance à 4 variables (AUC 2026 supérieure) tout en restant interprétable.
</div>
</div>
""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""
<div style="border:1px solid {p['bord']};border-radius:8px;padding:14px 16px;background:{p['carte']};min-height:320px">
<div style="font-size:.74rem;text-transform:uppercase;letter-spacing:.05em;color:{p['doux']};font-weight:600">Contribution 2</div>
<div style="font-size:1.1rem;font-weight:650;margin:4px 0 8px">Simulation FireSpreadNet + SHAP</div>
<div style="font-size:.88rem;line-height:1.6;color:{p['texte']}">
<b>Modèle U-Net avec mécanisme d'Attention</b> (Huot et al., IEEE TGRS 2022), appliqué au nord tunisien pour simuler
la propagation jour par jour à partir de vrais départs de feu.<br><br>
<b>Scénarios :</b> météo observée, canicule, humide, vent fort, vent très fort.<br>
<b>Explicabilité :</b> valeurs SHAP sur chaque variable d'entrée → le décideur sait pourquoi le modèle prévoit
telle surface brûlée.<br>
<b>Usage :</b> dimensionner les moyens d'intervention en fonction du pire scénario météo crédible.
</div>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ qualité de la chaîne
st.markdown("### Qualité et traçabilité")
st.markdown(f"""
<div style="font-size:.88rem;line-height:1.7;color:{p['texte']}">

Le projet implémente une chaîne <b>ETL complète dans Talend</b> avec contrôle qualité intégré :

<ul style="margin:8px 0">
<li><b>Règles métier (R1-R12)</b> : filtrage des sources fixes (torchères, usines), exclusion des points en mer ou hors du pays,
déduction du type de source quand absent, calcul de la confiance cumulée.</li>
<li><b>Contrôle croisé (J4)</b> : chaque mesure calculée en Java dans les tMap est recalculée en SQL pur ;
l'écart est journalisé dans <code>ops.controle_qualite</code>.</li>
<li><b>Traçabilité complète</b> : chaque lot ETL est tracé dans <code>ops.lot</code> avec statut, durée, lignes lues/chargées/rejetées ;
chaque rejet est individuel dans <code>ops.rejet</code> avec la cause.</li>
<li><b>Fraîcheur des données</b> : le tableau de bord détecte automatiquement si les données sont périmées et adapte
ses recommandations (3 niveaux : à jour, en retard, périmé).</li>
</ul>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ chiffres clés
st.markdown("### Chiffres clés de l'entrepôt")
try:
    stats = {
        "Détections brutes chargées": valeur("SELECT count(*) FROM dwh.f_detection"),
        "Détections retenues (feux de végétation)": valeur("SELECT count(*) FROM dwh.f_detection WHERE est_feu_vegetation"),
        "Jours-zone avec météo": valeur("SELECT count(*) FROM dwh.f_meteo_jour"),
        "Simulations de propagation": valeur("SELECT count(DISTINCT execution_code) FROM dwh.f_simulation_pas"),
        "Pas de simulation": valeur("SELECT count(*) FROM dwh.f_simulation_pas"),
        "Lots ETL tracés": valeur("SELECT count(*) FROM ops.lot"),
        "Contrôles qualité exécutés": valeur("SELECT count(*) FROM ops.controle_qualite"),
    }
    cols = st.columns(4)
    for i, (k, v) in enumerate(stats.items()):
        cols[i % 4].metric(k, f"{int(v):,}".replace(",", " ") if v else "–")
except Exception:
    st.caption("Connexion à la base nécessaire pour afficher les statistiques.")

# ------------------------------------------------------------------ sources et crédits
st.markdown("### Sources de données")
st.markdown(f"""
| Source | Données | Licence / accès |
|---|---|---|
| **NASA FIRMS** | Détections VIIRS S-NPP 375 m (archive + temps réel) | Libre, clé API gratuite |
| **Open-Meteo** | Réanalyse ERA5 + prévisions ECMWF IFS (température, humidité, vent, pluie) | Libre (licence CC-BY 4.0) |
| **geoBoundaries** | Contour de la Tunisie (ADM0) | Libre (CC-BY 4.0) |
| **Huot et al. 2022** | Jeu d'entraînement Next Day Wildfire Spread | IEEE TGRS, poids pré-entraînés |
""")

st.markdown("### Outils")
st.markdown("""
| Outil | Rôle |
|---|---|
| **Talend Open Studio 8** | ETL : extraction, transformation (tMap + Java), chargement |
| **PostgreSQL 16 / Neon** | Entrepôt de données (schémas stg, dwh, ops) |
| **Streamlit** | Tableau de bord interactif (6 pages, déploiement Cloud) |
| **Power BI Desktop** | Tableau de bord statique (5 pages, format PBIP) |
| **GitHub Actions** | Automatisation temps réel (toutes les 3 heures) |
| **Python** | Calibration IDF, inférence FireSpreadNet, SHAP, générateur Power BI |
""")

st.divider()
st.markdown(f"""
<div style="text-align:center;color:{p['doux']};font-size:.85rem;line-height:1.8">
<b>Syrine Maaref</b> et <b>Dorra Trabelsi</b><br>
Cycle ingénieur, spécialité Business Intelligence<br>
IT Business School (ITBS), Nabeul<br>
Encadrante : Dr Kaouther Ben Ali
</div>
""", unsafe_allow_html=True)
