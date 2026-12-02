-- 3 estaciones AEMET mas cercanas a cada pueblo objetivo (comparables + Cogolludo)
DROP TABLE IF EXISTS municipio_estacion;

CREATE TABLE municipio_estacion AS
WITH objetivo AS (
    SELECT codigo_ine, municipio, latitud, longitud FROM v_comparables
    UNION
    SELECT codigo_ine, municipio, latitud, longitud
    FROM municipios_final WHERE municipio = 'Cogolludo'
)
SELECT o.codigo_ine,
       o.municipio,
       e.indicativo,
       e.nombre AS estacion,
       e.provincia AS provincia_estacion,
       e.altitud,
       ROUND(e.dist_km::numeric, 1) AS distancia_km,
       e.orden
FROM objetivo o
CROSS JOIN LATERAL (
    SELECT indicativo, nombre, provincia, altitud,
           6371 * 2 * ASIN(SQRT(
               POWER(SIN(RADIANS(es.latitud - o.latitud) / 2), 2) +
               COS(RADIANS(o.latitud)) * COS(RADIANS(es.latitud)) *
               POWER(SIN(RADIANS(es.longitud - o.longitud) / 2), 2)
           )) AS dist_km,
           ROW_NUMBER() OVER (ORDER BY
               6371 * 2 * ASIN(SQRT(
                   POWER(SIN(RADIANS(es.latitud - o.latitud) / 2), 2) +
                   COS(RADIANS(o.latitud)) * COS(RADIANS(es.latitud)) *
                   POWER(SIN(RADIANS(es.longitud - o.longitud) / 2), 2)
               ))) AS orden
    FROM raw_estaciones es
    ORDER BY dist_km
    LIMIT 3
) e;

SELECT * FROM municipio_estacion
WHERE municipio = 'Cogolludo' ORDER BY orden;
