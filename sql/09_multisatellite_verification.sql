-- FireWatch BI - 09 : collecte multi-satellite, continuité de la collecte et boucle de vérification de l'indice.
--   1. Dimension satellite : NOAA-20 et NOAA-21 s'ajoutent à Suomi NPP (dont le flux temps réel s'est arrêté le 02/11/2026).
--   2. Zone de transit : retrait des lignes des anciens fichiers mono-satellite (remplacés par le rattrapage trois satellites).
--   3. Vues : satellite dans les détections, couverture par satellite, continuité de la collecte.
--   4. F_PREVISION_IDF : table de faits des prévisions archivées (zone x jour cible x jour d'émission).
--   5. Boucle de vérification : archivage des prévisions du jour, mesure du biais, garde-fou de recalibrage (appelée par J4).
--   6. Vues de vérification : fiabilité par échéance, par classe, comparaison à la climatologie.
-- À exécuter une fois, puis relancer la chaîne. Rejouable.

-- ============ 1. Dimension satellite ============
INSERT INTO dwh.d_satellite (satellite_code, nom, instrument, resolution_nominale_m) VALUES
  ('N20', 'NOAA-20', 'VIIRS', 375), ('N21', 'NOAA-21', 'VIIRS', 375)
ON CONFLICT (satellite_code) DO NOTHING;

-- ============ 2. Zone de transit ============
DELETE FROM stg.nasa_detection_brut
WHERE fichier_source NOT IN ('nasa_nord_2024.csv', 'nasa_nord_2025.csv', 'nasa_comblement_archive_2026.csv', 'nasa_comblement_temps_reel.csv');

-- ============ 3. Vues de détection et de collecte ============
DROP VIEW IF EXISTS dwh.v_detection_temps_reel;
DROP VIEW IF EXISTS dwh.v_detection_retenue;
CREATE VIEW dwh.v_detection_retenue AS
SELECT f.detection_key, f.date_key, f.heure_key, f.zone_key, z.zone_code, dd.date_jour, dd.annee, dd.mois, f.observation_utc,
       f.latitude, f.longitude, f.bright_ti4_k, f.frp_mw, f.densite_frp_mw_km2, f.confiance_code,
       dwh.fn_confiance_niveau(f.confiance_code) AS confiance_niveau, f.type_point, dwh.fn_type_libelle(f.type_point) AS type_libelle,
       f.jour_nuit, f.est_nuit, f.est_confiance_elevee, f.est_saturee, (f.est_saturee = 1) AS est_sature,
       l.flux AS flux_origine, f.lot_id, s.satellite_code, s.nom AS satellite
FROM dwh.f_detection f
JOIN ops.lot l ON l.lot_id = f.lot_id
JOIN dwh.d_zone z ON z.zone_key = f.zone_key
JOIN dwh.d_date dd ON dd.date_key = f.date_key
JOIN dwh.d_satellite s ON s.satellite_key = f.satellite_key
WHERE f.est_retenue = 1;

CREATE VIEW dwh.v_detection_temps_reel AS
SELECT r.detection_key, r.observation_utc, r.latitude, r.longitude, r.zone_code, r.frp_mw, r.confiance_niveau,
       r.type_libelle, r.jour_nuit, r.flux_origine, r.satellite,
       round((extract(epoch FROM (now() - r.observation_utc)) / 3600)::numeric, 1) AS age_heures
FROM dwh.v_detection_retenue r
WHERE r.observation_utc >= now() - interval '7 days';

-- Couverture par satellite : ce que chaque sonde apporte et jusqu'à quand elle publie
CREATE OR REPLACE VIEW dwh.v_couverture_satellite AS
SELECT s.satellite_code, s.nom AS satellite, count(*) AS nb_detections, sum(f.est_retenue) AS nb_retenues,
       min(f.observation_utc) AS premiere_observation, max(f.observation_utc) AS derniere_observation,
       round((extract(epoch FROM (now() - max(f.observation_utc))) / 86400)::numeric, 1) AS jours_depuis_derniere,
       CASE WHEN max(f.observation_utc) >= now() - interval '21 days' THEN 'actif' ELSE 'flux arrêté' END AS etat
FROM dwh.f_detection f JOIN dwh.d_satellite s ON s.satellite_key = f.satellite_key
GROUP BY s.satellite_code, s.nom;

-- Jours-zone avec feu selon le satellite : mesure l'apport de la collecte multi-satellite
CREATE OR REPLACE VIEW dwh.v_jour_zone_satellite AS
SELECT dd.date_jour, dd.annee, dd.mois, z.zone_code, s.nom AS satellite, count(*) AS nb_detections, sum(f.frp_retenue_mw) AS frp_total_mw
FROM dwh.f_detection f
JOIN dwh.d_satellite s ON s.satellite_key = f.satellite_key
JOIN dwh.d_date dd ON dd.date_key = f.date_key
JOIN dwh.d_zone z ON z.zone_key = f.zone_key
WHERE f.est_retenue = 1
GROUP BY dd.date_jour, dd.annee, dd.mois, z.zone_code, s.nom;

-- Continuité de la collecte : une ligne par jour, nombre de passages réussis de la chaîne et plus long intervalle entre deux passages
CREATE OR REPLACE VIEW dwh.v_continuite_collecte AS
WITH p AS (
    SELECT fin, lag(fin) OVER (ORDER BY fin) AS precedent
    FROM ops.lot WHERE job = 'J1' AND flux = 'NRT' AND statut = 'SUCCES' AND fin IS NOT NULL
)
SELECT (fin AT TIME ZONE 'UTC')::date AS jour, count(*) AS nb_passages,
       round(max(extract(epoch FROM (fin - precedent)) / 3600)::numeric, 1) AS intervalle_max_h,
       max(fin) AS dernier_passage
FROM p GROUP BY 1;

-- ============ 4. F_PREVISION_IDF : grain = une zone x un jour cible x un jour d'émission ============
CREATE OR REPLACE FUNCTION dwh.fn_classe_danger(p numeric) RETURNS text LANGUAGE sql IMMUTABLE AS $$
  SELECT CASE WHEN p IS NULL THEN NULL WHEN p >= 0.50 THEN 'très élevé' WHEN p >= 0.30 THEN 'élevé'
              WHEN p >= 0.15 THEN 'modéré' WHEN p >= 0.05 THEN 'faible' ELSE 'très faible' END
$$;

CREATE TABLE IF NOT EXISTS dwh.f_prevision_idf (
    prevision_key        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    date_cible_key       integer  NOT NULL REFERENCES dwh.d_date(date_key),
    zone_key             smallint NOT NULL REFERENCES dwh.d_zone(zone_key),
    date_emission        date     NOT NULL,
    echeance_j           smallint NOT NULL CHECK (echeance_j BETWEEN 0 AND 16),
    origine              text     NOT NULL CHECK (origine IN ('OPERATIONNELLE', 'RECONSTITUEE')),
    tmax_c               numeric(4,1),
    humidite_min_pct     numeric(4,1),
    vent_max_kmh         numeric(5,1),
    probabilite_feu      numeric(5,4) NOT NULL CHECK (probabilite_feu BETWEEN 0 AND 1),
    classe_danger        text NOT NULL,
    facteur_principal    text,
    correction_logit     numeric(6,3) NOT NULL DEFAULT 0,
    probabilite_corrigee numeric(5,4) NOT NULL CHECK (probabilite_corrigee BETWEEN 0 AND 1),
    enregistre_le        timestamptz NOT NULL DEFAULT now(),
    UNIQUE (zone_key, date_cible_key, date_emission)
);
CREATE INDEX IF NOT EXISTS ix_f_prevision_emission ON dwh.f_prevision_idf (date_emission);
COMMENT ON TABLE dwh.f_prevision_idf IS 'Prévisions de danger archivées. OPERATIONNELLE : écrite par la chaîne le jour de l''émission. RECONSTITUEE : recalculée a posteriori avec les prévisions ECMWF émises à l''époque (API Previous Runs d''Open-Meteo) et l''activité connue ce jour-là.';

CREATE TABLE IF NOT EXISTS stg.prevision_idf_brut (
    zone_code text, date_cible text, echeance_j text, tmax_c text, humidite_min_pct text, vent_max_kmh text,
    feu_veille text, jours_feu_7j text, date_emission text, probabilite_feu text
);

-- Garde-fou de recalibrage : une ligne par jour de calcul
CREATE TABLE IF NOT EXISTS dwh.f_garde_fou (
    date_calcul      date PRIMARY KEY,
    fenetre_debut    date NOT NULL,
    fenetre_fin      date NOT NULL,
    nb_previsions    integer NOT NULL,
    probabilite_moy  numeric(6,4),
    frequence_obs    numeric(6,4),
    biais            numeric(6,4),          -- annoncé - observé
    z_biais          numeric(7,2),          -- biais rapporté à son écart-type (blocs journaliers)
    correction_logit numeric(6,3) NOT NULL DEFAULT 0,
    appliquee        boolean NOT NULL DEFAULT false,
    calcule_le       timestamptz NOT NULL DEFAULT now()
);

-- ============ 5. Boucle de vérification (appelée par J4 à chaque passage) ============
CREATE OR REPLACE FUNCTION dwh.fn_boucle_verification(p_fenetre integer DEFAULT 180, p_seuil_z numeric DEFAULT 3.0) RETURNS integer
LANGUAGE plpgsql AS $$
DECLARE
  v_jour date := (now() AT TIME ZONE 'UTC')::date;       -- jour d'émission
  v_fin  date := v_jour - 1;                              -- dernier jour dont les observations sont complètes
  v_n integer; v_pm numeric; v_fo numeric; v_z numeric; v_delta numeric := 0; v_app boolean := false; v_pas numeric; i integer; n integer;
BEGIN
  -- a) archive des prévisions émises aujourd'hui (la dernière émission du jour remplace les précédentes)
  INSERT INTO dwh.f_prevision_idf (date_cible_key, zone_key, date_emission, echeance_j, origine, tmax_c, humidite_min_pct, vent_max_kmh,
                                   probabilite_feu, classe_danger, facteur_principal, probabilite_corrigee)
  SELECT m.date_key, m.zone_key, v_jour, dd.date_jour - v_jour, 'OPERATIONNELLE', m.tmax_c, m.humidite_min_pct, m.vent_max_kmh,
         m.probabilite_feu, m.classe_danger, m.facteur_principal, m.probabilite_feu
  FROM dwh.f_meteo_jour m JOIN dwh.d_date dd ON dd.date_key = m.date_key
  WHERE dd.date_jour BETWEEN v_jour AND v_jour + 16 AND m.probabilite_feu IS NOT NULL
  ON CONFLICT (zone_key, date_cible_key, date_emission) DO UPDATE SET
      origine = 'OPERATIONNELLE', tmax_c = EXCLUDED.tmax_c, humidite_min_pct = EXCLUDED.humidite_min_pct, vent_max_kmh = EXCLUDED.vent_max_kmh,
      probabilite_feu = EXCLUDED.probabilite_feu, classe_danger = EXCLUDED.classe_danger, facteur_principal = EXCLUDED.facteur_principal,
      probabilite_corrigee = EXCLUDED.probabilite_feu, correction_logit = 0, enregistre_le = now();

  -- b) biais des prévisions à J+1 arrivées à échéance dans la fenêtre
  CREATE TEMP TABLE IF NOT EXISTS tmp_verif (date_cible date, p numeric, y integer) ON COMMIT DROP;
  TRUNCATE tmp_verif;
  INSERT INTO tmp_verif
  SELECT j.date_jour, least(greatest(f.probabilite_feu, 0.0001), 0.9999), j.jour_avec_feu::int
  FROM dwh.f_prevision_idf f
  JOIN dwh.d_zone z ON z.zone_key = f.zone_key
  JOIN dwh.d_date dd ON dd.date_key = f.date_cible_key
  JOIN dwh.v_jour_zone j ON j.date_jour = dd.date_jour AND j.zone_code = z.zone_code
  WHERE f.echeance_j = 1 AND dd.date_jour <= v_fin AND dd.date_jour > v_fin - p_fenetre;
  SELECT count(*), avg(p), avg(y) INTO v_n, v_pm, v_fo FROM tmp_verif;
  IF v_n >= 300 THEN
    SELECT sum(e) / NULLIF(sqrt(sum(e * e)), 0) INTO v_z FROM (SELECT sum(y - p) AS e FROM tmp_verif GROUP BY date_cible) b;
    FOR i IN 1..30 LOOP        -- décalage du logit qui annule le biais (maximum de vraisemblance à un paramètre)
      SELECT sum(y - q) / greatest(sum(q * (1 - q)), 1e-9) INTO v_pas
      FROM (SELECT y, 1 / (1 + exp(-(ln(p / (1 - p)) + v_delta))) AS q FROM tmp_verif) t;
      v_delta := v_delta + v_pas;
    END LOOP;
    v_app := abs(coalesce(v_z, 0)) >= p_seuil_z;
  END IF;
  INSERT INTO dwh.f_garde_fou (date_calcul, fenetre_debut, fenetre_fin, nb_previsions, probabilite_moy, frequence_obs, biais, z_biais, correction_logit, appliquee)
  VALUES (v_jour, v_fin - p_fenetre + 1, v_fin, v_n, v_pm, v_fo, v_pm - v_fo, v_z, v_delta, v_app)
  ON CONFLICT (date_calcul) DO UPDATE SET fenetre_debut = EXCLUDED.fenetre_debut, fenetre_fin = EXCLUDED.fenetre_fin,
      nb_previsions = EXCLUDED.nb_previsions, probabilite_moy = EXCLUDED.probabilite_moy, frequence_obs = EXCLUDED.frequence_obs,
      biais = EXCLUDED.biais, z_biais = EXCLUDED.z_biais, correction_logit = EXCLUDED.correction_logit, appliquee = EXCLUDED.appliquee, calcule_le = now();

  -- c) la correction n'est appliquée aux prévisions du jour que si le biais est significatif
  IF v_app THEN
    UPDATE dwh.f_prevision_idf SET correction_logit = v_delta,
           probabilite_corrigee = round((1 / (1 + exp(-(ln(least(greatest(probabilite_feu, 0.0001), 0.9999) / (1 - least(greatest(probabilite_feu, 0.0001), 0.9999))) + v_delta))))::numeric, 4)
    WHERE date_emission = v_jour;
  END IF;
  SELECT count(*) INTO n FROM dwh.f_prevision_idf WHERE date_emission = v_jour;
  RETURN n;
