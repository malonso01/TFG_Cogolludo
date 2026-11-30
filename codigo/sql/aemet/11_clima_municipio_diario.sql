-- Clima diario de cada pueblo = media ponderada por distancia (1/km) de sus 3 estaciones.
--  * Para cada dia solo cuentan las estaciones que tienen dato ese dia (los nulos no pesan).
--  * Si ninguna estacion tiene dato ese dia, el valor queda en NULL.
--  * distancia minima 1 km para evitar dividir por ~0 si una estacion esta en el propio pueblo.
--  * n_est_* dice con cuantas estaciones se ha calculado cada valor (calidad del dato).
DROP TABLE IF EXISTS clima_municipio_diario;

CREATE TABLE clima_municipio_diario AS
WITH dias AS (
    SELECT generate_series('2022-01-01'::date, '2025-12-31'::date, '1 day')::date AS fecha
),
pueblos AS (
    SELECT DISTINCT codigo_ine, municipio FROM municipio_estacion
)
SELECT p.codigo_ine,
       p.municipio,
       d.fecha,
       ROUND(
           SUM(c.tmed / GREATEST(me.distancia_km, 1))
           / NULLIF(SUM(1.0 / GREATEST(me.distancia_km, 1)) FILTER (WHERE c.tmed IS NOT NULL), 0)
       , 1) AS tmed,
       ROUND(
           SUM(c.prec / GREATEST(me.distancia_km, 1))
           / NULLIF(SUM(1.0 / GREATEST(me.distancia_km, 1)) FILTER (WHERE c.prec IS NOT NULL), 0)
       , 1) AS prec,
       COUNT(c.tmed) AS n_est_tmed,
       COUNT(c.prec) AS n_est_prec
FROM pueblos p
CROSS JOIN dias d
LEFT JOIN municipio_estacion me ON me.codigo_ine = p.codigo_ine
LEFT JOIN clima_diario_limpio c ON c.indicativo = me.indicativo AND c.fecha = d.fecha
GROUP BY p.codigo_ine, p.municipio, d.fecha;

ALTER TABLE clima_municipio_diario ADD PRIMARY KEY (codigo_ine, fecha);

-- Comprobacion: esperado 23 pueblos x 1461 dias = 33.603 filas
SELECT COUNT(*)                                    AS filas,
       COUNT(DISTINCT codigo_ine)                  AS pueblos,
       COUNT(*) FILTER (WHERE prec IS NULL)        AS dias_sin_lluvia_dato,
       COUNT(*) FILTER (WHERE tmed IS NULL)        AS dias_sin_tmed_dato,
       ROUND(AVG(n_est_prec), 2)                   AS estaciones_medias_por_dia
FROM clima_municipio_diario;
