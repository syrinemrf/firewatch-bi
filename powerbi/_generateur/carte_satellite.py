# -*- coding: utf-8 -*-
"""Fabrique les fonds de carte satellite utilisés par les nuages de points du rapport Power BI.

Usage : python carte_satellite.py          (écrit fonds/carte_<nom>.jpg, à lancer une seule fois)

Source de l'image : mosaïque Sentinel-2 cloudless (https://s2maps.eu) d'EOX IT Services GmbH, licence CC BY 4.0,
données Copernicus Sentinel modifiées 2016 et 2017, servie en WMS dans la projection EPSG:4326.
Chaque fond couvre les mêmes longitudes ; l'étendue en latitude est calculée pour que l'échelle
soit la même dans les deux directions une fois l'image posée dans la zone de tracé du visuel.
Les bornes géographiques de chaque fond sont lues par generer_pbip.py (fonction emprise).
"""
import io
import math
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
FONDS = ICI / "fonds"
WMS = ("https://tiles.maps.eox.at/wms?service=WMS&version=1.1.1&request=GetMap&layers=s2cloudless&styles="
       "&srs=EPSG:4326&format=image/jpeg&bbox={o},{s},{e},{n}&width={w}&height={h}")

LON_OUEST, LON_EST, LAT_CENTRE = 7.85, 11.25, 36.72
KM_PAR_DEGRE = 111.32

# nom du fond -> rapport largeur / hauteur de la zone de tracé du visuel qui l'utilise
FORMATS = {"large": 1.62, "haut": 1.30}

# Localités écrites sur la carte (coordonnées GeoNames, CC BY 4.0)
ETIQUETTES = [
    ("Tunis", 36.819, 10.166), ("Bizerte", 37.274, 9.874), ("Béja", 36.726, 9.182), ("Jendouba", 36.501, 8.780),
    ("Le Kef", 36.174, 8.705), ("Tabarka", 36.954, 8.758), ("Aïn Draham", 36.779, 8.687), ("Mateur", 37.040, 9.666),
    ("Nabeul", 36.456, 10.738), ("Kélibia", 36.848, 11.094), ("Zaghouan", 36.403, 10.143), ("Siliana", 36.085, 9.371),
    ("Medjez el-Bab", 36.650, 9.612), ("Ghardimaou", 36.448, 8.441),
]


def emprise(nom):
    """Bornes (ouest, sud, est, nord) du fond, à échelle égale en longitude et en latitude."""
    largeur_km = (LON_EST - LON_OUEST) * KM_PAR_DEGRE * math.cos(math.radians(LAT_CENTRE))
    demi = largeur_km / FORMATS[nom] / KM_PAR_DEGRE / 2
    return LON_OUEST, round(LAT_CENTRE - demi, 4), LON_EST, round(LAT_CENTRE + demi, 4)


def police(taille, gras=False):
    for nom in (("segoeuib.ttf", "arialbd.ttf") if gras else ("segoeui.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            continue
    return ImageFont.load_default()


def fabriquer(nom):
    o, s, e, n = emprise(nom)
    w = 1800
    h = round(w / FORMATS[nom])
    with urllib.request.urlopen(urllib.request.Request(WMS.format(o=o, s=s, e=e, n=n, w=w, h=h),
                                                       headers={"User-Agent": "carte-fond/1.0"}), timeout=120) as r:
        img = Image.open(io.BytesIO(r.read())).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    f, petit = police(30, True), police(20)
    for lib, lat, lon in ETIQUETTES:
        x, y = (lon - o) / (e - o) * w, (n - lat) / (n - s) * h
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255, 235), outline=(30, 30, 30, 255), width=2)
        tx = x + 12 if x < 0.9 * w else x - 12 - d.textlength(lib, font=f)   # étiquette à gauche près du bord est
        d.text((tx, y - 20), lib, font=f, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(20, 20, 20, 230))
    # Échelle de 50 km en bas à gauche
    px_km = w / ((e - o) * KM_PAR_DEGRE * math.cos(math.radians(LAT_CENTRE)))
    x0, y0 = 40, h - 46
    d.rectangle([x0, y0, x0 + 50 * px_km, y0 + 8], fill=(255, 255, 255, 240), outline=(20, 20, 20, 255))
    d.text((x0, y0 - 30), "50 km", font=petit, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(20, 20, 20, 230))
    credit = "Sentinel-2 cloudless, s2maps.eu, EOX IT Services GmbH (données Copernicus Sentinel modifiées, 2016 et 2017)"
    tw = d.textlength(credit, font=petit)
    d.text((w - tw - 20, h - 36), credit, font=petit, fill=(255, 255, 255, 235), stroke_width=2, stroke_fill=(20, 20, 20, 230))
    FONDS.mkdir(exist_ok=True)
    img.save(FONDS / f"carte_{nom}.jpg", quality=88)
    print(nom, (o, s, e, n), img.size)


def fabriquer_accueil():
    """Bandeau de la page d'accueil : littoral nord, assombri à gauche pour porter un texte blanc."""
    w, h = 2560, 300
    largeur_km = (LON_EST - LON_OUEST) * KM_PAR_DEGRE * math.cos(math.radians(LAT_CENTRE))
    demi = largeur_km * h / w / KM_PAR_DEGRE / 2
    centre = 37.02
    url = WMS.format(o=LON_OUEST, s=round(centre - demi, 4), e=LON_EST, n=round(centre + demi, 4), w=w, h=h)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "carte-fond/1.0"}), timeout=120) as r:
        img = Image.open(io.BytesIO(r.read())).convert("RGB")
    voile = Image.new("L", (w, h))
    dv = ImageDraw.Draw(voile)
    for x in range(w):
        dv.line([(x, 0), (x, h)], fill=int(215 - 150 * min(1.0, x / (0.75 * w))))
    img = Image.composite(Image.new("RGB", (w, h), (24, 18, 14)), img, voile)
    d = ImageDraw.Draw(img, "RGBA")
    credit = "Sentinel-2 cloudless, s2maps.eu, EOX IT Services GmbH (données Copernicus Sentinel modifiées, 2016 et 2017)"
    f = police(17)
    d.text((w - d.textlength(credit, font=f) - 16, h - 28), credit, font=f, fill=(255, 255, 255, 220),
           stroke_width=2, stroke_fill=(20, 20, 20, 220))
    FONDS.mkdir(exist_ok=True)
    img.save(FONDS / "carte_accueil.jpg", quality=88)
    print("accueil", img.size)


if __name__ == "__main__":
    for nom in FORMATS:
        fabriquer(nom)
    fabriquer_accueil()
