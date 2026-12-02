-- Sección 3: BICs de Madrid con municipio (por nombre, con equivalencias)
-- Entrada: raw_bic_madrid_2026, equivalencias_municipios, raw_municipios_ccaa, raw_municipios
-- Salida: bic_madrid_mun

DROP TABLE IF EXISTS bic_madrid_mun;

CREATE TABLE bic_madrid_mun AS
SELECT
    x.denominacion,
    x.categoria,
    x.proteccion,
    x.situacion,
    x.codigo_ine,
    mu.nombre AS municipio
FROM (
    SELECT
        b.denominacion,
        b.categoria,
        b.proteccion,
        b.situacion,
        COALESCE(e.codigo_ine, m.codigo_ine) AS codigo_ine
    FROM raw_bic_madrid_2026 b
    LEFT JOIN equivalencias_municipios e
           ON b.municipio = e.nombre_fuente
    LEFT JOIN raw_municipios_ccaa m
           ON LOWER(UNACCENT(TRIM(b.municipio))) = LOWER(UNACCENT(TRIM(m.nombre)))
          AND m.codigo_ine LIKE '28%'
) x
JOIN raw_municipios mu ON mu.codigo_ine = x.codigo_ine;