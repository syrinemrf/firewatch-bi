"""Noyau de simulation FireWatch BI : U-Net + Attention (FireSpreadNet) appliqué au nord de la Tunisie.

Calcul hors ligne. Entrées : météo réelle de l'entrepôt (fichier Open-Meteo) et
détections VIIRS réelles du jour de départ. Grille 64 x 64 cellules de 1 km, pas de temps = 1 jour
(le modèle a été entraîné sur le jeu « Next Day Wildfire Spread », Huot et al., 2022).
"""
import math, os, sys
import numpy as np, pandas as pd, torch
from global_land_mask import globe

REPO = os.environ.get('FIRESPREADNET_DEPOT', 'FireSpreadNet')  # copie du dépôt syrinemrf/FireSpreadNet, version 8ee1984
sys.path.insert(0, REPO)
from src.models.unet import UNetFire  # noqa: E402

GRID, CELL_KM = 64, 1.0
# Statistiques de normalisation du jeu d'entraînement (setup_config.json du dépôt FireSpreadNet)
NS = {'elevation': (896.5713, 842.6104), 'th': (146.6465, 3435.0839), 'vs': (3.6278, 1.3092),
      'tmmn': (281.8521, 18.4972), 'tmmx': (297.7166, 19.4581), 'sph': (0.0065263, 0.0037355),
      'pr': (0.32343, 1.53366), 'pdsi': (-0.77287, 2.44072), 'ndvi': (5350.681, 2185.219),
      'erc': (53.4691, 25.0980), 'pop': (0.96570, 1.48298)}
# Ordre des canaux du modèle (clés TFRecord du jeu Huot) : le canal 1 contient la DIRECTION (th),
# le canal 2 la VITESSE (vs), contrairement aux noms du fichier de configuration.
ORDER = ['elevation', 'th', 'vs', 'tmmn', 'tmmx', 'sph', 'pr', 'pdsi', 'ndvi', 'erc', 'pop']
SEUIL = 0.85  # seuil optimal du modèle sur la validation (eval_results.json)

ZONES = {'N1': (36.55, 8.65), 'N2': (36.45, 9.45), 'N3': (36.60, 10.50),
         'N4': (36.85, 8.75), 'N5': (37.05, 9.50), 'N6': (36.85, 10.75)}
NDVI_ZONE = {'N1': 5000, 'N2': 4000, 'N3': 3800, 'N4': 6200, 'N5': 6000, 'N6': 3800}  # hypothèse (x10 000)
POP_DENSITE = 60.0
ERC_CONSTANT = 53.47  # ERC (NFDRS) indisponible en Tunisie : valeur moyenne du jeu d'entraînement  # hab/km², hypothèse rurale


def zone_proche(lat, lon):
    return min(ZONES, key=lambda z: (lat - ZONES[z][0]) ** 2 + ((lon - ZONES[z][1]) * math.cos(math.radians(lat))) ** 2)


def charger_modele(chemin):
    m = UNetFire({'dropout': 0.2, 'base_filters': 16, 'depth': 4, 'use_attention': True})
    m.load_state_dict(torch.load(chemin, map_location='cpu', weights_only=True))
    return m.eval()


def humidite_specifique(t_c, rh, z_m):
    es = 6.112 * math.exp(17.67 * t_c / (t_c + 243.5))
    e = rh / 100.0 * es
    p = 1013.25 * math.exp(-z_m / 8434.0)
    return 0.622 * e / (p - 0.378 * e)


def entrees_meteo(row, pdsi):
    """Ligne météo de l'entrepôt -> valeurs physiques dans les unités du jeu d'entraînement."""
    tmoy = (row.tmax + row.tmin) / 2
    return {'th': float(row.direction), 'vs': float(row.vent_kmh) / 3.6 * 0.65,  # vent moyen ~ 0,65 x vent max
            'tmmn': row.tmin + 273.15, 'tmmx': row.tmax + 273.15,
            'sph': humidite_specifique(tmoy, row.hmoy, row.elev), 'pr': float(row.pluie), 'pdsi': pdsi,
            'erc': ERC_CONSTANT,
            'elevation': float(row.elev), 'ndvi': float(NDVI_ZONE[row.zone]), 'pop': math.log1p(POP_DENSITE)}


def tenseur(valeurs, masque_feu):
    x = np.zeros((12, GRID, GRID), np.float32)
    for i, k in enumerate(ORDER):
        mu, sd = NS[k]
        x[i] = np.clip((valeurs[k] - mu) / sd, -5, 5)
    x[11] = np.clip(masque_feu, 0, 1)
    return x


class Grille:
    def __init__(self, lat0, lon0):
        self.lat0, self.lon0 = lat0, lon0
        self.dlat = CELL_KM / 111.32
        self.dlon = CELL_KM / (111.32 * math.cos(math.radians(lat0)))
        r = np.arange(GRID)
        self.lats = lat0 + (GRID / 2 - r - 0.5) * self.dlat
        self.lons = lon0 + (r - GRID / 2 + 0.5) * self.dlon
        LA, LO = np.meshgrid(self.lats, self.lons, indexing='ij')
        self.terre = globe.is_land(LA, LO).astype(np.float32)

    def cellule(self, lat, lon):
        r = int((self.lat0 - lat) / self.dlat + GRID / 2)
        c = int((lon - self.lon0) / self.dlon + GRID / 2)
        return (r, c) if 0 <= r < GRID and 0 <= c < GRID else None
