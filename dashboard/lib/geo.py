"""Géographie du tableau de bord.

Une détection appartient à la zone dont le point d'analyse est le plus proche (routine zoneProche de Talend) :
les zones sont donc des cellules de Voronoï autour des 6 points d'analyse, découpées par le rectangle d'étude
et par la frontière du pays. C'est ce découpage exact que les cartes affichent.
"""
import json

import streamlit as st

from lib.db import requete

RECTANGLE = (8.0, 36.0, 11.0, 37.5)


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def _contour_shape():
    from shapely.geometry import shape
    df = requete("SELECT geojson FROM stg.contour_pays ORDER BY id DESC LIMIT 1")
    if df.empty:
        return None
    g = json.loads(df.iloc[0, 0])
    return shape(g["features"][0]["geometry"]).simplify(0.005, preserve_topology=True).wkt


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def contour_tunisie():
    from shapely import wkt
    from shapely.geometry import box, mapping
    w = _contour_shape()
    if not w:
        return None
    geom = wkt.loads(w).intersection(box(7.5, 35.6, 11.6, 37.6))
    return {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {}, "geometry": mapping(geom)}]}


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def zones_voronoi():
    """Cellules de Voronoï des points d'analyse, limitées au rectangle d'étude et au pays."""
    from shapely import wkt
    from shapely.geometry import MultiPoint, Point, box, mapping
    from shapely.ops import voronoi_diagram
    z = requete("SELECT zone_code, latitude_meteo::float8 AS lat, longitude_meteo::float8 AS lon FROM dwh.d_zone ORDER BY zone_code")
    rect = box(*RECTANGLE)
    pays = wkt.loads(_contour_shape()) if _contour_shape() else rect
    # correction de l'anisotropie : un degré de longitude vaut cos(lat) degré de latitude
    k = 0.80
    pts = MultiPoint([(r.lon * k, r.lat) for r in z.itertuples()])
    cells = voronoi_diagram(pts, envelope=box(7.0 * k, 35.0, 12.0 * k, 38.5))
    feats = []
    for r in z.itertuples():
        cell = next(c for c in cells.geoms if c.contains(Point(r.lon * k, r.lat)))
        from shapely.affinity import scale
        cell = scale(cell, xfact=1 / k, yfact=1, origin=(0, 0)).intersection(rect).intersection(pays)
        feats.append({"type": "Feature", "properties": {"zone": r.zone_code, "lat": r.lat, "lon": r.lon}, "geometry": mapping(cell)})
    return z, {"type": "FeatureCollection", "features": feats}


def hex_rgb(h, a=255):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [a]


# gouvernorat où se trouve le point d'analyse de chaque zone (repère de lecture, la zone réelle est la cellule de Voronoï)
NOMS_ZONES = {"N1": "Jendouba sud", "N2": "Béja", "N3": "Nabeul ouest", "N4": "Jendouba nord", "N5": "Bizerte", "N6": "Cap Bon"}


def nom_zone(code: str) -> str:
    return f"{code} · {NOMS_ZONES.get(code, code)}"
