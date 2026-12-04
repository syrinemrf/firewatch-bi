-- FireWatch BI - 05 : règles post-chargement du job J4 (à exécuter après J2, dans cet ordre)

-- R9 : une détection de type 9 (non renseigné, flux temps réel) située à moins de 1 km d'une source fixe connue
--      (dwh.v_source_fixe, apprise sur l'historique) est reclassée en type 2 et marquée « inféré ».
--      Distance planaire corrigée de cos(latitude), comme dwh.fn_zone_proche.
UPDATE dwh.f_detection d
SET type_point = 2, type_infere = true
WHERE d.type_point = 9
  AND EXISTS (
      SELECT 1 FROM dwh.v_source_fixe s
      WHERE abs(d.latitude - s.lat) < 0.02 AND abs(d.longitude - s.lon) < 0.02          -- pré-filtre rapide
        AND 111.32 * sqrt(power(d.latitude - s.lat, 2)
                        + power((d.longitude - s.lon) * cos(radians(d.latitude)), 2)) <= 1.0
  );

-- R12 : test point-dans-contour (PostGIS requis ; contour chargé par le job contour, voir 04).
--       Les points hors Tunisie restent dans la table, marqués est_dans_pays = false.
--       À exécuter seulement si dwh.contour_pays contient une ligne.
UPDATE dwh.f_detection d
SET est_dans_pays = ST_Covers((SELECT geom FROM dwh.contour_pays LIMIT 1),
                              ST_SetSRID(ST_MakePoint(d.longitude::float8, d.latitude::float8), 4326));
