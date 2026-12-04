-- FireWatch BI - 03 : tables de faits (3) et vues de restitution (Power BI / Streamlit lisent UNIQUEMENT les vues dwh.v_*)
-- Les colonnes suivent le modèle conceptuel validé. Deux colonnes physiques s'y ajoutent dans F_DETECTION (marquées PHYSIQUE) :
-- est_dans_pays (règle R12) et type_infere (règle R9), car ce sont des résultats d'ETL à tracer.

-- ---------- fonctions utilitaires (libellés, secteur de vent) ----------
CREATE OR REPLACE FUNCTION dwh.fn_secteur_vent(deg numeric) RETURNS text
LANGUAGE sql IMMUTABLE AS $$
    SELECT (ARRAY['N','NE','E','SE','S','SO','O','NO'])[ (floor(((deg % 360) + 22.5) / 45)::int % 8) + 1 ]
$$;

CREATE OR REPLACE FUNCTION dwh.fn_confiance_niveau(c char) RETURNS text
LANGUAGE sql IMMUTABLE AS $$
    SELECT CASE c WHEN 'l' THEN 'faible' WHEN 'n' THEN 'nominale' WHEN 'h' THEN 'élevée' END
$$;

CREATE OR REPLACE FUNCTION dwh.fn_type_libelle(t smallint) RETURNS text
LANGUAGE sql IMMUTABLE AS $$
    SELECT CASE t WHEN 0 THEN 'végétation présumée' WHEN 1 THEN 'volcan actif'
                  WHEN 2 THEN 'autre source terrestre fixe' WHEN 3 THEN 'en mer ou hors terre'
                  WHEN 9 THEN 'non renseigné (temps réel)' END
$$;

-- ============ F_DETECTION : grain = une observation satellite à un instant UTC ============
CREATE TABLE IF NOT EXISTS dwh.f_detection (
    detection_key     bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    detection_nk      text     NOT NULL UNIQUE,        -- clé naturelle : satellite|AAAAMMJJTHHMM|lat|lon (rend le chargement rejouable)
    date_key          integer  NOT NULL REFERENCES dwh.d_date(date_key),
    heure_key         smallint NOT NULL REFERENCES dwh.d_heure(heure_key),
    zone_key          smallint NOT NULL REFERENCES dwh.d_zone(zone_key),
    satellite_key     smallint NOT NULL REFERENCES dwh.d_satellite(satellite_key),
    observation_utc   timestamptz NOT NULL,
    latitude          numeric(8,5) NOT NULL CHECK (latitude  BETWEEN 36.0 AND 37.5),
    longitude         numeric(8,5) NOT NULL CHECK (longitude BETWEEN 8.0  AND 11.0),
    bright_ti4_k      numeric(6,2) CHECK (bright_ti4_k > 0),
    bright_ti5_k      numeric(6,2) CHECK (bright_ti5_k > 0),
    scan_km           numeric(4,2),
    track_km          numeric(4,2),
    frp_mw            numeric(8,2) CHECK (frp_mw >= 0),
    confiance_code    char(1)  NOT NULL CHECK (confiance_code IN ('l','n','h')),
    confiance_brute   text     NOT NULL,               -- valeur telle que fournie par la NASA
    version_produit   text,                            -- ex. 2.0NRT ou 2.0
    type_point        smallint NOT NULL CHECK (type_point IN (0,1,2,3,9)),   -- 9 = non renseigné (flux temps réel)
    jour_nuit         char(1)  NOT NULL CHECK (jour_nuit IN ('D','N')),
    nombre_detection  smallint NOT NULL DEFAULT 1,     -- mesure du fait (toujours 1 au grain observation)
    collecte_utc      timestamptz NOT NULL DEFAULT now(),
    lot_id            bigint   NOT NULL REFERENCES ops.lot(lot_id),
    fichier_brut_uri  text,
    -- PHYSIQUE : résultats d'ETL (hors modèle conceptuel)
    type_infere       boolean  NOT NULL DEFAULT false, -- R9 : source fixe reconnue par sa position (type 9 -> 2)
    est_dans_pays     boolean  NOT NULL DEFAULT true   -- R12 : point dans le contour du pays
);
CREATE INDEX IF NOT EXISTS ix_f_detection_date_zone ON dwh.f_detection (date_key, zone_key);
CREATE INDEX IF NOT EXISTS ix_f_detection_obs ON dwh.f_detection (observation_utc);