END $$;

-- Chargement de l'historique reconstitué (une fois, par etl/charger_previsions_reconstituees.py)
CREATE OR REPLACE FUNCTION dwh.fn_charger_previsions_reconstituees() RETURNS integer LANGUAGE plpgsql AS $$
DECLARE n integer;
BEGIN
  INSERT INTO dwh.f_prevision_idf (date_cible_key, zone_key, date_emission, echeance_j, origine, tmax_c, humidite_min_pct, vent_max_kmh,
                                   probabilite_feu, classe_danger, probabilite_corrigee)
  SELECT dd.date_key, z.zone_key, b.date_emission::date, b.echeance_j::smallint, 'RECONSTITUEE', b.tmax_c::numeric, b.humidite_min_pct::numeric,
         b.vent_max_kmh::numeric, b.probabilite_feu::numeric, dwh.fn_classe_danger(b.probabilite_feu::numeric), b.probabilite_feu::numeric
  FROM stg.prevision_idf_brut b
  JOIN dwh.d_zone z ON z.zone_code = trim(b.zone_code)
  JOIN dwh.d_date dd ON dd.date_jour = b.date_cible::date
  ON CONFLICT (zone_key, date_cible_key, date_emission) DO UPDATE SET
      tmax_c = EXCLUDED.tmax_c, humidite_min_pct = EXCLUDED.humidite_min_pct, vent_max_kmh = EXCLUDED.vent_max_kmh,
      probabilite_feu = EXCLUDED.probabilite_feu, classe_danger = EXCLUDED.classe_danger, probabilite_corrigee = EXCLUDED.probabilite_feu
  WHERE dwh.f_prevision_idf.origine = 'RECONSTITUEE';
  GET DIAGNOSTICS n = ROW_COUNT;
  TRUNCATE stg.prevision_idf_brut;
  RETURN n;
