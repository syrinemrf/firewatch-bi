import datetime as dt

import pandas as pd
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st

from lib.db import requete
from lib.geo import contour_tunisie, hex_rgb, nom_zone, zones_voronoi
from lib.ui import ACCENT, COULEUR_CLASSE, date_longue, decision, entete, kpi, nombre, palette, pastille, source, style_carte

p = entete("Surveillance temps réel",
           "La chaîne Talend J_TEMPS_REEL interroge NASA FIRMS (feux quasi temps réel, latence de 3 h environ) et Open-Meteo toutes les "
           "30 minutes, recalcule les mesures et l'indice de danger. Cette page se met à jour seule chaque minute.")

c1, c2 = st.columns([1, 3])
demo = c1.toggle("Rejouer un épisode passé", value=False, help="Affiche la situation telle qu'elle était à une date passée, avec les données réelles de l'entrepôt.")
if demo:
    jour = c2.date_input("Situation du", value=dt.date(2026, 7, 20), min_value=dt.date(2024, 1, 8), max_value=dt.date(2026, 11, 1), format="DD/MM/YYYY")
    st.info(f"Rejeu : situation du {jour:%d/%m/%Y} à 14 h UTC.")


@st.fragment(run_every="60s")
def suivi():
    maintenant = pd.Timestamp(jour, tz="UTC") + pd.Timedelta(hours=14) if demo else pd.Timestamp.now(tz="UTC")
    f = requete("SELECT * FROM dwh.v_fraicheur").iloc[0]
    det = requete("""SELECT observation_utc, latitude::float8 AS lat, longitude::float8 AS lon, zone_code, frp_mw::float8 AS frp,
                            confiance_niveau, jour_nuit, flux_origine
                     FROM dwh.v_detection_retenue
                     WHERE observation_utc > CAST(:t AS timestamptz) - interval '7 days' AND observation_utc <= CAST(:t AS timestamptz)
                     ORDER BY observation_utc DESC""", t=maintenant.isoformat())
    det["age_h"] = (maintenant - pd.to_datetime(det.observation_utc, utc=True)).dt.total_seconds() / 3600
    prev = requete("""SELECT date_jour, zone_code, statut_meteo, probabilite_feu::float8 AS p, classe_danger, facteur_principal
                      FROM dwh.v_jour_zone WHERE date_jour BETWEEN CAST(:d AS date) AND CAST(:d AS date) + 3 ORDER BY date_jour, zone_code""",
                   d=maintenant.tz_convert("Africa/Tunis").date())
    lots = requete("""SELECT job, flux, debut, statut, duree_s, lignes_lues, lignes_chargees, lignes_rejetees FROM dwh.v_kpi_technique
                      ORDER BY debut DESC LIMIT 12""")

    age = (pd.Timestamp.now(tz="UTC") - pd.Timestamp(f.derniere_maj_reussie).tz_convert("UTC")).total_seconds() / 3600
    d24 = det[det.age_h <= 24]
    fort = prev[prev.classe_danger.isin(["élevé", "très élevé"])]
    c = st.columns(4)
    kpi(c[0], "Feux sur 24 heures", nombre(len(d24)), f"{nombre(d24.frp.sum(), 0)} MW cumulés", accent=len(d24) > 0)
    kpi(c[1], "Feux sur 7 jours", nombre(len(det)), f"{det.zone_code.nunique()} zone(s) touchée(s)")
    kpi(c[2], "Zones en danger élevé", nombre(fort.zone_code.nunique()), "aujourd'hui et 3 jours suivants", accent=len(fort) > 0)
    kpi(c[3], "Fraîcheur des données", f"{nombre(age, 1)} h" if not demo else "rejeu",
        f"{int(f.nb_lots_en_echec)} lot(s) en échec · {pd.Timestamp.now(tz='UTC'):%H:%M} UTC")

    if len(d24):
        z = d24.groupby("zone_code").size().sort_values(ascending=False)
        decision("Action immédiate", f"{len(d24)} feu(x) actif(s) détecté(s) en 24 h, principalement en <b>{nom_zone(z.index[0])}</b>. "
                 "Vérifier sur place les détections de confiance élevée et informer la protection civile du secteur.")
    elif len(fort):
        decision("Action préventive", "Aucun feu actif en 24 h, mais danger élevé prévu en "
                 + ", ".join(f"<b>{nom_zone(z)}</b>" for z in fort.zone_code.unique()) + " : maintenir les patrouilles.")
    else:
        decision("Situation", "Aucun feu actif détecté en 24 h et aucun danger élevé prévu : surveillance normale.")

    g1, g2 = st.columns([3, 2])
    with g1:
        _, fc = zones_voronoi()
        det["r"] = det.age_h.apply(lambda a: 255 if a <= 24 else 110)
        det["couleur"] = det.r.apply(lambda a: hex_rgb(ACCENT, a))
        det["quand"] = det.observation_utc.apply(lambda t: f"{pd.Timestamp(t):%d/%m %H:%M} UTC")
        couches = [pdk.Layer("GeoJsonLayer", fc, filled=False, stroked=True, get_line_color=hex_rgb(p["doux"], 150), line_width_min_pixels=1),
                   pdk.Layer("ScatterplotLayer", det, get_position="[lon, lat]", get_radius=1500, radius_min_pixels=4, get_fill_color="couleur",
                             stroked=True, get_line_color=hex_rgb(p["fond"], 255), line_width_min_pixels=1, pickable=True)]
        ct = contour_tunisie()
        if ct:
            couches.insert(0, pdk.Layer("GeoJsonLayer", ct, filled=False, stroked=True, get_line_color=hex_rgb(p["doux"], 120), line_width_min_pixels=1))
        st.pydeck_chart(pdk.Deck(layers=couches, map_style=style_carte(), initial_view_state=pdk.ViewState(latitude=36.75, longitude=9.6, zoom=7.2),
                                 tooltip={"text": "{zone_code} · {quand}\nFRP {frp} MW · confiance {confiance_niveau}"}), height=420)
        source("Points pleins : moins de 24 h. Points pâles : 1 à 7 jours.")
    with g2:
        st.markdown("**Danger prévu**")
        if len(prev):
            tab = prev.pivot(index="zone_code", columns="date_jour", values="classe_danger")
            pp = prev.pivot(index="zone_code", columns="date_jour", values="p")
            lignes = "".join(
                f"<tr><td style='padding:4px 8px 4px 0;white-space:nowrap'>{nom_zone(z)}</td>" +
                "".join(f"<td style='padding:4px'>{pastille(tab.loc[z, d])}<div style='font-size:.72rem;color:{p['doux']}'>{pp.loc[z, d] * 100:.0f} %</div></td>"
                        for d in tab.columns) + "</tr>" for z in tab.index)
            entete_t = "".join(f"<th style='text-align:left;font-weight:600;font-size:.78rem;color:{p['doux']};padding:4px'>{pd.Timestamp(d):%d/%m}</th>" for d in tab.columns)
            st.markdown(f"<table style='border-collapse:collapse;width:100%'><tr><th></th>{entete_t}</tr>{lignes}</table>", unsafe_allow_html=True)
        else:
            st.caption("Pas de prévision disponible pour cette date.")
        st.markdown("**Dernières exécutions de la chaîne**")
        st.dataframe(lots.assign(debut=pd.to_datetime(lots.debut).dt.strftime("%d/%m %H:%M")), hide_index=True, use_container_width=True, height=240,
                     column_config={"job": "Job", "flux": "Flux", "debut": "Début (UTC)", "statut": "Statut", "duree_s": "Durée (s)",
                                    "lignes_lues": "Lues", "lignes_chargees": "Chargées", "lignes_rejetees": "Rejetées"})


suivi()