-- ============ F_METEO_JOUR : grain = une zone x un jour UTC ============
CREATE TABLE IF NOT EXISTS dwh.f_meteo_jour (
    meteo_key               bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    date_key                integer  NOT NULL REFERENCES dwh.d_date(date_key),
    zone_key                smallint NOT NULL REFERENCES dwh.d_zone(zone_key),
    tmax_c                  numeric(4,1) NOT NULL CHECK (tmax_c BETWEEN -20 AND 60),
    tmin_c                  numeric(4,1) NOT NULL CHECK (tmin_c BETWEEN -20 AND 60),
    humidite_moy_pct        numeric(4,1) NOT NULL CHECK (humidite_moy_pct BETWEEN 0 AND 100),
    humidite_min_pct        numeric(4,1) NOT NULL CHECK (humidite_min_pct BETWEEN 0 AND 100),
    pluie_mm                numeric(6,1) NOT NULL CHECK (pluie_mm >= 0),
    vent_max_kmh            numeric(5,1) NOT NULL CHECK (vent_max_kmh >= 0),
    direction_dominante_deg smallint     NOT NULL CHECK (direction_dominante_deg BETWEEN 0 AND 359),  -- 360 ramené à 0 par l'ETL
    statut_meteo            text     NOT NULL CHECK (statut_meteo IN ('REANALYSE','RECENT_MODELISE','PREVISION')),
    modele_meteo            text     NOT NULL,         -- era5 (réanalyse) ou ecmwf_ifs025 (récent et prévision)
    latitude_grille         numeric(7,4),
    longitude_grille        numeric(7,4),
    elevation_m             numeric(7,1),
    nb_variables_valides    smallint NOT NULL CHECK (nb_variables_valides BETWEEN 0 AND 7),
    collecte_utc            timestamptz NOT NULL DEFAULT now(),
    lot_id                  bigint   NOT NULL REFERENCES ops.lot(lot_id),
    fichier_brut_uri        text,
    UNIQUE (zone_key, date_key)
);
CREATE INDEX IF NOT EXISTS ix_f_meteo_date ON dwh.f_meteo_jour (date_key);

-- ============ F_SIMULATION_PAS : grain = une exécution x un pas (alimentée par FireSpreadNet) ============
CREATE TABLE IF NOT EXISTS dwh.f_simulation_pas (
    simulation_pas_key       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    execution_id             bigint   NOT NULL REFERENCES ops.sim_execution(execution_id),
    indice_pas               integer  NOT NULL CHECK (indice_pas >= 0),
    date_ref_key             integer  NOT NULL REFERENCES dwh.d_date(date_key),
    zone_depart_key          smallint NOT NULL REFERENCES dwh.d_zone(zone_key),
    scenario_key             integer  NOT NULL REFERENCES dwh.d_scenario(scenario_key),
    modele_key               integer  NOT NULL REFERENCES dwh.d_modele(modele_key),
    latitude_depart          numeric(8,5) NOT NULL,
    longitude_depart         numeric(8,5) NOT NULL,
    surface_simulee_ha       numeric(12,2) CHECK (surface_simulee_ha >= 0),
    increment_ha             numeric(12,2),
    surface_depuis_depart_ha numeric(12,2) CHECK (surface_depuis_depart_ha >= 0),
    collecte_utc             timestamptz NOT NULL DEFAULT now(),
    lot_id                   bigint   NOT NULL REFERENCES ops.lot(lot_id),
    export_brut_uri          text,
    geojson_uri              text,
    UNIQUE (execution_id, indice_pas)
);

-- =====================================================================
--  VUES (couche lue par le tableau de bord ; les noms ne changent pas quand le modèle évolue)
-- =====================================================================

-- Détections retenues pour l'analyse des feux : végétation (type 0) ou non renseigné (type 9), dans le pays
CREATE OR REPLACE VIEW dwh.v_detection_retenue AS
SELECT f.detection_key, f.date_key, f.heure_key, f.zone_key, f.observation_utc, f.latitude, f.longitude,
       f.bright_ti4_k, f.frp_mw, f.confiance_code, dwh.fn_confiance_niveau(f.confiance_code) AS confiance_niveau,
       f.type_point, dwh.fn_type_libelle(f.type_point) AS type_libelle, f.jour_nuit,
       (f.bright_ti4_k >= 367) AS est_sature, l.flux AS flux_origine, f.lot_id
FROM dwh.f_detection f
JOIN ops.lot l ON l.lot_id = f.lot_id
WHERE f.type_point IN (0,9) AND f.est_dans_pays;

-- Qualité : ce qui est retenu / écarté, par type et confiance
CREATE OR REPLACE VIEW dwh.v_qualite_detection AS
SELECT dwh.fn_type_libelle(type_point) AS type_libelle, dwh.fn_confiance_niveau(confiance_code) AS confiance_niveau,
       est_dans_pays, type_infere,
       count(*) AS nb_detections,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS part_pct
FROM dwh.f_detection
GROUP BY type_point, confiance_code, est_dans_pays, type_infere;

