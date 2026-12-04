"""FireWatch BI : aide à la décision face aux feux de végétation dans le nord de la Tunisie.

Lancement local :  streamlit run app.py
Connexion : st.secrets["db_url"] (Streamlit Cloud / Neon) ou variable FIREWATCH_DB_URL.
Thème : clair par défaut ; le thème sombre se choisit dans le menu Paramètres (en haut à droite).
"""
from pathlib import Path

import pandas as pd
import streamlit as st

ICI = Path(__file__).resolve().parent

st.set_page_config(page_title="FireWatch BI", page_icon=str(ICI / "assets/logo/favicon_64.png"), layout="wide", initial_sidebar_state="expanded")

from lib.db import requete  # noqa: E402
from lib.ui import palette, sombre  # noqa: E402

pages = {
    "Décider": [
        st.Page(ICI / "vues/synthese.py", title="Synthèse du jour", default=True),
        st.Page(ICI / "vues/prevision.py", title="Prévision du danger"),
        st.Page(ICI / "vues/temps_reel.py", title="Surveillance temps réel"),
    ],
    "Analyser": [
        st.Page(ICI / "vues/activite.py", title="Activité des feux"),
        st.Page(ICI / "vues/simulation.py", title="Scénarios de propagation"),
    ],
    "Contrôler": [
        st.Page(ICI / "vues/qualite.py", title="Qualité des données"),
    ],
}
suffixe = "_sombre" if sombre() else ""
st.logo(str(ICI / f"assets/logo/logo_compact{suffixe}.svg"), size="large", icon_image=str(ICI / f"assets/logo/mark{suffixe}.svg"))
nav = st.navigation(pages)

with st.sidebar:
    p = palette()
    st.markdown(f"<div style='color:{p['doux']};font-size:.82rem;margin-bottom:.6rem'>Feux de végétation et météo · nord de la Tunisie</div>",
                unsafe_allow_html=True)
    try:
        r = requete("SELECT derniere_maj_reussie, derniere_detection, derniere_reanalyse, nb_lots_en_echec FROM dwh.v_fraicheur").iloc[0]
        age = (pd.Timestamp.now(tz="UTC") - pd.Timestamp(r.derniere_maj_reussie).tz_convert("UTC")).total_seconds() / 3600
        etat = "à jour" if age < 2 else f"dernière mise à jour il y a {age:.0f} h"
        st.markdown(f"<div style='font-size:.8rem;line-height:1.7;color:{p['doux']}'>"
                    f"Chaîne de données : <b style='color:{p['texte']}'>{etat}</b><br>"
                    f"Mise à jour : {pd.Timestamp(r.derniere_maj_reussie):%d/%m/%Y %H:%M} UTC<br>"
                    f"Dernière détection : {pd.Timestamp(r.derniere_detection):%d/%m/%Y}<br>"
                    f"Météo réanalysée jusqu'au {pd.Timestamp(r.derniere_reanalyse):%d/%m/%Y}</div>", unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Base de données injoignable ({e.__class__.__name__}).")
    st.divider()
    st.caption("Sources : NASA FIRMS (VIIRS S-NPP 375 m), Open-Meteo (ERA5, ECMWF IFS), modèle FireSpreadNet (U-Net + Attention). "
               "Chaîne ETL Talend Open Studio, entrepôt PostgreSQL. Indice de Danger FireWatch calibré sur 2024-2025, testé sur 2026.")

nav.run()
