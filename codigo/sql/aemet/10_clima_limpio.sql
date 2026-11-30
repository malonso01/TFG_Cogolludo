-- Limpieza del clima diario: texto -> tipos correctos
--  * fecha: texto -> date
--  * tmed, tmin, tmax, prec: coma decimal -> punto, texto -> numeric
--  * prec = 'Ip' (inapreciable, < 0,1 mm): se toma como 0
--  * los nulos se mantienen como NULL (no se inventan datos)
DROP TABLE IF EXISTS clima_diario_limpio;

CREATE TABLE clima_diario_limpio AS
SELECT indicativo,
       fecha::date AS fecha,
       REPLACE(tmed, ',', '.')::numeric AS tmed,
       CASE WHEN prec = 'Ip' THEN 0
            ELSE REPLACE(prec, ',', '.')::numeric END AS prec,
       REPLACE(tmin, ',', '.')::numeric AS tmin,
       REPLACE(tmax, ',', '.')::numeric AS tmax
FROM raw_clima;

ALTER TABLE clima_diario_limpio ADD PRIMARY KEY (indicativo, fecha);

-- Comprobacion: filas, estaciones y nulos por variable
SELECT COUNT(*)                              AS filas,
       COUNT(DISTINCT indicativo)            AS estaciones,
       MIN(fecha)                            AS desde,
       MAX(fecha)                            AS hasta,
       COUNT(*) FILTER (WHERE tmed IS NULL)  AS tmed_nulos,
       COUNT(*) FILTER (WHERE prec IS NULL)  AS prec_nulos,
       MAX(prec)                             AS prec_maxima
FROM clima_diario_limpio;
