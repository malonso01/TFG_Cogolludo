-- Padron municipal (INE, tabla 29005), solo Sexo = Total, ya limpio por limpiar_padron.py
-- Carga: data/padron_total.csv -> raw_padron

CREATE TABLE IF NOT EXISTS raw_padron (
    codigo_ine  CHAR(5),
    municipio   TEXT,
    anio        INTEGER,
    poblacion   INTEGER
);

TRUNCATE raw_padron;

-- Desde psql (carga en tu PC, sin problemas de permisos):
-- \copy raw_padron FROM 'C:/Users/malon/TFG_Cogolludo/data/padron_total.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
-- Alternativa en pgAdmin: clic derecho en raw_padron > Import/Export Data > Header: on, Delimiter: ,

-- Comprobaciones:
-- SELECT COUNT(*), COUNT(DISTINCT codigo_ine), MIN(anio), MAX(anio) FROM raw_padron;
-- SELECT anio, poblacion FROM raw_padron WHERE municipio ILIKE '%Cogolludo%' ORDER BY anio;
