-- Clima mensual de cada pueblo (el nivel de las visitas, que seran mensuales).
--  * prec_total = suma de los dias con dato; mirar cobertura_prec (1 = mes completo).
--  * dias_lluvia = dias con >= 1 mm.
DROP TABLE IF EXISTS clima_municipio_mensual;

CREATE TABLE clima_municipio_mensual AS
SELECT codigo_ine,
       municipio,
       DATE_TRUNC('month', fecha)::date                  AS mes,
       ROUND(AVG(tmed), 1)                               AS tmed_media,
       ROUND(SUM(prec), 1)                               AS prec_total,
       COUNT(*) FILTER (WHERE prec >= 1)                 AS dias_lluvia,
       ROUND(COUNT(prec)::numeric / COUNT(*), 2)         AS cobertura_prec
FROM clima_municipio_diario
GROUP BY codigo_ine, municipio, DATE_TRUNC('month', fecha);

ALTER TABLE clima_municipio_mensual ADD PRIMARY KEY (codigo_ine, mes);

-- Comprobacion: esperado 23 pueblos x 48 meses = 1.104 filas
SELECT COUNT(*) AS filas, COUNT(DISTINCT codigo_ine) AS pueblos,
       COUNT(*) FILTER (WHERE cobertura_prec < 0.9) AS meses_con_poca_cobertura
FROM clima_municipio_mensual;

-- Cogolludo, mes a mes
SELECT mes, tmed_media, prec_total, dias_lluvia, cobertura_prec
FROM clima_municipio_mensual
WHERE municipio = 'Cogolludo'
ORDER BY mes;