END $$;

-- ============ 6. Vues de vérification ============
-- Référence : fréquence observée par zone et par mois sur la période d'apprentissage de l'indice (2024-2025)
CREATE OR REPLACE VIEW dwh.v_climatologie_feu AS
SELECT zone_code, mois, round(avg(jour_avec_feu::int), 4) AS frequence_feu, count(*) AS nb_jours
FROM dwh.v_jour_zone WHERE annee IN (2024, 2025) AND statut_meteo <> 'PREVISION'
GROUP BY zone_code, mois;

-- Une ligne par prévision arrivée à échéance : annonce contre observation
CREATE OR REPLACE VIEW dwh.v_verification_prevision AS
SELECT f.prevision_key, dd.date_jour AS date_cible, dd.annee, dd.mois, z.zone_code, f.date_emission, f.echeance_j, f.origine,
       f.probabilite_feu, f.probabilite_corrigee, f.classe_danger, f.correction_logit,
       j.jour_avec_feu::int AS feu_observe, j.nb_detections, c.frequence_feu AS probabilite_climatologie,
       round(power(f.probabilite_corrigee - j.jour_avec_feu::int, 2), 4) AS erreur_quadratique,
       round(power(c.frequence_feu - j.jour_avec_feu::int, 2), 4) AS erreur_quadratique_climatologie
