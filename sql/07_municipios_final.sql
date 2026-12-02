-- 07_municipios_final: tabla final por municipio y vista para K-Means
-- Entrada: raw_municipios, bic_unificado, raw_renta
-- Salida: municipios_final (1 fila por municipio, sin filtrar) y v_kmeans
-- v_kmeans: todos los municipios hasta 150 km de Madrid, sin filtro de población.
-- A los municipios sin dato de renta del INE se les asigna la renta media de su
-- provincia y se marcan con renta_imputada = true.
-- No se filtra por distancia a Cogolludo: los pueblos compiten por el mismo
-- visitante de Madrid, así que importa la distancia a Madrid, no a Cogolludo.

DROP VIEW IF EXISTS v_kmeans;
DROP TABLE IF EXISTS municipios_final;

CREATE TABLE municipios_final AS
SELECT
    m.codigo_ine,
    m.nombre AS municipio,
    m.provincia,
    m.comunidad_autonoma,
    m.latitud,
    m.longitud,
    m.habitantes,
    m.distancia_madrid_km,
    m.distancia_cogolludo_km,
    COALESCE(b.monumentos, 0) AS num_monumentos,
    COALESCE(b.conjuntos, 0) AS num_conjuntos,
    r.renta_neta_media_persona
FROM raw_municipios m
LEFT JOIN (
    SELECT codigo_ine,
           COUNT(*) FILTER (WHERE tipo = 'Monumento') AS monumentos,
           COUNT(*) FILTER (WHERE tipo = 'Conjunto histórico') AS conjuntos
    FROM bic_unificado
    GROUP BY codigo_ine
) b ON b.codigo_ine = m.codigo_ine
LEFT JOIN raw_renta r ON r.codigo_ine = m.codigo_ine;

ALTER TABLE municipios_final ADD PRIMARY KEY (codigo_ine);

CREATE VIEW v_kmeans AS
SELECT
    codigo_ine,
    municipio,
    provincia,
    comunidad_autonoma,
    latitud,
    longitud,
    habitantes,
    distancia_madrid_km,
    distancia_cogolludo_km,
    num_monumentos,
    num_conjuntos,
    COALESCE(renta_neta_media_persona,
             ROUND(AVG(renta_neta_media_persona) OVER (PARTITION BY provincia))::bigint) AS renta_neta_media_persona,
    (renta_neta_media_persona IS NULL) AS renta_imputada
FROM municipios_final
WHERE distancia_madrid_km <= 150;

SELECT municipio, provincia, habitantes, renta_neta_media_persona
FROM v_kmeans
WHERE renta_imputada
ORDER BY provincia;