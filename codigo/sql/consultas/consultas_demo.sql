-- =====================================================================
-- TFG Cogolludo - Consultas de ejemplo (base de datos tfg_cogolludo)
-- Sirven para ver de un vistazo que hay en cada tabla. Solo lectura (SELECT).
-- Cogolludo = codigo_ine '19092'. Sepulveda = '40195'. Belmonte = '16033'.
-- =====================================================================

-- 1) Ficha de Cogolludo: poblacion, distancia a Madrid, patrimonio y renta
SELECT municipio, provincia, habitantes, distancia_madrid_km,
       num_monumentos, num_conjuntos, renta_neta_media_persona
FROM municipios_final
WHERE codigo_ine = '19092';

-- 2) Cuantos municipios tenemos por comunidad autonoma
SELECT comunidad_autonoma, COUNT(*) AS municipios
FROM municipios_final
GROUP BY comunidad_autonoma
ORDER BY municipios DESC;

-- 3) Pueblos comparables a Cogolludo (500-999 hab y mismo tramo de patrimonio)
SELECT c.municipio, c.provincia, c.habitantes, c.total_bic, c.renta_neta_media_persona
FROM v_comparables c
JOIN v_comparables ref ON ref.codigo_ine = '19092'
WHERE c.tramo_habitantes = ref.tramo_habitantes
  AND c.tramo_bic = ref.tramo_bic
ORDER BY c.habitantes DESC;

-- 4) Despoblacion: los 10 pueblos que mas poblacion pierden entre 2015 y 2025
SELECT municipio, provincia, pob_2015, pob_2025, var_pob_2015_2025_pct
FROM v_kmeans_ampliada
WHERE pob_2015 > 300
ORDER BY var_pob_2015_2025_pct ASC
LIMIT 10;

-- 5) Cogolludo frente a la media de pueblos de su tamano: envejecimiento
SELECT 'Cogolludo' AS grupo, edad_media, pct_65_mas, pct_menor_18
FROM v_kmeans_ampliada WHERE codigo_ine = '19092'
UNION ALL
SELECT 'Media pueblos 500-999 hab', ROUND(AVG(edad_media)::numeric,1),
       ROUND(AVG(pct_65_mas)::numeric,1), ROUND(AVG(pct_menor_18)::numeric,1)
FROM v_kmeans_ampliada WHERE habitantes BETWEEN 500 AND 999;

-- 6) Evolucion de la poblacion de Cogolludo (padron)
SELECT anio, poblacion
FROM raw_padron
WHERE codigo_ine = '19092' AND poblacion IS NOT NULL
ORDER BY anio;

-- 7) Interes turistico (Google Trends) de cada pueblo respecto a Cogolludo
--    (3.28 = Sepulveda genera 3,28 veces mas busquedas que Cogolludo)
SELECT m.municipio, t.interes_relativo_a_cogolludo
FROM raw_trends_relativo t
JOIN municipios_final m USING (codigo_ine)
WHERE t.serie_fiable
ORDER BY t.interes_relativo_a_cogolludo DESC;

-- 8) Serie mensual de interes de Cogolludo (base de SARIMAX/Prophet)
SELECT mes, interes
FROM raw_trends
WHERE codigo_ine = '19092'
ORDER BY mes;

-- 9) Estacionalidad: interes medio por mes del ano en Cogolludo
SELECT EXTRACT(MONTH FROM mes)::int AS mes_del_ano,
       ROUND(AVG(interes)::numeric,1) AS interes_medio
FROM raw_trends
WHERE codigo_ine = '19092' AND NOT mes_incompleto
GROUP BY 1
ORDER BY 1;

-- 10) Paro: Cogolludo en 2022 y 2025
SELECT paro_2022, paro_2025, var_paro_2022_2025_pct, paro_por_100hab_2025
FROM v_paro_municipio
WHERE codigo_ine = '19092';

-- 11) Empresas en Cogolludo por año (DIRCE)
SELECT anio, empresas
FROM raw_dirce
WHERE codigo_ine = '19092' AND grupo = 'Total'
ORDER BY anio;

-- 12) Oferta de Cogolludo segun OpenStreetMap
SELECT categoria, n
FROM raw_osm_oferta
WHERE codigo_ine = '19092'
ORDER BY n DESC;

-- 13) Oferta (OSM) de varios pueblos lado a lado: restaurantes y patrimonio
SELECT municipio,
       SUM(CASE WHEN categoria = 'restaurantes' THEN n END) AS restaurantes,
       SUM(CASE WHEN categoria = 'alojamiento'  THEN n END) AS alojamiento,
       SUM(CASE WHEN categoria = 'patrimonio'   THEN n END) AS patrimonio
FROM raw_osm_oferta
GROUP BY municipio
ORDER BY restaurantes DESC NULLS LAST;

-- 14) Resenas de Google: ranking de pueblos por valoracion ponderada
SELECT m.municipio, r.sitios, r.resenas_google, r.valoracion_media, r.valoracion_ponderada
FROM v_resenas_municipio r
JOIN municipios_final m USING (codigo_ine)
ORDER BY r.valoracion_ponderada DESC;

-- 15) Trafico (IMD) de la carretera de Cogolludo
SELECT tramo, carretera, anio, periodo, tipo_dia, imd, pesados_pct
FROM raw_trafico
WHERE tramo ILIKE '%Cogolludo%'
ORDER BY anio, periodo, tipo_dia;

-- 16) Clima mensual de Cogolludo (solo meses fiables)
SELECT mes, ROUND(tmed_media::numeric,1) AS temp_media, prec_total, dias_lluvia
FROM v_clima_municipio_mensual_fiable
WHERE codigo_ine = '19092'
ORDER BY mes DESC
LIMIT 12;

-- 17) Resumen de calidad: cuantas tablas tiene la base de datos
SELECT table_type, COUNT(*) AS n
FROM information_schema.tables
WHERE table_schema = 'public'
GROUP BY table_type;