FROM dwh.f_prevision_idf f
JOIN dwh.d_zone z ON z.zone_key = f.zone_key
JOIN dwh.d_date dd ON dd.date_key = f.date_cible_key
JOIN dwh.v_jour_zone j ON j.date_jour = dd.date_jour AND j.zone_code = z.zone_code
LEFT JOIN dwh.v_climatologie_feu c ON c.zone_code = z.zone_code AND c.mois = dd.mois
WHERE dd.date_jour < (now() AT TIME ZONE 'UTC')::date;

-- Fiabilité par année et par échéance : score de Brier, gain sur la climatologie, biais et AUC (rangs de Mann-Whitney)
CREATE OR REPLACE VIEW dwh.v_fiabilite_echeance AS
WITH r AS (
    SELECT annee, echeance_j, feu_observe, probabilite_corrigee, erreur_quadratique, erreur_quadratique_climatologie,
           rank() OVER w + (count(*) OVER (PARTITION BY annee, echeance_j, probabilite_corrigee) - 1) / 2.0 AS rang
    FROM dwh.v_verification_prevision
    WINDOW w AS (PARTITION BY annee, echeance_j ORDER BY probabilite_corrigee)
)
SELECT annee, echeance_j, count(*) AS nb_previsions, sum(feu_observe) AS nb_jours_feu,
       round(avg(probabilite_corrigee), 4) AS probabilite_annoncee, round(avg(feu_observe), 4) AS frequence_observee,
       round(avg(probabilite_corrigee) - avg(feu_observe), 4) AS biais,
       round(avg(erreur_quadratique), 4) AS brier, round(avg(erreur_quadratique_climatologie), 4) AS brier_climatologie,
       round(1 - avg(erreur_quadratique) / NULLIF(avg(erreur_quadratique_climatologie), 0), 4) AS gain_brier,
       round(((sum(rang) FILTER (WHERE feu_observe = 1) - sum(feu_observe) * (sum(feu_observe) + 1) / 2.0)
              / NULLIF(sum(feu_observe) * (count(*) - sum(feu_observe)), 0))::numeric, 4) AS auc
