-- FireWatch BI - 07 : les mesures sont désormais calculées par Talend (tMap de J2, J3 et J5), plus par la base.
-- Remplace les colonnes calculées (GENERATED) du script 06 par des colonnes ordinaires que les tMap remplissent,
-- ajoute l'Indice de Danger FireWatch (IDF) dans F_METEO_JOUR, les contrôles croisés de J4 et les vues de décision.
-- À exécuter une fois dans pgAdmin, puis relancer J_PIPELINE. Rejouable.

DROP VIEW IF EXISTS dwh.v_detection_temps_reel, dwh.v_jour_zone, dwh.v_detection_retenue, dwh.v_qualite_detection,
                    dwh.v_meteo_vigilance, dwh.v_simulation_pas, dwh.v_simulation_shap, dwh.v_simulation_resume,
                    dwh.v_kpi_technique, dwh.v_fraicheur, dwh.v_danger_prevision, dwh.v_idf_fiabilite,
                    dwh.v_idf_performance, dwh.v_controle_qualite CASCADE;

-- Supprime toute colonne calculée par la base dans les trois tables de faits et la table SHAP
DO $$ DECLARE r record; BEGIN
  FOR r IN SELECT table_schema, table_name, column_name FROM information_schema.columns
           WHERE table_schema = 'dwh' AND table_name IN ('f_detection','f_meteo_jour','f_simulation_pas','f_simulation_shap') AND is_generated = 'ALWAYS'
  LOOP EXECUTE format('ALTER TABLE %I.%I DROP COLUMN %I', r.table_schema, r.table_name, r.column_name); END LOOP;
END $$;

-- 1. F_DETECTION : mesures écrites par le tMap_1 de J2 (R9 et R12 comprises)
ALTER TABLE dwh.f_detection
  ADD COLUMN IF NOT EXISTS est_retenue          smallint CHECK (est_retenue IN (0,1)),
  ADD COLUMN IF NOT EXISTS frp_retenue_mw       numeric(8,2) CHECK (frp_retenue_mw >= 0),
  ADD COLUMN IF NOT EXISTS est_confiance_elevee smallint CHECK (est_confiance_elevee IN (0,1)),
  ADD COLUMN IF NOT EXISTS est_saturee          smallint CHECK (est_saturee IN (0,1)),
  ADD COLUMN IF NOT EXISTS est_nuit             smallint CHECK (est_nuit IN (0,1)),
  ADD COLUMN IF NOT EXISTS surface_pixel_km2    numeric(6,3),
  ADD COLUMN IF NOT EXISTS densite_frp_mw_km2   numeric(10,2),
  ADD COLUMN IF NOT EXISTS ecart_ti4_ti5_k      numeric(6,2);

-- 2. F_METEO_JOUR : vigilance, déficit de vapeur, indice HDW, jours secs et Indice de Danger FireWatch (tMap_1 de J3)
ALTER TABLE dwh.f_meteo_jour
  ADD COLUMN IF NOT EXISTS amplitude_thermique_c   numeric(4,1),
  ADD COLUMN IF NOT EXISTS ind_chaleur             smallint CHECK (ind_chaleur IN (0,1)),
  ADD COLUMN IF NOT EXISTS ind_air_sec             smallint CHECK (ind_air_sec IN (0,1)),
  ADD COLUMN IF NOT EXISTS ind_vent_fort           smallint CHECK (ind_vent_fort IN (0,1)),
  ADD COLUMN IF NOT EXISTS ind_sans_pluie          smallint CHECK (ind_sans_pluie IN (0,1)),
  ADD COLUMN IF NOT EXISTS score_vigilance         smallint CHECK (score_vigilance BETWEEN 0 AND 4),
  ADD COLUMN IF NOT EXISTS est_risque_eleve        smallint CHECK (est_risque_eleve IN (0,1)),
  ADD COLUMN IF NOT EXISTS vpd_hpa                 numeric(6,2),
  ADD COLUMN IF NOT EXISTS indice_hdw              numeric(7,1),
  ADD COLUMN IF NOT EXISTS jours_secs_consecutifs  smallint CHECK (jours_secs_consecutifs >= 0),
  ADD COLUMN IF NOT EXISTS probabilite_feu         numeric(5,4) CHECK (probabilite_feu BETWEEN 0 AND 1),
  ADD COLUMN IF NOT EXISTS classe_danger           text,
  ADD COLUMN IF NOT EXISTS facteur_principal       text,
  ADD COLUMN IF NOT EXISTS contribution_principale numeric(6,3);
