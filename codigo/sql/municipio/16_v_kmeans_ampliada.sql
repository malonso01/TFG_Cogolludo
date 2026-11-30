-- 16_v_kmeans_ampliada: v_kmeans + padron (2015 y 2025), geografia y demografia 2024
-- Entrada: v_kmeans, raw_padron, raw_geografia, raw_demografia
-- Salida: v_kmeans_ampliada (mismas filas que v_kmeans, columnas nuevas)
-- No modifica v_kmeans ni v_comparables. LEFT JOIN: si un municipio no tiene dato,
-- la columna queda NULL (no se imputa nada aqui; se decide despues en el notebook).

DROP VIEW IF EXISTS v_kmeans_ampliada;

CREATE VIEW v_kmeans_ampliada AS
SELECT
    k.*,
    p25.poblacion AS pob_2025,
    p15.poblacion AS pob_2015,
    ROUND(100.0 * (p25.poblacion - p15.poblacion) / NULLIF(p15.poblacion, 0), 1)
        AS var_pob_2015_2025_pct,
    g.altitud_m,
    g.superficie_km2,
    ROUND(p25.poblacion / NULLIF(g.superficie_km2, 0), 1) AS densidad_hab_km2,
    d.edad_media,
    d.pct_menor_18,
    d.pct_65_mas,
    d.tamano_medio_hogar,
    d.pct_hogares_unipersonales,
    d.pct_poblacion_espanola
FROM v_kmeans k
LEFT JOIN raw_padron p25 ON p25.codigo_ine = k.codigo_ine AND p25.anio = 2025
LEFT JOIN raw_padron p15 ON p15.codigo_ine = k.codigo_ine AND p15.anio = 2015
LEFT JOIN raw_geografia g ON g.codigo_ine = k.codigo_ine
LEFT JOIN raw_demografia d ON d.codigo_ine = k.codigo_ine;

-- Comprobacion 1: cuantos municipios de los 1.421 se quedan sin cada dato
-- SELECT COUNT(*) AS total,
--        COUNT(*) - COUNT(pob_2025)       AS sin_pob_2025,
--        COUNT(*) - COUNT(altitud_m)      AS sin_altitud,
--        COUNT(*) - COUNT(superficie_km2) AS sin_superficie,
--        COUNT(*) - COUNT(edad_media)     AS sin_edad
-- FROM v_kmeans_ampliada;

-- Comprobacion 2: Cogolludo
-- SELECT municipio, pob_2025, var_pob_2015_2025_pct, altitud_m, superficie_km2,
--        densidad_hab_km2, edad_media, pct_65_mas
-- FROM v_kmeans_ampliada WHERE codigo_ine = '19092';

-- Comprobacion 3: los 23 comparables, por si alguno tiene huecos
-- SELECT a.municipio, a.pob_2025, a.altitud_m, a.superficie_km2, a.edad_media
-- FROM v_kmeans_ampliada a JOIN v_comparables c ON c.codigo_ine = a.codigo_ine
-- WHERE a.pob_2025 IS NULL OR a.altitud_m IS NULL OR a.superficie_km2 IS NULL OR a.edad_media IS NULL;
