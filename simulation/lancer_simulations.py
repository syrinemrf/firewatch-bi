"""Exécute les scénarios FireSpreadNet (U-Net + Attention) et produit les fichiers chargés par le job Talend J5.

Sorties (dossier sortie/) :
  simulation_pas.csv         une ligne par exécution x pas de temps (-> stg.simulation_pas_brut -> dwh.f_simulation_pas)
  simulation_scenarios.csv   référentiel des scénarios (-> dwh.d_scenario)
  simulation_modeles.csv     référentiel du modèle (-> dwh.d_modele)
  simulation_shap.csv        explication SHAP par exécution et par variable (-> dwh.f_simulation_shap)
  geojson/<execution>.geojson  contours brûlés et front actif, pas par pas (carte du tableau de bord)

Variables : FIRESPREADNET_DEPOT (copie du dépôt FireSpreadNet, version 8ee1984), FIRESPREADNET_POIDS (best_model.pt du U-Net).
Reproduit à l'identique le 02/01/2027 avec les fichiers data/nord de la version d08615c (Suomi NPP seul). Avec les fichiers
actuels (trois satellites), les départs contiennent plus de détections et les surfaces initiales changent.
"""
import hashlib, json, math, os, subprocess
import numpy as np, pandas as pd, torch, shap
from scipy.ndimage import binary_dilation
from firespread_core import *

UP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
POIDS = os.environ.get('FIRESPREADNET_POIDS', 'best_model.pt')
OUT = os.path.join(os.path.dirname(__file__), 'sortie')
os.makedirs(OUT + '/geojson', exist_ok=True)
NB_PAS = 7
torch.manual_seed(0); np.random.seed(0)

M = charger_modele(POIDS)
met = pd.read_csv(f'{UP}/nord/meteo_quotidienne_nord.csv').rename(columns={
    'zone_code': 'zone', 'date_utc': 'date', 'temperature_2m_max': 'tmax', 'temperature_2m_min': 'tmin',
    'relative_humidity_2m_mean': 'hmoy', 'relative_humidity_2m_min': 'hmin', 'precipitation_sum': 'pluie',
    'wind_speed_10m_max': 'vent_kmh', 'wind_direction_10m_dominant': 'direction', 'elevation_m': 'elev'})
met['date'] = pd.to_datetime(met.date)
met = met.sort_values(['zone', 'date'])
# Indice de sécheresse (substitut du PDSI) : anomalie standardisée de la pluie cumulée sur 90 jours, bornée à [-4, 4]
met['pluie90'] = met.groupby('zone').pluie.transform(lambda s: s.rolling(90, min_periods=30).sum())
met['pdsi'] = met.groupby('zone').pluie90.transform(lambda s: ((s - s.mean()) / s.std() * 2).clip(-4, 4)).fillna(0)
nasa = pd.concat([pd.read_csv(f'{UP}/nord/nasa_nord_{y}.csv') for y in (2024, 2025)])

# Départs = vrais feux de végétation détectés par VIIRS (les plus puissants de 2024-2025 dans le nord du pays)
DEPARTS = [('2024-07-02', 36.2153, 9.9317), ('2025-07-23', 36.2056, 9.6456), ('2025-08-09', 37.0732, 9.0405),
           ('2024-08-08', 37.0271, 9.2408), ('2025-06-30', 36.8613, 10.0669)]
SCENARIOS = {
    'OBS':       ('Météo observée', "Météo réelle de l'entrepôt (Open-Meteo / ERA5) pour chaque jour simulé", 'observee', {}),
    'VENT_FORT': ('Vent fort', 'Météo observée avec un vent multiplié par 1,6', 'observee_modifiee', {'vent_x': 1.6}),
    'VENT_TRES_FORT': ('Vent très fort', 'Météo observée avec un vent multiplié par 2,2', 'observee_modifiee', {'vent_x': 2.2}),
    'CANICULE':  ('Canicule et air sec', 'Températures +5 °C, humidité -20 points', 'observee_modifiee', {'temp_plus': 5, 'hum_moins': 20}),
    'HUMIDE':    ('Après la pluie', 'Humidité +20 points, 5 mm de pluie par jour, vent x 0,7', 'observee_modifiee', {'hum_plus': 20, 'pluie': 5, 'vent_x': 0.7}),
}
PLAN = [(i, 'OBS') for i in range(len(DEPARTS))] + [(i, s) for i in (0, 1, 2) for s in ('VENT_FORT', 'VENT_TRES_FORT', 'CANICULE', 'HUMIDE')]


def appliquer(row, sc):
    p = SCENARIOS[sc][3]; r = row.copy()
    r['vent_kmh'] = r.vent_kmh * p.get('vent_x', 1)
    r['tmax'] = r.tmax + p.get('temp_plus', 0); r['tmin'] = r.tmin + p.get('temp_plus', 0) * 0.6
    r['hmoy'] = float(np.clip(r.hmoy - p.get('hum_moins', 0) + p.get('hum_plus', 0), 3, 100))
    r['hmin'] = float(np.clip(r.hmin - p.get('hum_moins', 0) + p.get('hum_plus', 0), 2, r['hmoy']))
    r['pluie'] = r.pluie + p.get('pluie', 0)
    return r


