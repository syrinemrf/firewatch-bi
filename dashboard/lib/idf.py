"""Indice de Danger FireWatch (IDF) : lecture des prévisions et fiche du modèle.

La probabilité, la classe et le facteur principal sont calculés dans le tMap du job Talend J3 (routine FireRoutines) et lus ici
tels quels. La fiche du modèle (assets/idf_modele.json) ne sert qu'à afficher la décomposition complète d'une prévision.
"""
import json
import math
from pathlib import Path

import pandas as pd
import pydeck as pdk
import streamlit as st

from lib.db import requete
from lib.geo import contour_tunisie, hex_rgb, nom_zone, zones_voronoi
from lib.ui import COULEUR_CLASSE, NEUTRE, palette, style_carte

MODELE = json.loads((Path(__file__).resolve().parent.parent / "assets" / "idf_modele.json").read_text(encoding="utf-8"))
LIBELLES = {"tmax_c": "Température maximale", "humidite_min_pct": "Humidité minimale", "vent_max_kmh": "Vent maximal",
            "saison_cos": "Période de l'année", "zone": "Effet propre à la zone"}


def saison_cos(d) -> float:
    doy = pd.Timestamp(d).dayofyear
    return math.cos(2 * math.pi * (doy - 213) / 365.25)


def decomposition(zone, date, tmax, hmin, vent):
    """Contributions (en log-cote) de chaque variable par rapport à une journée moyenne en zone N1."""
    x = {"tmax_c": tmax, "humidite_min_pct": hmin, "vent_max_kmh": vent, "saison_cos": saison_cos(date)}
    lignes = []
    for k, v in MODELE["variables"].items():
        lignes.append((LIBELLES[k], x[k], v["coef"] * (float(x[k]) - v["moyenne"]) / v["ecart_type"]))
    lignes.append((LIBELLES["zone"], None, MODELE["zones"].get(zone, 0.0)))
    return pd.DataFrame(lignes, columns=["variable", "valeur", "contribution"])


@st.cache_data(ttl=60, show_spinner=False)
def previsions():
    """Jour de référence (aujourd'hui s'il existe dans l'entrepôt, sinon le dernier jour connu) et jours suivants."""
    df = requete("""SELECT date_jour, zone_code, statut_meteo, probabilite_feu::float8 AS p, classe_danger, facteur_principal,
                           contribution_principale::float8 AS c, score_vigilance, tmax_c::float8 AS tmax, humidite_min_pct::float8 AS hmin,
                           vent_max_kmh::float8 AS vent, pluie_mm::float8 AS pluie, jours_secs_consecutifs AS secs, rang_zone
                    FROM dwh.v_danger_prevision ORDER BY date_jour, rang_zone""")
    df["date_jour"] = pd.to_datetime(df.date_jour).dt.date
    aujourd = pd.Timestamp.now(tz="Africa/Tunis").date()
    ref = aujourd if (df.date_jour == aujourd).any() else df.date_jour.max()
    return df, ref


def carte_zones(jour: pd.DataFrame, points: pd.DataFrame | None = None, hauteur=380, zoom=6.85):
    """Carte des 6 zones colorées par classe de danger, libellées, avec éventuellement des détections."""
    p = palette()
    _, fc = zones_voronoi()
    info = jour.set_index("zone_code")
    feats = []
    for f in fc["features"]:
        z = f["properties"]["zone"]
        r = info.loc[z] if z in info.index else None
        cl = r.classe_danger if r is not None else None
        g = dict(f)
        g["properties"] = {**f["properties"], "couleur": hex_rgb(COULEUR_CLASSE.get(cl, NEUTRE), 150),
                           "etiquette": f"{nom_zone(z)}\n{cl or '–'} · {r.p * 100:.0f} %" if r is not None else nom_zone(z)}
        feats.append(g)
    couches = [pdk.Layer("GeoJsonLayer", {"type": "FeatureCollection", "features": feats}, filled=True, stroked=True,
                         get_fill_color="properties.couleur", get_line_color=hex_rgb(p["fond"], 255), line_width_min_pixels=2, pickable=True)]
    ct = contour_tunisie()
    if ct:
        couches.append(pdk.Layer("GeoJsonLayer", ct, filled=False, stroked=True, get_line_color=hex_rgb(p["doux"], 160), line_width_min_pixels=1))
    if points is not None and len(points):
        couches.append(pdk.Layer("ScatterplotLayer", points, get_position="[lon, lat]", get_radius=1400, radius_min_pixels=3,
                                 get_fill_color=hex_rgb(p["texte"], 230), get_line_color=hex_rgb(p["fond"], 255), stroked=True,
                                 line_width_min_pixels=1, pickable=True))
    etiquettes = [{"lon": f["properties"]["lon"], "lat": f["properties"]["lat"], "t": f["properties"]["etiquette"]} for f in feats]
    couches.append(pdk.Layer("TextLayer", etiquettes, get_position="[lon, lat]", get_text="t", get_size=13, get_color=[255, 255, 255, 255],
                             outline_width=3, outline_color=[20, 20, 20, 200], font_settings={"sdf": True}, font_weight=600,
                             character_set="auto"))
    st.pydeck_chart(pdk.Deck(layers=couches, map_style=style_carte(), tooltip={"text": "{etiquette}"},
                             initial_view_state=pdk.ViewState(latitude=36.78, longitude=9.65, zoom=zoom)), height=hauteur)
