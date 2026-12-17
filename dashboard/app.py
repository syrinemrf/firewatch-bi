"""FireWatch BI : aide à la décision face aux feux de végétation dans le nord de la Tunisie.

Lancement local :  streamlit run app.py
Connexion : st.secrets["db_url"] (Streamlit Cloud / Neon) ou variable FIREWATCH_DB_URL.
Thème : clair par défaut ; le thème sombre se choisit dans le menu Paramètres (en haut à droite).
"""
from pathlib import Path

import streamlit as st

ICI = Path(__file__).resolve().parent

st.set_page_config(page_title="FireWatch BI", page_icon=str(ICI / "assets/logo/favicon_64.png"), layout="wide", initial_sidebar_state="expanded")

from lib.etat import etat_donnees, libelle_etat  # noqa: E402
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
    "Comprendre": [
        st.Page(ICI / "vues/a_propos.py", title="À propos du projet"),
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
        e = etat_donnees()
        texte, couleur = libelle_etat(e)
        fin = f"{e['fin_meteo']:%d/%m/%Y}" if e["fin_meteo"] else "–"
        feu = (f"{e['derniere_detection']:%d/%m/%Y} (il y a {e['jours_sans_feu']} j)" if e["jours_sans_feu"] else
               f"{e['derniere_detection']:%d/%m/%Y %H:%M} UTC") if e["derniere_detection"] is not None else "–"
        st.markdown(f"<div style='font-size:.8rem;line-height:1.7;color:{p['doux']}'>"
                    f"Données : <b style='color:{couleur}'>● {texte}</b><br>"
                    f"Mise à jour : {e['maj']:%d/%m/%Y %H:%M} UTC<br>"
                    f"Dernier feu détecté : {feu}<br>"
                    f"Météo disponible jusqu'au {fin}"
                    + (f"<br><b style='color:#8C1C13'>{e['lots_en_echec']} lot(s) en échec</b>" if e["lots_en_echec"] else "")
                    + "</div>", unsafe_allow_html=True)
    except Exception as ex:
        st.error(f"Base de données injoignable ({ex.__class__.__name__}).")
    st.divider()
    st.caption("Sources : NASA FIRMS (VIIRS S-NPP 375 m), Open-Meteo (ERA5, ECMWF IFS), modèle FireSpreadNet (U-Net + Attention). "
               "Chaîne ETL Talend Open Studio, entrepôt PostgreSQL. Indice de Danger FireWatch calibré sur 2024-2025, testé sur 2026.")

nav.run()
