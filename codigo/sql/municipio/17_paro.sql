-- 17_paro: paro y contratos mensuales por municipio (SEPE) -> medias anuales y variacion
-- Entrada: raw_paro (cargar_paro.py), raw_padron
-- (raw_paro guarda los conteos como double precision: por eso el ::numeric)
-- Salida: v_paro_anual (municipio y año) y v_paro_municipio (una fila por municipio)
-- Notas: "<5" y celdas vacias son NULL (no 0). Faltan oct y nov 2025 en todos los municipios.
-- paro_por_100hab = paro medio / habitantes * 100. NO es la tasa de paro oficial
-- (no hay poblacion activa por municipio): sirve para comparar pueblos entre si.

DROP VIEW IF EXISTS v_paro_municipio;
DROP VIEW IF EXISTS v_paro_anual;

CREATE VIEW v_paro_anual AS
SELECT codigo_ine,
       anio,
       COUNT(paro_total)                 AS meses_con_paro,
       ROUND(AVG(paro_total)::numeric, 1)         AS paro_medio,
       ROUND(AVG(contratos_total)::numeric, 1)    AS contratos_medio,
       ROUND(AVG(paro_servicios)::numeric, 1)     AS paro_servicios_medio
FROM raw_paro
GROUP BY codigo_ine, anio;

-- 2022 (ya sin efecto covid) frente a 2025 (10 meses con dato)
CREATE VIEW v_paro_municipio AS
SELECT a22.codigo_ine,
       a22.paro_medio                    AS paro_2022,
       a25.paro_medio                    AS paro_2025,
       ROUND(100.0 * (a25.paro_medio - a22.paro_medio) / NULLIF(a22.paro_medio, 0), 1)
                                         AS var_paro_2022_2025_pct,
       a25.contratos_medio               AS contratos_2025,
       a25.meses_con_paro                AS meses_2025,
       ROUND(100.0 * a25.paro_medio / NULLIF(p.poblacion, 0), 2) AS paro_por_100hab_2025
FROM v_paro_anual a22
JOIN v_paro_anual a25 ON a25.codigo_ine = a22.codigo_ine AND a25.anio = 2025
LEFT JOIN raw_padron p ON p.codigo_ine = a22.codigo_ine AND p.anio = 2025
WHERE a22.anio = 2022;

-- Comprobacion: Cogolludo y comparables
-- SELECT k.municipio, k.cluster_b, m.* FROM v_paro_municipio m ... (ver notebook)
-- SELECT c.municipio, m.paro_2022, m.paro_2025, m.var_paro_2022_2025_pct, m.contratos_2025, m.paro_por_100hab_2025
-- FROM v_comparables c JOIN v_paro_municipio m ON m.codigo_ine = c.codigo_ine
-- UNION ALL SELECT municipio, paro_2022, paro_2025, var_paro_2022_2025_pct, contratos_2025, paro_por_100hab_2025
-- FROM v_paro_municipio m JOIN municipios_final f ON f.codigo_ine = m.codigo_ine WHERE m.codigo_ine = '19092'
-- ORDER BY 6;
