-- FireWatch BI - 04 : contour national (étape R12). PostGIS est requis pour cette étape seulement.
-- À exécuter une fois, dans la base firewatch_bi, après avoir installé PostGIS.
CREATE EXTENSION IF NOT EXISTS postgis;

-- Le fichier geoBoundaries entier arrive dans stg (une ligne = un fichier), via Talend (tFileInputRaw)
CREATE TABLE IF NOT EXISTS stg.contour_pays (
    id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    charge_le timestamptz NOT NULL DEFAULT now(),
    geojson   text
);

-- Le contour nettoyé : un seul multipolygone en WGS84 (SRID 4326)
CREATE TABLE IF NOT EXISTS dwh.contour_pays (
    geom      geometry(MultiPolygon, 4326) NOT NULL,
    charge_le timestamptz NOT NULL DEFAULT now()
);
