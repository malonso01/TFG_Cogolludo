-- Altitud/superficie (Wikidata) y demografia 2024 (INE 30832) -> tablas raw_*
-- Los CSV usan ';' como separador y '.' como decimal; los vacios entran como NULL.

CREATE TABLE IF NOT EXISTS raw_geografia (
    codigo_ine      CHAR(5),
    municipio       TEXT,
    altitud_m       NUMERIC,
    superficie_km2  NUMERIC
);

CREATE TABLE IF NOT EXISTS raw_demografia (
    codigo_ine                 CHAR(5),
    municipio                  TEXT,
    edad_media                 NUMERIC,
    pct_menor_18               NUMERIC,
    pct_65_mas                 NUMERIC,
    tamano_medio_hogar         NUMERIC,
    pct_hogares_unipersonales  NUMERIC,
    pct_poblacion_espanola     NUMERIC
);

-- Vaciar antes de cargar (ejecutar SOLO estas dos lineas, nunca el script entero despues de cargar):
-- TRUNCATE raw_geografia;
-- TRUNCATE raw_demografia;

-- Carga desde PowerShell con psql (ver instrucciones en el chat):
-- \copy raw_geografia FROM 'C:/Users/malon/TFG_Cogolludo/data/raw/municipio/geografia/municipios_altitud_superficie.csv' WITH (FORMAT csv, HEADER true, DELIMITER ';', ENCODING 'UTF8')
-- \copy raw_demografia FROM 'C:/Users/malon/TFG_Cogolludo/data/raw/municipio/demografia/demografia_2024.csv' WITH (FORMAT csv, HEADER true, DELIMITER ';', ENCODING 'UTF8')

-- Comprobaciones:
-- SELECT COUNT(*), COUNT(altitud_m), COUNT(superficie_km2), COUNT(DISTINCT codigo_ine) FROM raw_geografia;
-- SELECT COUNT(*), COUNT(edad_media), COUNT(pct_65_mas) FROM raw_demografia;
-- SELECT * FROM raw_geografia WHERE codigo_ine = '19092';
-- SELECT * FROM raw_demografia WHERE codigo_ine = '19092';
