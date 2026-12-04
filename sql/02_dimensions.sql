-- FireWatch BI - 02 : dimensions (6) du schéma en constellation
-- D_DATE, D_ZONE, D_HEURE, D_SATELLITE (détection) ; D_SCENARIO, D_MODELE (simulation). Pas de dimension source :
-- l'origine d'une ligne (archive ou temps réel) se lit dans ops.lot via lot_id.

-- ============ D_DATE : une ligne par jour, 2024-01-01 -> 2030-12-31 (2 557 lignes) ============
CREATE TABLE IF NOT EXISTS dwh.d_date (
    date_key         integer  PRIMARY KEY,           -- AAAAMMJJ
    date_jour        date     NOT NULL UNIQUE,
    annee            smallint NOT NULL,
    trimestre        smallint NOT NULL,
    mois             smallint NOT NULL,
    nom_mois         text     NOT NULL,
    jour_mois        smallint NOT NULL,
    jour_semaine_iso smallint NOT NULL,              -- 1 = lundi ... 7 = dimanche
    semaine_iso      smallint NOT NULL,
    annee_iso        smallint NOT NULL               -- année de la semaine ISO (≠ annee autour du 1er janvier)
);

INSERT INTO dwh.d_date
SELECT to_char(d,'YYYYMMDD')::int, d::date,
       extract(year FROM d)::smallint, extract(quarter FROM d)::smallint, extract(month FROM d)::smallint,
       (ARRAY['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'])[extract(month FROM d)::int],
       extract(day FROM d)::smallint, extract(isodow FROM d)::smallint,
       extract(week FROM d)::smallint, extract(isoyear FROM d)::smallint
FROM generate_series('2024-01-01'::date, '2030-12-31'::date, interval '1 day') AS g(d)
ON CONFLICT (date_key) DO NOTHING;

-- ============ D_HEURE : 24 lignes (heure UTC de l'observation) ============
CREATE TABLE IF NOT EXISTS dwh.d_heure (
    heure_key  smallint PRIMARY KEY CHECK (heure_key BETWEEN 0 AND 23),
    heure_utc  smallint NOT NULL UNIQUE,
    libelle    text     NOT NULL,                    -- « 13:00 UTC »
    tranche    text     NOT NULL                     -- Nuit / Matin / Après-midi / Soirée (heure locale, UTC+1)
);
INSERT INTO dwh.d_heure
SELECT h, h, lpad(h::text,2,'0')||':00 UTC',
       CASE WHEN ((h+1)%24) < 6 THEN 'Nuit' WHEN ((h+1)%24) < 12 THEN 'Matin'
            WHEN ((h+1)%24) < 18 THEN 'Après-midi' ELSE 'Soirée' END
FROM generate_series(0,23) AS g(h)
ON CONFLICT (heure_key) DO NOTHING;

-- ============ D_ZONE : 6 zones d'analyse du nord ============
-- ouest/sud/est/nord = emprise de la zone (zone d'attraction du point d'analyse, rognée au rectangle 8-11°E / 36-37,5°N).
-- geometrie (GeoJSON) et boundary_id sont renseignés par le job de contour (04), pas indispensables au reste.
CREATE TABLE IF NOT EXISTS dwh.d_zone (
    zone_key         smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    zone_code        text     NOT NULL UNIQUE,
    libelle          text     NOT NULL,
    pays_iso3        char(3)  NOT NULL DEFAULT 'TUN',
    ouest            numeric(6,3) NOT NULL,
    sud              numeric(6,3) NOT NULL,
    est              numeric(6,3) NOT NULL,
    nord             numeric(6,3) NOT NULL,
    latitude_meteo   numeric(7,4) NOT NULL,          -- point d'analyse envoyé à Open-Meteo
    longitude_meteo  numeric(7,4) NOT NULL,
    geometrie        text,
    boundary_id      text,
    version_grille   text     NOT NULL DEFAULT 'v1'
);
INSERT INTO dwh.d_zone (zone_code, libelle, ouest, sud, est, nord, latitude_meteo, longitude_meteo) VALUES
 ('N1','Zone N1',  8.000,36.000, 9.070,36.840, 36.55, 8.65),
 ('N2','Zone N2',  8.960,36.000,10.080,36.760, 36.45, 9.45),
 ('N3','Zone N3',  9.940,36.000,11.000,37.020, 36.60,10.50),
 ('N4','Zone N4',  8.000,36.630, 9.190,37.500, 36.85, 8.75),
 ('N5','Zone N5',  8.900,36.730,10.260,37.500, 37.05, 9.50),
 ('N6','Zone N6', 10.150,36.490,11.000,37.500, 36.85,10.75)
ON CONFLICT (zone_code) DO NOTHING;

-- Règle d'affectation (choix de conception) : une détection appartient à la zone dont le point d'analyse est le plus proche
-- (distance planaire corrigée de cos(latitude), suffisante à cette échelle).
CREATE OR REPLACE FUNCTION dwh.fn_zone_proche(p_lat double precision, p_lon double precision)
RETURNS TABLE (zone_key smallint, distance_km numeric)
LANGUAGE sql STABLE AS $$
    SELECT z.zone_key,
           round((111.32 * sqrt( power(p_lat - z.latitude_meteo::double precision, 2)
                               + power((p_lon - z.longitude_meteo::double precision) * cos(radians(p_lat)), 2)))::numeric, 2)
    FROM dwh.d_zone z
    ORDER BY power(p_lat - z.latitude_meteo::double precision, 2)
           + power((p_lon - z.longitude_meteo::double precision) * cos(radians(p_lat)), 2)
    LIMIT 1
$$;

-- ============ D_SATELLITE ============
CREATE TABLE IF NOT EXISTS dwh.d_satellite (
    satellite_key         smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    satellite_code        text NOT NULL UNIQUE,      -- code NASA : N = Suomi NPP
    nom                   text NOT NULL,
    instrument            text NOT NULL,
    resolution_nominale_m smallint NOT NULL
);
INSERT INTO dwh.d_satellite (satellite_code, nom, instrument, resolution_nominale_m) VALUES ('N','Suomi NPP','VIIRS',375)
ON CONFLICT (satellite_code) DO NOTHING;

-- ============ D_SCENARIO / D_MODELE : alimentées par le job de simulation (FireSpreadNet) ============
CREATE TABLE IF NOT EXISTS dwh.d_scenario (
    scenario_key     integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    scenario_code    text NOT NULL UNIQUE,
    libelle          text NOT NULL,
    description      text,
    rayon_initial_km numeric(6,2),
    meteo_mode       text,                           -- ex. observee, prevision, constante
    parametres_json  jsonb NOT NULL DEFAULT '{}'::jsonb,
    version_contrat  text
);
CREATE TABLE IF NOT EXISTS dwh.d_modele (
    modele_key        integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    modele_code       text NOT NULL UNIQUE,
    nom               text NOT NULL,
    mode_execution    text,
    git_commit        text,
    poids_sha256      text,
    taille_cellule_km numeric(6,3),
    seuil_surface     numeric(6,3),
    seuil_contour     numeric(6,3),
    unite_pas         text                           -- ex. heure, jour
);
