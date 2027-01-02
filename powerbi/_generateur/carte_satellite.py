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

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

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


# Scène de la page d'accueil : les six zones tombent dans la moitié droite, le texte tient à gauche
ACCUEIL_L, ACCUEIL_H = 1280, 384                       # taille du visuel, en unités de la page Power BI
ACCUEIL_OUEST, ACCUEIL_NORD, ACCUEIL_PX_DEGRE = 6.28, 37.36, 257.0


def position_accueil(lat, lon):
    """Position (x, y) d'un point géographique dans la scène de l'accueil."""
    return ((lon - ACCUEIL_OUEST) * ACCUEIL_PX_DEGRE,
            (ACCUEIL_NORD - lat) * ACCUEIL_PX_DEGRE / math.cos(math.radians(LAT_CENTRE)))


def fabriquer_accueil():
    """Scène de l'accueil : nord de la Tunisie, assombri à gauche (texte blanc) et adouci en bas."""
    w, h = 2 * ACCUEIL_L, 2 * ACCUEIL_H
    e = ACCUEIL_OUEST + ACCUEIL_L / ACCUEIL_PX_DEGRE
    s = ACCUEIL_NORD - ACCUEIL_H / ACCUEIL_PX_DEGRE * math.cos(math.radians(LAT_CENTRE))
    url = WMS.format(o=ACCUEIL_OUEST, s=round(s, 4), e=round(e, 4), n=ACCUEIL_NORD, w=w, h=h)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "carte-fond/1.0"}), timeout=120) as r:
        img = Image.open(io.BytesIO(r.read())).convert("RGB")
    img = ImageEnhance.Brightness(ImageEnhance.Color(img).enhance(1.15)).enhance(1.12)
    voile = Image.new("L", (w, 1))
    for x in range(w):
        t = min(1.0, max(0.0, (x / w - 0.28) / 0.32))
        voile.putpixel((x, 0), int(228 - 200 * t * t * (3 - 2 * t)))      # fondu progressif
    img = Image.composite(Image.new("RGB", (w, h), (20, 24, 32)), img, voile.resize((w, h)))
    d = ImageDraw.Draw(img, "RGBA")
    credit = "Sentinel-2 cloudless, s2maps.eu, EOX IT Services GmbH (données Copernicus Sentinel modifiées, 2016 et 2017)"
    f = police(15)
    d.text((w - d.textlength(credit, font=f) - 32, h - 116), credit, font=f, fill=(255, 255, 255, 190),
           stroke_width=2, stroke_fill=(20, 20, 20, 150))
    FONDS.mkdir(exist_ok=True)
    img.save(FONDS / "carte_accueil.jpg", quality=88)
    print("accueil", img.size)


def fabriquer_icones():
    """Icônes des tuiles de l'accueil : dessin blanc au trait sur un carré arrondi de couleur."""
    n, t, b = 384, 22, (255, 255, 255, 255)
    ardoise, eau, mauve = (61, 79, 96), (59, 126, 140), (122, 106, 138)

    def ligne(d, pts, e=t):
        d.line(pts, fill=b, width=e, joint="curve")
        for x, y in (pts[0], pts[-1]):
            d.ellipse([x - e / 2, y - e / 2, x + e / 2, y + e / 2], fill=b)

    def synthese(d):        # jauge
        d.arc([84, 104, 300, 320], 180, 360, fill=b, width=t); ligne(d, [(192, 212), (244, 150)]); d.ellipse([170, 190, 214, 234], fill=b)
        ligne(d, [(96, 268), (288, 268)])

    def prevision(d):       # calendrier
        d.rounded_rectangle([88, 104, 296, 296], 26, outline=b, width=t); ligne(d, [(98, 166), (286, 166)])
        ligne(d, [(140, 78), (140, 118)]); ligne(d, [(244, 78), (244, 118)])
        for x in (142, 192, 242):
            for y in (206, 250):
                d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=b)

    def temps_reel(d):      # ondes reçues du satellite
        d.ellipse([92, 252, 132, 292], fill=b)
        for r in (80, 136, 192):
            d.arc([112 - r, 272 - r, 112 + r, 272 + r], 272, 358, fill=b, width=t)

    def simulateur(d):      # flamme
        d.polygon([(200, 66), (262, 146), (294, 214), (284, 270), (244, 308), (192, 320), (140, 308), (100, 270), (92, 214), (120, 160),
                   (146, 196), (168, 136)], fill=b)
        d.polygon([(196, 196), (232, 246), (226, 284), (192, 300), (158, 284), (154, 250)], fill=ardoise + (255,))

    def activite(d):        # barres
        for x, y in ((112, 220), (166, 160), (220, 100), (274, 190)):
            ligne(d, [(x, y), (x, 282)], 34)

    def fiabilite(d):       # bouclier coché
        ligne(d, [(192, 76), (290, 112), (284, 206), (250, 270), (192, 312), (134, 270), (100, 206), (94, 112), (192, 76)])
        ligne(d, [(146, 194), (182, 230), (242, 160)])

    def scenarios(d):       # un départ, trois issues
        for y in (110, 192, 274):
            ligne(d, [(118, 192), (190, y), (262, y)]); d.ellipse([256, y - 24, 304, y + 24], fill=b)
        d.ellipse([78, 164, 134, 220], fill=b)

    def methode(d):         # document
        d.rounded_rectangle([108, 80, 276, 304], 22, outline=b, width=t)
        for y in (140, 192, 244):
            ligne(d, [(148, y), (236, y)], 18)

    def qualite(d):         # liste vérifiée
        for y in (118, 192, 266):
            ligne(d, [(86, y), (106, y + 20), (142, y - 20)], 18); ligne(d, [(184, y), (296, y)])

    for dessin, c in ((synthese, ardoise), (prevision, ardoise), (temps_reel, ardoise), (simulateur, ardoise),
                      (activite, eau), (fiabilite, eau), (scenarios, eau), (qualite, mauve), (methode, mauve)):
        img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, n - 1, n - 1], 88, fill=c + (255,))
        dessin(d)
        img.resize((128, 128), Image.LANCZOS).save(FONDS / f"icone_{dessin.__name__}.png", optimize=True)
    print("icônes : 9")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] != ["accueil"]:                    # « accueil » : ne refaire que la page d'accueil
        for nom in FORMATS:
            fabriquer(nom)
    fabriquer_accueil()
    fabriquer_icones()