FROM r GROUP BY annee, echeance_j;

-- Fiabilité par classe de danger : ce que l'indice annonce contre ce qui s'est produit
CREATE OR REPLACE VIEW dwh.v_fiabilite_classe AS
SELECT annee, echeance_j, dwh.fn_classe_danger(probabilite_corrigee) AS classe_danger, count(*) AS nb_previsions,
       round(avg(probabilite_corrigee), 4) AS probabilite_annoncee, round(avg(feu_observe), 4) AS frequence_observee,
       sum(feu_observe) AS nb_jours_feu
FROM dwh.v_verification_prevision
GROUP BY annee, echeance_j, dwh.fn_classe_danger(probabilite_corrigee);

-- Prévisions en vigueur : dernière émission, par zone et par jour cible, avec le rang de la zone ce jour-là
CREATE OR REPLACE VIEW dwh.v_prevision_en_vigueur AS
SELECT dd.date_jour AS date_cible, z.zone_code, f.date_emission, f.echeance_j, f.tmax_c, f.humidite_min_pct, f.vent_max_kmh,
       f.probabilite_feu, f.probabilite_corrigee, dwh.fn_classe_danger(f.probabilite_corrigee) AS classe_danger, f.facteur_principal,
       f.correction_logit, c.frequence_feu AS probabilite_climatologie,
       rank() OVER (PARTITION BY dd.date_jour ORDER BY f.probabilite_corrigee DESC) AS rang_zone