COMMENT ON COLUMN dwh.f_meteo_jour.probabilite_feu IS 'Mesure : Indice de Danger FireWatch, probabilité d''au moins une détection retenue dans la zone ce jour (régression logistique calibrée 2024-2025, calculée dans le tMap de J3)';
COMMENT ON COLUMN dwh.f_meteo_jour.facteur_principal IS 'Explication locale : variable météo qui augmente le plus le danger ce jour-là';

-- 3. F_SIMULATION_PAS : mesures écrites par le tMap_1 de J5
ALTER TABLE dwh.f_simulation_pas
  ADD COLUMN IF NOT EXISTS surface_km2              numeric(10,3),
  ADD COLUMN IF NOT EXISTS vitesse_propagation_ha_j numeric(12,2),
  ADD COLUMN IF NOT EXISTS indice_forme             numeric(8,3);
ALTER TABLE dwh.f_simulation_shap ADD COLUMN IF NOT EXISTS abs_shap_ha numeric(10,2);

-- 4. Contrôles croisés (J4) : chaque règle Java de J2 est recalculée en SQL et comparée
CREATE TABLE IF NOT EXISTS ops.controle_qualite (
    controle_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    controle    text NOT NULL,
    execute_le  timestamptz NOT NULL DEFAULT now(),
    ecarts      integer NOT NULL,
    total       integer NOT NULL,
    statut      text GENERATED ALWAYS AS (CASE WHEN ecarts = 0 THEN 'CONFORME' WHEN ecarts <= 0.001 * total THEN 'TOLERE' ELSE 'ECART' END) STORED
);
CREATE OR REPLACE FUNCTION ops.fn_verifier_controles() RETURNS integer LANGUAGE plpgsql AS $$
DECLARE n integer;
BEGIN
  SELECT count(*) INTO n FROM ops.controle_qualite WHERE execute_le > now() - interval '1 hour' AND statut = 'ECART';
  IF n > 0 THEN RAISE EXCEPTION 'Contrôle croisé en écart (%) : voir ops.controle_qualite', n; END IF;
  RETURN 0;
END $$;

-- 5. Simulation : préparation (lot, dimensions, exécutions) et finalisation (SHAP, comptes), appelées par J5
DROP FUNCTION IF EXISTS dwh.fn_charger_simulation();
DROP FUNCTION IF EXISTS dwh.fn_charger_simulation(bigint);
DROP FUNCTION IF EXISTS stg.fn_valider_simulation(stg.simulation_pas_brut);

ALTER TABLE ops.sim_execution DROP CONSTRAINT IF EXISTS sim_execution_statut_check;
ALTER TABLE ops.sim_execution ADD CONSTRAINT sim_execution_statut_check CHECK (statut IN ('EN_COURS', 'CHARGEE', 'ECHEC'));

CREATE OR REPLACE FUNCTION dwh.fn_preparer_simulation() RETURNS bigint LANGUAGE plpgsql AS $$
DECLARE p_lot bigint;
BEGIN
  p_lot := ops.fn_ouvrir_lot('J5', 'SIMULATION', 'simulation_pas.csv');
  UPDATE stg.simulation_pas_brut SET lot_id = p_lot;  UPDATE stg.simulation_shap_brut SET lot_id = p_lot;
  UPDATE stg.simulation_scenario_brut SET lot_id = p_lot; UPDATE stg.simulation_modele_brut SET lot_id = p_lot;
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
  DELETE FROM ops.rejet WHERE cible IN ('f_simulation_pas', 'f_simulation_shap');
  TRUNCATE dwh.f_simulation_shap, dwh.f_simulation_pas;
  DELETE FROM ops.sim_execution;
  INSERT INTO ops.sim_execution (execution_code, lot_id, statut, remarque)
  SELECT DISTINCT trim(execution_code), p_lot, 'EN_COURS', 'FireSpreadNet U-Net + Attention, inférence hors ligne'
  FROM stg.simulation_pas_brut WHERE coalesce(trim(execution_code), '') <> '';
  RETURN p_lot;
END $$;

