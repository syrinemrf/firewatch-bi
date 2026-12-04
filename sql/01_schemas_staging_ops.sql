-- FireWatch BI - 01 : schémas, zone de transit (stg) et tables techniques (ops)
-- Base : firewatch_bi (UTF8). À exécuter dans l'ordre 01 -> 02 -> 03 -> 04 (PostGIS) -> 05 ; 99 = test de fumée.
-- Compatible PostgreSQL 14+ ; PostGIS requis seulement pour 04.
-- Principe : stg reçoit les données BRUTES (tout en texte, rien ne peut être rejeté à l'entrée),
--            dwh contient le modèle en constellation (3 faits, 6 dimensions),
--            ops trace les chargements (lots), les rejets et les exécutions de simulation.
-- Un « lot » = un fichier ou un micro-lot Kafka chargé. L'origine d'une ligne (archive ou temps réel) se retrouve via lot_id.

CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS dwh;
CREATE SCHEMA IF NOT EXISTS ops;

COMMENT ON SCHEMA stg IS 'Zone de transit : copie fidèle des fichiers sources (colonnes texte)';
COMMENT ON SCHEMA dwh IS 'Entrepôt : dimensions et faits (schéma en constellation)';
COMMENT ON SCHEMA ops IS 'Technique : lots de chargement, rejets, exécutions de simulation';

-- ============ ops : tables techniques (FK* du modèle) ============
CREATE TABLE IF NOT EXISTS ops.lot (
    lot_id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    job              text        NOT NULL,                  -- J1, J3, J7, J5...
    flux             text        NOT NULL CHECK (flux IN ('ARCHIVE_SP','NRT','METEO_ARCHIVE','METEO_RECENT','SIMULATION')),
    fichier_source   text        NOT NULL,                  -- nom ou chemin du fichier, ou 'kafka:<topic>:<offsets>'
    debut            timestamptz NOT NULL DEFAULT now(),
    fin              timestamptz,
    lignes_lues      integer,
    lignes_chargees  integer,
    lignes_rejetees  integer,
    statut           text        NOT NULL DEFAULT 'EN_COURS' CHECK (statut IN ('EN_COURS','SUCCES','ECHEC')),
    message          text
);
CREATE INDEX IF NOT EXISTS ix_lot_fichier ON ops.lot (flux, fichier_source);

CREATE TABLE IF NOT EXISTS ops.rejet (
    rejet_id     bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    lot_id       bigint      REFERENCES ops.lot(lot_id),
    job          text        NOT NULL,
    cible        text        NOT NULL,                      -- f_detection, f_meteo_jour, f_simulation_pas
    cause        text        NOT NULL,
    ligne_brute  text,
    rejete_le    timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_rejet_cause ON ops.rejet (cause);

CREATE TABLE IF NOT EXISTS ops.sim_execution (
    execution_id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    execution_code  text        NOT NULL UNIQUE,            -- identifiant donné par FireSpreadNet à l'exécution
    lot_id          bigint      REFERENCES ops.lot(lot_id),
    lance_le        timestamptz NOT NULL DEFAULT now(),
    nb_pas          integer,
    statut          text        NOT NULL DEFAULT 'CHARGEE' CHECK (statut IN ('CHARGEE','ECHEC')),
    remarque        text
);

-- Ouverture et fermeture d'un lot : appelées par les jobs Talend (tDBInput / tDBRow), une fois par fichier.
CREATE OR REPLACE FUNCTION ops.fn_ouvrir_lot(p_job text, p_flux text, p_fichier text) RETURNS bigint
LANGUAGE sql AS $$
    INSERT INTO ops.lot (job, flux, fichier_source) VALUES (p_job, p_flux, p_fichier) RETURNING lot_id
$$;

CREATE OR REPLACE FUNCTION ops.fn_fermer_lot(p_lot bigint, p_lues integer, p_chargees integer, p_rejetees integer,
                                             p_statut text, p_message text DEFAULT NULL) RETURNS void
LANGUAGE sql AS $$
    UPDATE ops.lot SET fin = now(), lignes_lues = p_lues, lignes_chargees = p_chargees,
                       lignes_rejetees = p_rejetees, statut = p_statut, message = p_message
    WHERE lot_id = p_lot
$$;

-- ============ stg : détections NASA FIRMS (archive annuelle ET API Area : colonnes absentes = NULL) ============
CREATE TABLE IF NOT EXISTS stg.nasa_detection_brut (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    lot_id          bigint      REFERENCES ops.lot(lot_id),
    flux            text        NOT NULL CHECK (flux IN ('ARCHIVE_SP','NRT')),
    fichier_source  text        NOT NULL,
    charge_le       timestamptz NOT NULL DEFAULT now(),
    latitude        text, longitude   text, bright_ti4 text, scan  text, track text,
    acq_date        text, acq_time    text, satellite  text, instrument text,
    confidence      text, version     text, bright_ti5 text, frp   text,
    daynight        text, type        text
);
CREATE INDEX IF NOT EXISTS ix_stg_nasa_fichier ON stg.nasa_detection_brut (fichier_source);
COMMENT ON TABLE stg.nasa_detection_brut IS 'Une ligne = une ligne du CSV NASA, sans transformation. acq_time reste du texte.';

-- ============ stg : météo quotidienne Open-Meteo (une ligne par zone et par jour) ============
CREATE TABLE IF NOT EXISTS stg.meteo_jour_brut (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    lot_id          bigint      REFERENCES ops.lot(lot_id),
    fichier_source  text        NOT NULL,
    charge_le       timestamptz NOT NULL DEFAULT now(),
    zone_code text, date_utc text,
    temperature_2m_max text, temperature_2m_min text,
    relative_humidity_2m_mean text, relative_humidity_2m_min text,
    precipitation_sum text, wind_speed_10m_max text, wind_direction_10m_dominant text,
    statut_meteo text,
    latitude_demandee text, longitude_demandee text,
    latitude_grille text, longitude_grille text, elevation_m text
);
CREATE INDEX IF NOT EXISTS ix_stg_meteo_fichier ON stg.meteo_jour_brut (fichier_source);

-- ============ stg : export de simulation FireSpreadNet (provisoire : à ajuster sur un vrai fichier de sortie) ============
CREATE TABLE IF NOT EXISTS stg.simulation_pas_brut (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    lot_id          bigint      REFERENCES ops.lot(lot_id),
    fichier_source  text        NOT NULL,
    charge_le       timestamptz NOT NULL DEFAULT now(),
    execution_code text, indice_pas text, date_ref text, zone_depart_code text,
    scenario_code text, modele_code text,
    latitude_depart text, longitude_depart text,
    surface_simulee_ha text, increment_ha text, surface_depuis_depart_ha text,
    geojson_uri text
);

-- ============ stg : contour du pays (voir 04) ============
-- créé dans 04_contour_postgis.sql
