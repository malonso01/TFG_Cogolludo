-- Sección 2: BICs de Castilla y León con municipio
-- Entrada: raw_bic_cyl, raw_municipios_ccaa (lista completa), raw_municipios (zona de estudio)
-- Salida: bic_cyl_mun

DROP TABLE IF EXISTS bic_cyl_mun;

CREATE TABLE bic_cyl_mun AS
SELECT
    b.d_bien_den  AS denominacion,
    b.d_categ_ad  AS categoria,
    m.codigo_ine,
    m.nombre      AS municipio,
    m.dist
FROM raw_bic_cyl b
CROSS JOIN LATERAL (
    SELECT
        mu.codigo_ine,
        mu.nombre,
        SQRT(POWER(b.latitud - mu.latitud, 2) + POWER(b.longitud - mu.longitud, 2)) AS dist
    FROM raw_municipios_ccaa mu
    ORDER BY dist
    LIMIT 1
) m
WHERE m.codigo_ine IN (SELECT codigo_ine FROM raw_municipios);