def predire(x):
    with torch.no_grad():
        return M(torch.tensor(np.asarray(x, np.float32)))[:, 0].numpy()


def perimetre_km(b):
    p = np.pad(b, 1)
    return float(sum(np.sum(p[1:-1, 1:-1] & ~np.roll(p, s, a)[1:-1, 1:-1]) for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)))) * CELL_KM


def polygones(mask, g, prob=None):
    """Fusionne les cellules en rectangles (comme l'application FireSpreadNet) -> liste de polygones GeoJSON."""
    feats, vu = [], np.zeros_like(mask, bool)
    for r in range(GRID):
        c = 0
        while c < GRID:
            if not mask[r, c] or vu[r, c]:
                c += 1; continue
            c0 = c
            while c < GRID and mask[r, c] and not vu[r, c]:
                c += 1
            r1 = r + 1
            while r1 < GRID and all(mask[r1, k] and not vu[r1, k] for k in range(c0, c)):
                r1 += 1
            vu[r:r1, c0:c] = True
            la_h = g.lat0 + (GRID / 2 - r) * g.dlat; la_b = g.lat0 + (GRID / 2 - r1) * g.dlat
            lo_g = g.lon0 + (c0 - GRID / 2) * g.dlon; lo_d = g.lon0 + (c - GRID / 2) * g.dlon
            pr = round(float(prob[r:r1, c0:c].mean()), 3) if prob is not None else None
            feats.append(([[[round(lo_g, 5), round(la_h, 5)], [round(lo_d, 5), round(la_h, 5)], [round(lo_d, 5), round(la_b, 5)],
                            [round(lo_g, 5), round(la_b, 5)], [round(lo_g, 5), round(la_h, 5)]]], pr))
    return feats


VARS = [('vent_kmh', 'Vent max (km/h)'), ('direction', 'Direction du vent (°)'), ('tmax', 'Température max (°C)'),
        ('tmin', 'Température min (°C)'), ('hmoy', 'Humidité moyenne (%)'), ('pluie', 'Pluie (mm)'),
        ('pdsi', 'Indice de sécheresse')]


def vers_modele(vec, zone, masque):
    d = dict(zip([v for v, _ in VARS], vec))
    row = pd.Series({'tmax': d['tmax'], 'tmin': d['tmin'], 'hmoy': d['hmoy'], 'hmin': max(2, d['hmoy'] - 25), 'pluie': max(0, d['pluie']),
                     'vent_kmh': max(0, d['vent_kmh']), 'direction': d['direction'], 'elev': ELEV[zone], 'zone': zone})
    v = entrees_meteo(row, d['pdsi'])
    return tenseur(v, masque)