CREATE OR REPLACE FUNCTION dwh.fn_finaliser_simulation() RETURNS integer LANGUAGE plpgsql AS $$
DECLARE p_lot bigint; n integer;
BEGIN
  SELECT max(lot_id) INTO p_lot FROM ops.lot WHERE job = 'J5';
  INSERT INTO dwh.f_simulation_shap (execution_id, scenario_key, modele_key, variable, libelle, valeur_entree, shap_ha, abs_shap_ha, valeur_base_ha, rang, lot_id)
  SELECT e.execution_id, x.scenario_key, x.modele_key, b.variable, b.libelle, NULLIF(b.valeur_entree,'')::numeric, b.shap_ha::numeric,
         abs(b.shap_ha::numeric), NULLIF(b.valeur_base_ha,'')::numeric, rank() OVER (PARTITION BY e.execution_id ORDER BY abs(b.shap_ha::numeric) DESC), p_lot
  FROM stg.simulation_shap_brut b
  JOIN ops.sim_execution e ON e.execution_code = b.execution_code
  JOIN LATERAL (SELECT f.scenario_key, f.modele_key FROM dwh.f_simulation_pas f WHERE f.execution_id = e.execution_id LIMIT 1) x ON true
  WHERE b.shap_ha ~ '^-?[0-9.]+$';
  UPDATE ops.sim_execution e SET nb_pas = s.n, statut = 'CHARGEE' FROM (SELECT execution_id, max(indice_pas) n FROM dwh.f_simulation_pas GROUP BY 1) s
  WHERE s.execution_id = e.execution_id;
  SELECT count(*) INTO n FROM dwh.f_simulation_pas;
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
       m.ind_chaleur, m.ind_air_sec, m.ind_vent_fort, m.ind_sans_pluie, m.score_vigilance, m.est_risque_eleve, m.vpd_hpa, m.indice_hdw,
       m.jours_secs_consecutifs, m.probabilite_feu, m.classe_danger, m.facteur_principal, m.contribution_principale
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
       v.vpd_hpa, v.indice_hdw, v.jours_secs_consecutifs, v.probabilite_feu, v.classe_danger, v.facteur_principal,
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


-- =====================================================================
-- 6. Vues de décision (Indice de Danger FireWatch) et de supervision
-- =====================================================================
-- Danger du jour et des 3 jours suivants par zone (prévision ECMWF passée dans l'IDF)
CREATE OR REPLACE VIEW dwh.v_danger_prevision AS
SELECT date_jour, zone_code, statut_meteo, probabilite_feu, classe_danger, facteur_principal, contribution_principale,
       score_vigilance, tmax_c, humidite_min_pct, vent_max_kmh, pluie_mm, jours_secs_consecutifs,
       rank() OVER (PARTITION BY date_jour ORDER BY probabilite_feu DESC) AS rang_zone
FROM dwh.v_meteo_vigilance
WHERE date_jour >= (SELECT max(date_jour) FROM dwh.v_meteo_vigilance WHERE statut_meteo <> 'PREVISION') - 1;

-- Fiabilité de l'IDF : probabilité annoncée contre fréquence observée, par année et par classe (contrôle de calibration)
CREATE OR REPLACE VIEW dwh.v_idf_fiabilite AS
SELECT annee, classe_danger, count(*) AS zone_jours, round(avg(probabilite_feu), 3) AS probabilite_annoncee,
       round(avg(jour_avec_feu::int), 3) AS frequence_observee, sum(nb_detections) AS detections
FROM dwh.v_jour_zone WHERE statut_meteo <> 'PREVISION' AND probabilite_feu IS NOT NULL
GROUP BY annee, classe_danger;

-- Capacité de discrimination : part des feux capturés en surveillant les zone-jours les plus dangereux
CREATE OR REPLACE VIEW dwh.v_idf_performance AS
WITH j AS (SELECT annee, probabilite_feu, score_vigilance, nb_detections, jour_avec_feu::int AS feu FROM dwh.v_jour_zone
           WHERE statut_meteo <> 'PREVISION' AND probabilite_feu IS NOT NULL),
r AS (SELECT annee, feu, nb_detections, ntile(10) OVER (PARTITION BY annee ORDER BY probabilite_feu DESC) AS decile_idf,
             ntile(10) OVER (PARTITION BY annee ORDER BY score_vigilance DESC, random()) AS decile_score FROM j)
SELECT annee, decile_idf AS decile, sum(feu) FILTER (WHERE true) AS jours_feu_idf,
       (SELECT sum(r2.feu) FROM r r2 WHERE r2.annee = r.annee AND r2.decile_score = r.decile_idf) AS jours_feu_score,
       (SELECT sum(r3.feu) FROM r r3 WHERE r3.annee = r.annee) AS jours_feu_total
FROM r GROUP BY annee, decile_idf;

CREATE OR REPLACE VIEW dwh.v_controle_qualite AS
SELECT DISTINCT ON (controle) controle, execute_le, ecarts, total, statut FROM ops.controle_qualite ORDER BY controle, execute_le DESC;