-- Météo + vigilance explicable (4 seuils pédagogiques)
CREATE OR REPLACE VIEW dwh.v_meteo_vigilance AS
SELECT m.meteo_key, m.date_key, m.zone_key, dd.date_jour, z.zone_code, m.statut_meteo, m.modele_meteo,
       m.tmax_c, m.tmin_c, m.humidite_moy_pct, m.humidite_min_pct, m.pluie_mm, m.vent_max_kmh,
       m.direction_dominante_deg, dwh.fn_secteur_vent(m.direction_dominante_deg) AS vent_secteur,
       (m.tmax_c >= 35)           AS v_chaleur,
       (m.humidite_min_pct <= 30) AS v_air_sec,
       (m.vent_max_kmh >= 30)     AS v_vent,
       (m.pluie_mm < 1)           AS v_sans_pluie,
       ((m.tmax_c >= 35)::int + (m.humidite_min_pct <= 30)::int + (m.vent_max_kmh >= 30)::int + (m.pluie_mm < 1)::int)
                                  AS score_vigilance
FROM dwh.f_meteo_jour m
JOIN dwh.d_date dd ON dd.date_key = m.date_key
JOIN dwh.d_zone z  ON z.zone_key  = m.zone_key;

-- Croisement jour x zone : météo + détections retenues (agrégées avant jointure, sans produit cartésien)
CREATE OR REPLACE VIEW dwh.v_jour_zone AS
WITH d AS (
    SELECT date_key, zone_key, count(*) AS nb_detections, coalesce(sum(frp_mw),0) AS frp_total_mw,
           count(*) FILTER (WHERE confiance_code = 'h') AS nb_confiance_elevee
    FROM dwh.v_detection_retenue GROUP BY date_key, zone_key
)
SELECT v.date_jour, dd.annee, dd.mois, (dd.mois BETWEEN 6 AND 10) AS saison_feux,
       v.zone_code, v.statut_meteo, v.tmax_c, v.humidite_min_pct, v.pluie_mm, v.vent_max_kmh, v.vent_secteur,
       v.score_vigilance,
       coalesce(d.nb_detections,0)       AS nb_detections,
       coalesce(d.frp_total_mw,0)        AS frp_total_mw,
       coalesce(d.nb_confiance_elevee,0) AS nb_confiance_elevee
FROM dwh.v_meteo_vigilance v
JOIN dwh.d_date dd ON dd.date_key = v.date_key
LEFT JOIN d ON d.date_key = v.date_key AND d.zone_key = v.zone_key;

-- Temps réel : détections retenues des 7 derniers jours, avec leur âge en heures (page « temps réel » du tableau de bord)
CREATE OR REPLACE VIEW dwh.v_detection_temps_reel AS
SELECT r.detection_key, r.observation_utc, r.latitude, r.longitude, z.zone_code, r.frp_mw, r.confiance_niveau,
       r.type_libelle, r.jour_nuit, r.flux_origine,
       round((extract(epoch FROM (now() - r.observation_utc)) / 3600)::numeric, 1) AS age_heures
FROM dwh.v_detection_retenue r
JOIN dwh.d_zone z ON z.zone_key = r.zone_key
WHERE r.observation_utc >= now() - interval '7 days';

-- Sources fixes apprises sur l'historique : un point de type 2 signalé par la NASA, vu sur au moins 10 jours distincts.
-- Sert à reconnaître les sources fixes dans le flux temps réel, qui ne fournit pas le type (règle R9).
CREATE OR REPLACE VIEW dwh.v_source_fixe AS
SELECT avg(latitude) AS lat, avg(longitude) AS lon, count(DISTINCT date_key) AS nb_jours
FROM dwh.f_detection
WHERE type_point = 2 AND NOT type_infere
GROUP BY round(latitude, 3), round(longitude, 3)
HAVING count(DISTINCT date_key) >= 10;

-- Simulation : un pas = une ligne, avec scénario, modèle et zone de départ (page « simulation » du tableau de bord)
CREATE OR REPLACE VIEW dwh.v_simulation_pas AS
SELECT s.simulation_pas_key, e.execution_code, sc.scenario_code, sc.libelle AS scenario_libelle,
       mo.modele_code, mo.nom AS modele_nom, mo.unite_pas,
       dd.date_jour AS date_ref, z.zone_code AS zone_depart,
       s.indice_pas, s.latitude_depart, s.longitude_depart,
       s.surface_simulee_ha, s.increment_ha, s.surface_depuis_depart_ha, s.geojson_uri
FROM dwh.f_simulation_pas s
JOIN ops.sim_execution e ON e.execution_id = s.execution_id
JOIN dwh.d_scenario sc   ON sc.scenario_key = s.scenario_key
JOIN dwh.d_modele mo     ON mo.modele_key   = s.modele_key
JOIN dwh.d_date dd       ON dd.date_key     = s.date_ref_key
JOIN dwh.d_zone z        ON z.zone_key      = s.zone_depart_key;
