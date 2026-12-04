-- Test de fumée : insère des lignes fictives dans une transaction ANNULÉE (rien n'est conservé)
-- À lancer sur une base vide (scripts 01 à 03 exécutés).
BEGIN;
INSERT INTO ops.lot (job, flux, fichier_source) VALUES ('TEST','ARCHIVE_SP','test.csv'), ('TEST','METEO_ARCHIVE','test_meteo.csv');

INSERT INTO dwh.f_detection (detection_nk,date_key,heure_key,zone_key,satellite_key,observation_utc,latitude,longitude,
  bright_ti4_k,bright_ti5_k,frp_mw,scan_km,track_km,confiance_code,confiance_brute,type_point,jour_nuit,lot_id)
SELECT 'N|20250815T0130|36.62000|8.70000', 20250815, 1, z.zone_key, 1, '2025-08-15 01:30+00', 36.62, 8.70,
       367.0, 300.0, 12.5, .4, .4, 'n','n', 0, 'N', (SELECT min(lot_id) FROM ops.lot)
FROM dwh.fn_zone_proche(36.62, 8.70) z;
INSERT INTO dwh.f_detection (detection_nk,date_key,heure_key,zone_key,satellite_key,observation_utc,latitude,longitude,
  bright_ti4_k,frp_mw,confiance_code,confiance_brute,type_point,jour_nuit,lot_id)
VALUES ('N|20250815T1210|36.50000|10.03000', 20250815, 12, 2, 1, '2025-08-15 12:10+00', 36.5, 10.03, 340, 5, 'n','n', 2, 'D',
        (SELECT min(lot_id) FROM ops.lot));
INSERT INTO dwh.f_meteo_jour (date_key,zone_key,tmax_c,tmin_c,humidite_moy_pct,humidite_min_pct,pluie_mm,vent_max_kmh,
  direction_dominante_deg,statut_meteo,modele_meteo,nb_variables_valides,lot_id)
SELECT 20250815, zone_key, 38.2, 24.0, 40, 22, 0.0, 33.5, 0, 'REANALYSE', 'era5', 7, (SELECT max(lot_id) FROM ops.lot) FROM dwh.d_zone;

-- Contrôles attendus
SELECT 'fn_zone_proche(36.62, 8.70) : N1 = zone_key 1' AS test, zone_key, distance_km FROM dwh.fn_zone_proche(36.62, 8.70);
SELECT 'score vigilance (attendu 4)' AS test, score_vigilance, vent_secteur FROM dwh.v_meteo_vigilance LIMIT 1;
SELECT 'v_jour_zone N1 (attendu 1 détection retenue)' AS test, zone_code, nb_detections, frp_total_mw FROM dwh.v_jour_zone WHERE zone_code='N1';
SELECT 'v_detection_retenue (attendu 1 : le type 2 est écarté)' AS test, count(*) FROM dwh.v_detection_retenue;
SELECT 'v_qualite_detection' AS test, type_libelle, nb_detections, part_pct FROM dwh.v_qualite_detection ORDER BY 3 DESC;
-- Contraintes : chacune de ces insertions doit échouer
SAVEPOINT a; INSERT INTO dwh.f_meteo_jour (date_key,zone_key,tmax_c,tmin_c,humidite_moy_pct,humidite_min_pct,pluie_mm,vent_max_kmh,direction_dominante_deg,statut_meteo,modele_meteo,nb_variables_valides,lot_id)
 VALUES (20250816,1,30,20,50,130,0,10,360,'REANALYSE','era5',7,1);  -- humidité 130 % et direction 360
ROLLBACK TO a;
SAVEPOINT b; INSERT INTO dwh.f_detection (detection_nk,date_key,heure_key,zone_key,satellite_key,observation_utc,latitude,longitude,confiance_code,confiance_brute,type_point,jour_nuit,lot_id)
 VALUES ('N|20250815T0130|36.62000|8.70000',20250815,1,1,1,'2025-08-15 01:30+00',36.62,8.70,'n','n',0,'N',1);  -- clé naturelle déjà présente
ROLLBACK TO b;
ROLLBACK;