pas_rows, shap_rows, ELEV = [], [], {}
sha = hashlib.sha256(open(POIDS, 'rb').read()).hexdigest()
commit = subprocess.run(['git', '-C', REPO, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()

for num, (idep, sc) in enumerate(PLAN, 1):
    date0, lat0, lon0 = DEPARTS[idep]
    g = Grille(lat0, lon0); zone = zone_proche(lat0, lon0)
    code = f"SIM-{date0.replace('-', '')}-{zone}-{sc}"
    feu = np.zeros((GRID, GRID), bool); nb_det = 0
    for _, r in nasa[(nasa.acq_date == date0) & (nasa.type == 0)].iterrows():
        c = g.cellule(r.latitude, r.longitude)
        if c: feu[c] = True; nb_det += 1
    feu &= g.terre.astype(bool)
    jours = met[(met.zone == zone) & (met.date >= date0)].head(NB_PAS)
    actif, brule = feu.copy(), feu.copy()
    feats = [{'type': 'Feature', 'properties': {'pas': 0, 'couche': 'brule'}, 'geometry': {'type': 'MultiPolygon', 'coordinates': [p for p, _ in polygones(brule, g)]}}]
    pas_rows.append(dict(execution_code=code, indice_pas=0, date_ref=date0, date_pas=date0, zone_depart_code=zone, scenario_code=sc,
                         modele_code='UNET_ATT', latitude_depart=lat0, longitude_depart=lon0, nb_detections_depart=nb_det,
                         nb_cellules_actives=int(actif.sum()), surface_simulee_ha=actif.sum() * 100.0, increment_ha=0.0,
                         surface_depuis_depart_ha=brule.sum() * 100.0, probabilite_moyenne_front=1.0, probabilite_max=1.0,
                         perimetre_km=perimetre_km(brule), distance_max_km=0.0, vent_kmh=None, tmax_c=None, humidite_moy_pct=None,
                         est_eteint=0, geojson_uri=f'simulation/geojson/{code}.geojson'))
    rr0, cc0 = np.argwhere(feu).mean(0) if feu.any() else (GRID / 2, GRID / 2)
    for k, (_, jour) in enumerate(jours.iterrows(), 1):
        j = appliquer(jour, sc)
        x = tenseur(entrees_meteo(j, float(jour.pdsi)), actif.astype(np.float32))
        # Contrainte physique : le feu ne naît qu'à moins de 3 km du front actif ; un feu éteint ne repart pas
        voisinage = binary_dilation(actif, iterations=3) if actif.any() else np.zeros_like(actif)
        p = predire(x[None])[0] * g.terre * voisinage
        nouveau = (p > SEUIL) & ~brule
        actif = p > SEUIL
        brule |= actif
        rr, cc = np.nonzero(brule)
        pas_rows.append(dict(execution_code=code, indice_pas=k, date_ref=date0, date_pas=(pd.Timestamp(date0) + pd.Timedelta(days=k)).date().isoformat(),
                             zone_depart_code=zone, scenario_code=sc, modele_code='UNET_ATT', latitude_depart=lat0, longitude_depart=lon0,
                             nb_detections_depart=nb_det, nb_cellules_actives=int(actif.sum()), surface_simulee_ha=actif.sum() * 100.0,
                             increment_ha=nouveau.sum() * 100.0, surface_depuis_depart_ha=brule.sum() * 100.0,
                             probabilite_moyenne_front=round(float(p[actif].mean()), 4) if actif.any() else 0.0,
                             probabilite_max=round(float(p.max()), 4), perimetre_km=perimetre_km(brule),
                             distance_max_km=round(float(np.sqrt((rr - rr0) ** 2 + (cc - cc0) ** 2).max()) * CELL_KM, 2),
                             vent_kmh=round(float(j.vent_kmh), 1), tmax_c=round(float(j.tmax), 1), humidite_moy_pct=round(float(j.hmoy), 1),
                             est_eteint=int(not actif.any()), geojson_uri=f'simulation/geojson/{code}.geojson'))
        feats.append({'type': 'Feature', 'properties': {'pas': k, 'couche': 'brule'}, 'geometry': {'type': 'MultiPolygon', 'coordinates': [q for q, _ in polygones(brule, g)]}})
        if actif.any():
            feats.append({'type': 'Feature', 'properties': {'pas': k, 'couche': 'front', 'probabilite': round(float(p[actif].mean()), 3)},
                          'geometry': {'type': 'MultiPolygon', 'coordinates': [q for q, _ in polygones(actif, g, p)]}})
    json.dump({'type': 'FeatureCollection', 'properties': {'execution_code': code, 'centre': [lon0, lat0]}, 'features': feats},
              open(f'{OUT}/geojson/{code}.geojson', 'w'))

    # SHAP : qu'est-ce qui pilote la surface prédite au jour 1 ? (fond = jours d'été réels de la zone)
    j1 = appliquer(jours.iloc[0], sc)
    ELEV[zone] = float(j1.elev)
    x0 = np.array([j1.vent_kmh, j1.direction, j1.tmax, j1.tmin, j1.hmoy, j1.pluie, jours.iloc[0].pdsi], float)
    ete = met[(met.zone == zone) & met.date.dt.month.isin([6, 7, 8, 9])]
    fond = np.column_stack([ete.vent_kmh, ete.direction, ete.tmax, ete.tmin, ete.hmoy, ete.pluie, ete.pdsi])
    fond = shap.kmeans(fond, 8)
    m0 = feu.astype(np.float32)
    def f(X):
        X = np.atleast_2d(X)
        return np.concatenate([predire(np.stack([vers_modele(v, zone, m0) for v in X[i:i + 32]])).reshape(len(X[i:i + 32]), -1).sum(1)
                               for i in range(0, len(X), 32)]).astype(float)
    sv = shap.KernelExplainer(f, fond).shap_values(x0[None], nsamples=300, silent=True)[0]
    base = float(f(fond.data).mean())
    for (var, lib), val, s in zip(VARS, x0, sv):
        shap_rows.append(dict(execution_code=code, variable=var, libelle=lib, valeur_entree=round(float(val), 3),
                              shap_ha=round(float(s) * 100, 2), valeur_base_ha=round(base * 100, 2)))
    print(num, code, 'cumul', brule.sum() * 100, 'ha ; SHAP max', VARS[int(np.argmax(np.abs(sv)))][0], flush=True)

pd.DataFrame(pas_rows).to_csv(f'{OUT}/simulation_pas.csv', index=False)
pd.DataFrame(shap_rows).to_csv(f'{OUT}/simulation_shap.csv', index=False)
pd.DataFrame([dict(scenario_code=k, libelle=v[0], description=v[1], rayon_initial_km=None, meteo_mode=v[2],
                   parametres_json=json.dumps(v[3]), version_contrat='1.0') for k, v in SCENARIOS.items()]).to_csv(f'{OUT}/simulation_scenarios.csv', index=False)
pd.DataFrame([dict(modele_code='UNET_ATT', nom='U-Net + Attention (FireSpreadNet)', mode_execution='inference CPU hors ligne',
                   git_commit=commit, poids_sha256=sha, taille_cellule_km=CELL_KM, seuil_surface=SEUIL, seuil_contour=SEUIL,
                   unite_pas='jour')]).to_csv(f'{OUT}/simulation_modeles.csv', index=False)
print('OK', len(pas_rows), 'pas', len(shap_rows), 'lignes SHAP')
