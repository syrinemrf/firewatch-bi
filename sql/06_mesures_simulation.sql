-- FireWatch BI - 06 : mesures (KPI) visibles dans les 3 tables de faits, simulation (J5) et vues du tableau de bord
-- À exécuter une fois dans pgAdmin sur firewatch_bi, après 01 à 05. Rejouable (IF NOT EXISTS / CREATE OR REPLACE).
--
-- Principe : chaque KPI du tableau de bord correspond à une MESURE stockée dans une table de faits.
--   * mesures dérivées d'une seule ligne -> colonnes calculées (GENERATED ALWAYS ... STORED) :
--     calculées par PostgreSQL à chaque insertion ou mise à jour par Talend (J2, J3, J4), jamais incohérentes ;
--   * mesures qui demandent plusieurs lignes (taux de croissance, rang SHAP) -> calculées par le job Talend J5.
-- Les vues ne font plus que des jointures et des agrégations de ces mesures.

-- =====================================================================
-- 1. F_DETECTION : mesures additives (0/1 que l'on somme) et intensité
-- =====================================================================
DROP VIEW IF EXISTS dwh.v_detection_temps_reel, dwh.v_jour_zone, dwh.v_detection_retenue, dwh.v_qualite_detection,
                    dwh.v_meteo_vigilance, dwh.v_simulation_pas, dwh.v_simulation_shap, dwh.v_simulation_resume,
                    dwh.v_kpi_technique, dwh.v_fraicheur CASCADE;

ALTER TABLE dwh.f_detection
  ADD COLUMN IF NOT EXISTS est_retenue          smallint GENERATED ALWAYS AS ((type_point IN (0,9) AND est_dans_pays)::int) STORED,
  ADD COLUMN IF NOT EXISTS frp_retenue_mw       numeric(8,2) GENERATED ALWAYS AS (CASE WHEN type_point IN (0,9) AND est_dans_pays THEN frp_mw ELSE 0 END) STORED,
  ADD COLUMN IF NOT EXISTS est_confiance_elevee smallint GENERATED ALWAYS AS ((confiance_code = 'h')::int) STORED,
  ADD COLUMN IF NOT EXISTS est_saturee          smallint GENERATED ALWAYS AS ((coalesce(bright_ti4_k, 0) >= 367)::int) STORED,
  ADD COLUMN IF NOT EXISTS est_nuit             smallint GENERATED ALWAYS AS ((jour_nuit = 'N')::int) STORED,
  ADD COLUMN IF NOT EXISTS surface_pixel_km2    numeric(6,3) GENERATED ALWAYS AS (scan_km * track_km) STORED,
  ADD COLUMN IF NOT EXISTS densite_frp_mw_km2   numeric(10,2) GENERATED ALWAYS AS (frp_mw / NULLIF(scan_km * track_km, 0)) STORED,
  ADD COLUMN IF NOT EXISTS ecart_ti4_ti5_k      numeric(6,2) GENERATED ALWAYS AS (bright_ti4_k - bright_ti5_k) STORED;

COMMENT ON COLUMN dwh.f_detection.nombre_detection     IS 'Mesure : 1 par détection (somme = nombre de détections)';
COMMENT ON COLUMN dwh.f_detection.frp_mw               IS 'Mesure : puissance radiative du feu (MW)';
COMMENT ON COLUMN dwh.f_detection.est_retenue          IS 'Mesure : 1 si feu de végétation ou non renseigné, dans le pays (somme = détections retenues)';
COMMENT ON COLUMN dwh.f_detection.frp_retenue_mw       IS 'Mesure : puissance des seules détections retenues (MW)';
COMMENT ON COLUMN dwh.f_detection.est_confiance_elevee IS 'Mesure : 1 si confiance NASA élevée';
COMMENT ON COLUMN dwh.f_detection.est_saturee          IS 'Mesure : 1 si le canal I4 est saturé (>= 367 K)';
COMMENT ON COLUMN dwh.f_detection.est_nuit             IS 'Mesure : 1 si détection de nuit';
COMMENT ON COLUMN dwh.f_detection.surface_pixel_km2    IS 'Mesure : surface du pixel observé (scan x track, km²)';
COMMENT ON COLUMN dwh.f_detection.densite_frp_mw_km2   IS 'Mesure : intensité surfacique du feu (MW par km² de pixel)';
COMMENT ON COLUMN dwh.f_detection.ecart_ti4_ti5_k      IS 'Mesure : écart entre les deux canaux infrarouges (K), signature d''un point chaud';

-- =====================================================================
-- 2. F_METEO_JOUR : indicateurs de vigilance, score, déficit de vapeur, indice chaud-sec-venteux
-- =====================================================================
ALTER TABLE dwh.f_meteo_jour
  ADD COLUMN IF NOT EXISTS amplitude_thermique_c numeric(4,1) GENERATED ALWAYS AS (tmax_c - tmin_c) STORED,
  ADD COLUMN IF NOT EXISTS ind_chaleur           smallint GENERATED ALWAYS AS ((tmax_c >= 35)::int) STORED,
  ADD COLUMN IF NOT EXISTS ind_air_sec           smallint GENERATED ALWAYS AS ((humidite_min_pct <= 30)::int) STORED,
  ADD COLUMN IF NOT EXISTS ind_vent_fort         smallint GENERATED ALWAYS AS ((vent_max_kmh >= 30)::int) STORED,
  ADD COLUMN IF NOT EXISTS ind_sans_pluie        smallint GENERATED ALWAYS AS ((pluie_mm < 1)::int) STORED,
  ADD COLUMN IF NOT EXISTS score_vigilance       smallint GENERATED ALWAYS AS
        ((tmax_c >= 35)::int + (humidite_min_pct <= 30)::int + (vent_max_kmh >= 30)::int + (pluie_mm < 1)::int) STORED,
  ADD COLUMN IF NOT EXISTS est_risque_eleve      smallint GENERATED ALWAYS AS
        (((tmax_c >= 35)::int + (humidite_min_pct <= 30)::int + (vent_max_kmh >= 30)::int + (pluie_mm < 1)::int >= 3)::int) STORED,
  -- Déficit de pression de vapeur à Tmax (hPa) : formule de Magnus ; plus il est haut, plus l'air assèche la végétation
  ADD COLUMN IF NOT EXISTS vpd_hpa               numeric(6,2) GENERATED ALWAYS AS
        (round((6.112 * exp(17.67 * tmax_c / (tmax_c + 243.5)) * (1 - humidite_min_pct / 100.0))::numeric, 2)) STORED,
  -- Indice chaud-sec-venteux (Hot-Dry-Windy, Srock et al. 2018), approché en surface : vent (m/s) x déficit de vapeur (hPa)
  ADD COLUMN IF NOT EXISTS indice_hdw            numeric(7,1) GENERATED ALWAYS AS
        (round(((vent_max_kmh / 3.6) * 6.112 * exp(17.67 * tmax_c / (tmax_c + 243.5)) * (1 - humidite_min_pct / 100.0))::numeric, 1)) STORED;

COMMENT ON COLUMN dwh.f_meteo_jour.score_vigilance  IS 'Mesure : nombre de conditions favorables au feu (0 à 4)';
COMMENT ON COLUMN dwh.f_meteo_jour.est_risque_eleve IS 'Mesure : 1 si score >= 3 (somme = jours à risque élevé)';
COMMENT ON COLUMN dwh.f_meteo_jour.vpd_hpa          IS 'Mesure : déficit de pression de vapeur à Tmax (hPa)';
COMMENT ON COLUMN dwh.f_meteo_jour.indice_hdw       IS 'Mesure : indice chaud-sec-venteux approché (m/s x hPa)';

-- =====================================================================
-- 3. F_SIMULATION_PAS et ses dimensions (alimentées par le job Talend J5)
-- =====================================================================
ALTER TABLE stg.simulation_pas_brut
  ADD COLUMN IF NOT EXISTS date_pas text, ADD COLUMN IF NOT EXISTS nb_detections_depart text,
  ADD COLUMN IF NOT EXISTS nb_cellules_actives text, ADD COLUMN IF NOT EXISTS probabilite_moyenne_front text,
  ADD COLUMN IF NOT EXISTS probabilite_max text, ADD COLUMN IF NOT EXISTS perimetre_km text,
  ADD COLUMN IF NOT EXISTS distance_max_km text, ADD COLUMN IF NOT EXISTS vent_kmh text,
  ADD COLUMN IF NOT EXISTS tmax_c text, ADD COLUMN IF NOT EXISTS humidite_moy_pct text, ADD COLUMN IF NOT EXISTS est_eteint text;

CREATE TABLE IF NOT EXISTS stg.simulation_scenario_brut (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, lot_id bigint, fichier_source text NOT NULL, charge_le timestamptz NOT NULL DEFAULT now(),
    scenario_code text, libelle text, description text, rayon_initial_km text, meteo_mode text, parametres_json text, version_contrat text);
CREATE TABLE IF NOT EXISTS stg.simulation_modele_brut (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, lot_id bigint, fichier_source text NOT NULL, charge_le timestamptz NOT NULL DEFAULT now(),
    modele_code text, nom text, mode_execution text, git_commit text, poids_sha256 text, taille_cellule_km text,
    seuil_surface text, seuil_contour text, unite_pas text);
CREATE TABLE IF NOT EXISTS stg.simulation_shap_brut (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, lot_id bigint, fichier_source text NOT NULL, charge_le timestamptz NOT NULL DEFAULT now(),
    execution_code text, variable text, libelle text, valeur_entree text, shap_ha text, valeur_base_ha text);

ALTER TABLE dwh.f_simulation_pas
  ADD COLUMN IF NOT EXISTS date_pas_key              integer REFERENCES dwh.d_date(date_key),
  ADD COLUMN IF NOT EXISTS nb_detections_depart      integer,
  ADD COLUMN IF NOT EXISTS nb_cellules_actives       integer CHECK (nb_cellules_actives >= 0),
  ADD COLUMN IF NOT EXISTS probabilite_moyenne_front numeric(5,4) CHECK (probabilite_moyenne_front BETWEEN 0 AND 1),
  ADD COLUMN IF NOT EXISTS probabilite_max           numeric(5,4) CHECK (probabilite_max BETWEEN 0 AND 1),
  ADD COLUMN IF NOT EXISTS perimetre_km              numeric(8,2) CHECK (perimetre_km >= 0),
  ADD COLUMN IF NOT EXISTS distance_max_km           numeric(7,2) CHECK (distance_max_km >= 0),
  ADD COLUMN IF NOT EXISTS vent_kmh                  numeric(5,1),
  ADD COLUMN IF NOT EXISTS tmax_c                    numeric(4,1),
  ADD COLUMN IF NOT EXISTS humidite_moy_pct          numeric(4,1),
  ADD COLUMN IF NOT EXISTS est_eteint                smallint CHECK (est_eteint IN (0,1)),
  ADD COLUMN IF NOT EXISTS taux_croissance_pct       numeric(8,1),   -- calculé par J5 (pas précédent)
  ADD COLUMN IF NOT EXISTS facteur_croissance        numeric(8,2),   -- calculé par J5 (surface / surface initiale)
  ADD COLUMN IF NOT EXISTS surface_km2               numeric(10,3) GENERATED ALWAYS AS (surface_depuis_depart_ha / 100.0) STORED,
  ADD COLUMN IF NOT EXISTS vitesse_propagation_ha_j  numeric(12,2) GENERATED ALWAYS AS (increment_ha) STORED,  -- pas = 1 jour
  ADD COLUMN IF NOT EXISTS indice_forme              numeric(8,3) GENERATED ALWAYS AS
        (perimetre_km / NULLIF(2 * sqrt(pi() * surface_depuis_depart_ha / 100.0), 0)) STORED;  -- 1 = disque, >1 = forme allongée

COMMENT ON COLUMN dwh.f_simulation_pas.surface_simulee_ha       IS 'Mesure : surface en feu (front actif) au pas (ha)';
COMMENT ON COLUMN dwh.f_simulation_pas.increment_ha             IS 'Mesure : nouvelle surface brûlée pendant le pas (ha)';
COMMENT ON COLUMN dwh.f_simulation_pas.surface_depuis_depart_ha IS 'Mesure : surface brûlée cumulée depuis le départ (ha)';
COMMENT ON COLUMN dwh.f_simulation_pas.indice_forme             IS 'Mesure : périmètre / périmètre du disque de même surface';

-- Explication SHAP d'une exécution : une ligne par exécution et par variable météo (table de détail rattachée à ops.sim_execution)
CREATE TABLE IF NOT EXISTS dwh.f_simulation_shap (
    simulation_shap_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    execution_id        bigint   NOT NULL REFERENCES ops.sim_execution(execution_id),
    scenario_key        integer  NOT NULL REFERENCES dwh.d_scenario(scenario_key),
    modele_key          integer  NOT NULL REFERENCES dwh.d_modele(modele_key),
    variable            text     NOT NULL,
    libelle             text     NOT NULL,
    valeur_entree       numeric(10,3),
    shap_ha             numeric(10,2) NOT NULL,        -- Mesure : contribution de la variable à la surface prédite (ha)
    abs_shap_ha         numeric(10,2) GENERATED ALWAYS AS (abs(shap_ha)) STORED,
    valeur_base_ha      numeric(10,2),
    rang                smallint,                      -- calculé par J5 : 1 = variable la plus influente
    lot_id              bigint   NOT NULL REFERENCES ops.lot(lot_id),
    UNIQUE (execution_id, variable)
);

ALTER TABLE stg.simulation_pas_brut      ALTER COLUMN fichier_source SET DEFAULT 'simulation_pas.csv';
ALTER TABLE stg.simulation_scenario_brut ALTER COLUMN fichier_source SET DEFAULT 'simulation_scenarios.csv';
ALTER TABLE stg.simulation_modele_brut   ALTER COLUMN fichier_source SET DEFAULT 'simulation_modeles.csv';
ALTER TABLE stg.simulation_shap_brut     ALTER COLUMN fichier_source SET DEFAULT 'simulation_shap.csv';

-- Chargement brut des 4 fichiers de FireSpreadNet dans stg (appelé par le 1er tDBRow de J5, dossier passé par le contexte Talend)
CREATE OR REPLACE FUNCTION stg.fn_stager_simulation(p_dossier text) RETURNS integer LANGUAGE plpgsql AS $$
DECLARE n integer;
BEGIN
  TRUNCATE stg.simulation_pas_brut, stg.simulation_scenario_brut, stg.simulation_modele_brut, stg.simulation_shap_brut;
  EXECUTE format('COPY stg.simulation_pas_brut (execution_code,indice_pas,date_ref,date_pas,zone_depart_code,scenario_code,modele_code,
      latitude_depart,longitude_depart,nb_detections_depart,nb_cellules_actives,surface_simulee_ha,increment_ha,surface_depuis_depart_ha,
      probabilite_moyenne_front,probabilite_max,perimetre_km,distance_max_km,vent_kmh,tmax_c,humidite_moy_pct,est_eteint,geojson_uri)
      FROM %L WITH (FORMAT csv, HEADER true, ENCODING ''UTF8'')', p_dossier || '/simulation_pas.csv');
  EXECUTE format('COPY stg.simulation_scenario_brut (scenario_code,libelle,description,rayon_initial_km,meteo_mode,parametres_json,version_contrat)
      FROM %L WITH (FORMAT csv, HEADER true, ENCODING ''UTF8'')', p_dossier || '/simulation_scenarios.csv');
  EXECUTE format('COPY stg.simulation_modele_brut (modele_code,nom,mode_execution,git_commit,poids_sha256,taille_cellule_km,seuil_surface,seuil_contour,unite_pas)
      FROM %L WITH (FORMAT csv, HEADER true, ENCODING ''UTF8'')', p_dossier || '/simulation_modeles.csv');
  EXECUTE format('COPY stg.simulation_shap_brut (execution_code,variable,libelle,valeur_entree,shap_ha,valeur_base_ha)
      FROM %L WITH (FORMAT csv, HEADER true, ENCODING ''UTF8'')', p_dossier || '/simulation_shap.csv');
  SELECT count(*) INTO n FROM stg.simulation_pas_brut;
  RETURN n;
END $$;

-- Contrôle des valeurs d'une ligne de simulation (utilisé par J5 ; null = ligne valide)
CREATE OR REPLACE FUNCTION stg.fn_valider_simulation(s stg.simulation_pas_brut) RETURNS text LANGUAGE sql STABLE AS $$
  SELECT CASE
    WHEN s.execution_code IS NULL OR s.execution_code = ''                      THEN 'exécution manquante'
    WHEN s.indice_pas !~ '^[0-9]+$'                                             THEN 'pas invalide'
    WHEN s.date_ref !~ '^\d{4}-\d{2}-\d{2}$' OR s.date_pas !~ '^\d{4}-\d{2}-\d{2}$' THEN 'date invalide'
    WHEN NOT EXISTS (SELECT 1 FROM dwh.d_zone z WHERE z.zone_code = s.zone_depart_code) THEN 'zone inconnue'
    WHEN s.latitude_depart !~ '^-?[0-9.]+$' OR s.longitude_depart !~ '^-?[0-9.]+$'
      OR s.surface_depuis_depart_ha !~ '^[0-9.-]+$' OR s.surface_simulee_ha !~ '^[0-9.-]+$' OR s.increment_ha !~ '^[0-9.-]+$' THEN 'nombre illisible'
    WHEN s.latitude_depart::numeric NOT BETWEEN 36 AND 37.5 OR s.longitude_depart::numeric NOT BETWEEN 8 AND 11 THEN 'départ hors zone'
    WHEN s.surface_depuis_depart_ha::numeric < 0 OR s.surface_simulee_ha::numeric < 0 THEN 'surface négative'
    WHEN s.probabilite_max <> '' AND s.probabilite_max::numeric NOT BETWEEN 0 AND 1 THEN 'probabilité hors 0-1'
  END $$;

-- Transformation stg -> dwh de la simulation, appelée par le dernier tDBRow de J5 (rejouable)
DROP FUNCTION IF EXISTS dwh.fn_charger_simulation(bigint);
CREATE OR REPLACE FUNCTION dwh.fn_charger_simulation() RETURNS integer LANGUAGE plpgsql AS $$
DECLARE n integer; p_lot bigint;
BEGIN
  p_lot := ops.fn_ouvrir_lot('J5', 'SIMULATION', 'simulation_pas.csv');
  UPDATE stg.simulation_pas_brut SET lot_id = p_lot;  UPDATE stg.simulation_shap_brut SET lot_id = p_lot;
  UPDATE stg.simulation_scenario_brut SET lot_id = p_lot; UPDATE stg.simulation_modele_brut SET lot_id = p_lot;
  -- Dimensions : insertion ou mise à jour (SCD type 1)
  INSERT INTO dwh.d_scenario (scenario_code, libelle, description, rayon_initial_km, meteo_mode, parametres_json, version_contrat)
  SELECT DISTINCT ON (scenario_code) trim(scenario_code), libelle, description, NULLIF(rayon_initial_km,'')::numeric, meteo_mode,
         coalesce(NULLIF(parametres_json,''),'{}')::jsonb, version_contrat
  FROM stg.simulation_scenario_brut WHERE scenario_code <> '' ORDER BY scenario_code, id DESC
  ON CONFLICT (scenario_code) DO UPDATE SET libelle = EXCLUDED.libelle, description = EXCLUDED.description,
     meteo_mode = EXCLUDED.meteo_mode, parametres_json = EXCLUDED.parametres_json, version_contrat = EXCLUDED.version_contrat;

  INSERT INTO dwh.d_modele (modele_code, nom, mode_execution, git_commit, poids_sha256, taille_cellule_km, seuil_surface, seuil_contour, unite_pas)
  SELECT DISTINCT ON (modele_code) trim(modele_code), nom, mode_execution, git_commit, poids_sha256, taille_cellule_km::numeric,
         seuil_surface::numeric, seuil_contour::numeric, unite_pas
  FROM stg.simulation_modele_brut WHERE modele_code <> '' ORDER BY modele_code, id DESC
  ON CONFLICT (modele_code) DO UPDATE SET nom = EXCLUDED.nom, mode_execution = EXCLUDED.mode_execution, git_commit = EXCLUDED.git_commit,
     poids_sha256 = EXCLUDED.poids_sha256, taille_cellule_km = EXCLUDED.taille_cellule_km, seuil_surface = EXCLUDED.seuil_surface,
     seuil_contour = EXCLUDED.seuil_contour, unite_pas = EXCLUDED.unite_pas;

  -- Rejets motivés
  DELETE FROM ops.rejet WHERE cible IN ('f_simulation_pas', 'f_simulation_shap');
  INSERT INTO ops.rejet (lot_id, job, cible, cause, ligne_brute)
  SELECT p_lot, 'J5', 'f_simulation_pas', c.cause, concat_ws(';', s.execution_code, s.indice_pas, s.date_ref, s.zone_depart_code, s.scenario_code)
  FROM stg.simulation_pas_brut s CROSS JOIN LATERAL (SELECT stg.fn_valider_simulation(s) AS cause) c WHERE c.cause IS NOT NULL;
  INSERT INTO ops.rejet (lot_id, job, cible, cause, ligne_brute)
  SELECT p_lot, 'J5', 'f_simulation_pas', 'scénario ou modèle inconnu', concat_ws(';', s.execution_code, s.scenario_code, s.modele_code)
  FROM stg.simulation_pas_brut s
  WHERE stg.fn_valider_simulation(s) IS NULL
    AND (NOT EXISTS (SELECT 1 FROM dwh.d_scenario d WHERE d.scenario_code = s.scenario_code)
      OR NOT EXISTS (SELECT 1 FROM dwh.d_modele m WHERE m.modele_code = s.modele_code));

  -- Exécutions (une par execution_code), faits rechargés entièrement
  TRUNCATE dwh.f_simulation_shap, dwh.f_simulation_pas;
  DELETE FROM ops.sim_execution;
  INSERT INTO ops.sim_execution (execution_code, lot_id, nb_pas, statut, remarque)
  SELECT execution_code, p_lot, max(indice_pas::int) , 'CHARGEE', 'FireSpreadNet U-Net + Attention, inférence hors ligne'
  FROM stg.simulation_pas_brut s WHERE stg.fn_valider_simulation(s) IS NULL GROUP BY execution_code;

  INSERT INTO dwh.f_simulation_pas (execution_id, indice_pas, date_ref_key, date_pas_key, zone_depart_key, scenario_key, modele_key,
         latitude_depart, longitude_depart, surface_simulee_ha, increment_ha, surface_depuis_depart_ha, lot_id, export_brut_uri, geojson_uri,
         nb_detections_depart, nb_cellules_actives, probabilite_moyenne_front, probabilite_max, perimetre_km, distance_max_km,
         vent_kmh, tmax_c, humidite_moy_pct, est_eteint, taux_croissance_pct, facteur_croissance)
  SELECT e.execution_id, s.indice_pas::int, replace(s.date_ref,'-','')::int, replace(s.date_pas,'-','')::int, z.zone_key, sc.scenario_key, mo.modele_key,
         s.latitude_depart::numeric, s.longitude_depart::numeric, s.surface_simulee_ha::numeric, s.increment_ha::numeric,
         s.surface_depuis_depart_ha::numeric, p_lot, s.fichier_source, s.geojson_uri,
         NULLIF(s.nb_detections_depart,'')::int, NULLIF(s.nb_cellules_actives,'')::int, NULLIF(s.probabilite_moyenne_front,'')::numeric,
         NULLIF(s.probabilite_max,'')::numeric, NULLIF(s.perimetre_km,'')::numeric, NULLIF(s.distance_max_km,'')::numeric,
         NULLIF(s.vent_kmh,'')::numeric, NULLIF(s.tmax_c,'')::numeric, NULLIF(s.humidite_moy_pct,'')::numeric, NULLIF(s.est_eteint,'')::int,
         round(100.0 * s.increment_ha::numeric / NULLIF(lag(s.surface_depuis_depart_ha::numeric) OVER w, 0), 1),
         round(s.surface_depuis_depart_ha::numeric / NULLIF(first_value(s.surface_depuis_depart_ha::numeric) OVER w, 0), 2)
  FROM stg.simulation_pas_brut s
  JOIN ops.sim_execution e ON e.execution_code = s.execution_code
  JOIN dwh.d_zone z ON z.zone_code = s.zone_depart_code
  JOIN dwh.d_scenario sc ON sc.scenario_code = s.scenario_code
  JOIN dwh.d_modele mo ON mo.modele_code = s.modele_code
  WHERE stg.fn_valider_simulation(s) IS NULL
  WINDOW w AS (PARTITION BY s.execution_code ORDER BY s.indice_pas::int);
  GET DIAGNOSTICS n = ROW_COUNT;

  INSERT INTO dwh.f_simulation_shap (execution_id, scenario_key, modele_key, variable, libelle, valeur_entree, shap_ha, valeur_base_ha, rang, lot_id)
  SELECT e.execution_id, x.scenario_key, x.modele_key, b.variable, b.libelle, NULLIF(b.valeur_entree,'')::numeric, b.shap_ha::numeric,
         NULLIF(b.valeur_base_ha,'')::numeric, rank() OVER (PARTITION BY e.execution_id ORDER BY abs(b.shap_ha::numeric) DESC), p_lot
  FROM stg.simulation_shap_brut b
  JOIN ops.sim_execution e ON e.execution_code = b.execution_code
  JOIN LATERAL (SELECT f.scenario_key, f.modele_key FROM dwh.f_simulation_pas f WHERE f.execution_id = e.execution_id LIMIT 1) x ON true
  WHERE b.shap_ha ~ '^-?[0-9.]+$';

  UPDATE ops.lot SET fin = now(), lignes_lues = (SELECT count(*) FROM stg.simulation_pas_brut), lignes_chargees = n,
         lignes_rejetees = (SELECT count(*) FROM ops.rejet WHERE cible = 'f_simulation_pas'), statut = 'SUCCES'
  WHERE lot_id = p_lot;
  RETURN n;
END $$;

-- =====================================================================
-- 4. Vues du tableau de bord (jointures + agrégations des mesures stockées)
-- =====================================================================
CREATE OR REPLACE VIEW dwh.v_detection_retenue AS
SELECT f.detection_key, f.date_key, f.heure_key, f.zone_key, z.zone_code, dd.date_jour, dd.annee, dd.mois, f.observation_utc,
       f.latitude, f.longitude, f.bright_ti4_k, f.frp_mw, f.densite_frp_mw_km2, f.confiance_code,
       dwh.fn_confiance_niveau(f.confiance_code) AS confiance_niveau, f.type_point, dwh.fn_type_libelle(f.type_point) AS type_libelle,
       f.jour_nuit, f.est_nuit, f.est_confiance_elevee, f.est_saturee, (f.est_saturee = 1) AS est_sature,
       l.flux AS flux_origine, f.lot_id
FROM dwh.f_detection f
JOIN ops.lot l ON l.lot_id = f.lot_id
JOIN dwh.d_zone z ON z.zone_key = f.zone_key
JOIN dwh.d_date dd ON dd.date_key = f.date_key
WHERE f.est_retenue = 1;

CREATE OR REPLACE VIEW dwh.v_qualite_detection AS
SELECT dwh.fn_type_libelle(type_point) AS type_libelle, dwh.fn_confiance_niveau(confiance_code) AS confiance_niveau,
       est_dans_pays, type_infere, count(*) AS nb_detections, sum(est_retenue) AS nb_retenues,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS part_pct
FROM dwh.f_detection
GROUP BY type_point, confiance_code, est_dans_pays, type_infere;

CREATE OR REPLACE VIEW dwh.v_meteo_vigilance AS
SELECT m.meteo_key, m.date_key, m.zone_key, dd.date_jour, dd.annee, dd.mois, z.zone_code, m.statut_meteo, m.modele_meteo,
       m.tmax_c, m.tmin_c, m.amplitude_thermique_c, m.humidite_moy_pct, m.humidite_min_pct, m.pluie_mm, m.vent_max_kmh,
       m.direction_dominante_deg, dwh.fn_secteur_vent(m.direction_dominante_deg) AS vent_secteur,
       (m.ind_chaleur = 1) AS v_chaleur, (m.ind_air_sec = 1) AS v_air_sec, (m.ind_vent_fort = 1) AS v_vent, (m.ind_sans_pluie = 1) AS v_sans_pluie,
       m.ind_chaleur, m.ind_air_sec, m.ind_vent_fort, m.ind_sans_pluie, m.score_vigilance, m.est_risque_eleve, m.vpd_hpa, m.indice_hdw
FROM dwh.f_meteo_jour m
JOIN dwh.d_date dd ON dd.date_key = m.date_key
JOIN dwh.d_zone z  ON z.zone_key  = m.zone_key;

CREATE OR REPLACE VIEW dwh.v_jour_zone AS
WITH d AS (
    SELECT date_key, zone_key, sum(est_retenue) AS nb_detections, sum(frp_retenue_mw) AS frp_total_mw,
           sum(est_confiance_elevee * est_retenue) AS nb_confiance_elevee
    FROM dwh.f_detection GROUP BY date_key, zone_key
)
SELECT v.date_jour, v.annee, v.mois, (v.mois BETWEEN 6 AND 10) AS saison_feux, v.zone_code, v.statut_meteo,
       v.tmax_c, v.humidite_min_pct, v.pluie_mm, v.vent_max_kmh, v.vent_secteur, v.score_vigilance, v.est_risque_eleve,
       v.vpd_hpa, v.indice_hdw,
       coalesce(d.nb_detections,0) AS nb_detections, coalesce(d.frp_total_mw,0) AS frp_total_mw,
       coalesce(d.nb_confiance_elevee,0) AS nb_confiance_elevee, (coalesce(d.nb_detections,0) > 0) AS jour_avec_feu
FROM dwh.v_meteo_vigilance v
LEFT JOIN d ON d.date_key = v.date_key AND d.zone_key = v.zone_key;

CREATE OR REPLACE VIEW dwh.v_detection_temps_reel AS
SELECT r.detection_key, r.observation_utc, r.latitude, r.longitude, r.zone_code, r.frp_mw, r.confiance_niveau,
       r.type_libelle, r.jour_nuit, r.flux_origine,
       round((extract(epoch FROM (now() - r.observation_utc)) / 3600)::numeric, 1) AS age_heures
FROM dwh.v_detection_retenue r
WHERE r.observation_utc >= now() - interval '7 days';

CREATE OR REPLACE VIEW dwh.v_source_fixe AS
SELECT avg(latitude) AS lat, avg(longitude) AS lon, count(DISTINCT date_key) AS nb_jours
FROM dwh.f_detection
WHERE type_point = 2 AND NOT type_infere
GROUP BY round(latitude, 3), round(longitude, 3)
HAVING count(DISTINCT date_key) >= 10;

CREATE OR REPLACE VIEW dwh.v_simulation_pas AS
SELECT s.simulation_pas_key, e.execution_code, sc.scenario_code, sc.libelle AS scenario_libelle, sc.description AS scenario_description,
       mo.modele_code, mo.nom AS modele_nom, mo.unite_pas, dd.date_jour AS date_ref, dp.date_jour AS date_pas, z.zone_code AS zone_depart,
       s.indice_pas, s.latitude_depart, s.longitude_depart, s.nb_detections_depart, s.nb_cellules_actives,
       s.surface_simulee_ha, s.increment_ha, s.surface_depuis_depart_ha, s.surface_km2, s.vitesse_propagation_ha_j,
       s.taux_croissance_pct, s.facteur_croissance, s.perimetre_km, s.distance_max_km, s.indice_forme,
       s.probabilite_moyenne_front, s.probabilite_max, s.vent_kmh, s.tmax_c, s.humidite_moy_pct, s.est_eteint, s.geojson_uri
FROM dwh.f_simulation_pas s
JOIN ops.sim_execution e ON e.execution_id = s.execution_id
JOIN dwh.d_scenario sc   ON sc.scenario_key = s.scenario_key
JOIN dwh.d_modele mo     ON mo.modele_key   = s.modele_key
JOIN dwh.d_date dd       ON dd.date_key     = s.date_ref_key
LEFT JOIN dwh.d_date dp  ON dp.date_key     = s.date_pas_key
JOIN dwh.d_zone z        ON z.zone_key      = s.zone_depart_key;

-- Une ligne par exécution : état final
CREATE OR REPLACE VIEW dwh.v_simulation_resume AS
SELECT DISTINCT ON (execution_code) execution_code, scenario_code, scenario_libelle, zone_depart, date_ref,
       latitude_depart, longitude_depart, nb_detections_depart, surface_depuis_depart_ha AS surface_finale_ha,
       facteur_croissance AS facteur_croissance_final, distance_max_km, perimetre_km, indice_forme,
       (SELECT max(v2.increment_ha) FROM dwh.v_simulation_pas v2 WHERE v2.execution_code = v.execution_code) AS increment_max_ha,
       (SELECT min(v2.indice_pas) FROM dwh.v_simulation_pas v2 WHERE v2.execution_code = v.execution_code AND v2.est_eteint = 1) AS jour_extinction,
       geojson_uri
FROM dwh.v_simulation_pas v
ORDER BY execution_code, indice_pas DESC;

CREATE OR REPLACE VIEW dwh.v_simulation_shap AS
SELECT e.execution_code, sc.scenario_code, sc.libelle AS scenario_libelle, x.variable, x.libelle, x.valeur_entree,
       x.shap_ha, x.abs_shap_ha, x.valeur_base_ha, x.rang
FROM dwh.f_simulation_shap x
JOIN ops.sim_execution e ON e.execution_id = x.execution_id
JOIN dwh.d_scenario sc ON sc.scenario_key = x.scenario_key;

-- KPI techniques : un lot = une exécution de job
CREATE OR REPLACE VIEW dwh.v_kpi_technique AS
SELECT l.lot_id, l.job, l.flux, l.fichier_source, l.debut, l.fin, l.statut,
       round(extract(epoch FROM (l.fin - l.debut))::numeric, 1) AS duree_s,
       l.lignes_lues, l.lignes_chargees, l.lignes_rejetees,
       round(100.0 * l.lignes_rejetees / NULLIF(l.lignes_lues, 0), 2) AS taux_rejet_pct
FROM ops.lot l;

CREATE OR REPLACE VIEW dwh.v_fraicheur AS
SELECT max(fin) FILTER (WHERE statut = 'SUCCES') AS derniere_maj_reussie,
       (SELECT max(observation_utc) FROM dwh.f_detection) AS derniere_detection,
       (SELECT max(dd.date_jour) FROM dwh.f_meteo_jour m JOIN dwh.d_date dd ON dd.date_key = m.date_key WHERE m.statut_meteo = 'REANALYSE') AS derniere_reanalyse,
       count(*) FILTER (WHERE statut = 'ECHEC') AS nb_lots_en_echec
FROM ops.lot;