FROM dwh.f_prevision_idf f
JOIN dwh.d_zone z ON z.zone_key = f.zone_key
JOIN dwh.d_date dd ON dd.date_key = f.date_cible_key
LEFT JOIN dwh.v_climatologie_feu c ON c.zone_code = z.zone_code AND c.mois = dd.mois
WHERE f.date_emission = (SELECT max(date_emission) FROM dwh.f_prevision_idf);

CREATE OR REPLACE VIEW dwh.v_garde_fou AS
SELECT date_calcul, fenetre_debut, fenetre_fin, nb_previsions, probabilite_moy, frequence_obs, biais, z_biais, correction_logit, appliquee,
       CASE WHEN nb_previsions < 300 THEN 'historique insuffisant' WHEN appliquee THEN 'correction appliquée' ELSE 'indice fiable, aucune correction' END AS etat
FROM dwh.f_garde_fou;

-- ============ 7. Vue de décision lue par Power BI ============
-- Une ligne par zone et par jour : météo, indice, normale saisonnière et, pour les jours à venir, la prévision en vigueur
CREATE OR REPLACE VIEW dwh.v_danger_jour AS
SELECT j.date_jour, j.annee, j.mois, j.zone_code, j.statut_meteo, j.tmax_c, j.humidite_min_pct, j.pluie_mm, j.vent_max_kmh, j.vent_secteur,
       j.score_vigilance, j.vpd_hpa, j.indice_hdw, j.jours_secs_consecutifs, j.probabilite_feu, j.classe_danger, j.facteur_principal,
       j.nb_detections, j.frp_total_mw, j.jour_avec_feu,
       c.frequence_feu AS probabilite_climatologie,
       coalesce(p.probabilite_corrigee, j.probabilite_feu) AS probabilite_decision,
       dwh.fn_classe_danger(coalesce(p.probabilite_corrigee, j.probabilite_feu)) AS classe_decision,
       p.echeance_j, p.rang_zone
FROM dwh.v_jour_zone j
LEFT JOIN dwh.v_climatologie_feu c ON c.zone_code = j.zone_code AND c.mois = j.mois
LEFT JOIN dwh.v_prevision_en_vigueur p ON p.date_cible = j.date_jour AND p.zone_code = j.zone_code;
