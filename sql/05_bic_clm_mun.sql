-- Sección 4: BICs de Castilla-La Mancha con municipio (por nombre y provincia, con equivalencias)
-- Entrada: raw_bic_clm, equivalencias_municipios_clm, raw_municipios_ccaa, raw_municipios
-- Salida: bic_clm_mun

DROP TABLE IF EXISTS bic_clm_mun;

CREATE TABLE bic_clm_mun AS
SELECT
    x.denominacion,
    x.categoria,
    x.figura,
    x.fecha,
    x.codigo_ine,
    mu.nombre AS municipio
FROM (
    SELECT
        b.denominacion,
        b.categoria,
        b.figura,
        b.fecha,
        COALESCE(e.codigo_ine, m.codigo_ine) AS codigo_ine
    FROM (
        SELECT
            provincia,
            denominacion,
            categoria,
            figura,
            fecha,
            regexp_replace(municipio, '\s+[A-ZÁÉÍÓÚÑ][a-záéíóúüñ].*$', '') AS municipio_base
        FROM raw_bic_clm
    ) b
    LEFT JOIN equivalencias_municipios_clm e
           ON b.provincia = e.provincia
          AND b.municipio_base = e.nombre_fuente
    LEFT JOIN raw_municipios_ccaa m
           ON LOWER(UNACCENT(TRIM(b.municipio_base))) = LOWER(UNACCENT(TRIM(m.nombre)))
          AND LOWER(UNACCENT(TRIM(b.provincia)))      = LOWER(UNACCENT(TRIM(m.provincia)))
) x
JOIN raw_municipios mu ON mu.codigo_ine = x.codigo_ine;




