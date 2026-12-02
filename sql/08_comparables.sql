-- 08_comparables: pueblos con 3 o más BIC, entre 500 y 5.000 habitantes y a 60 km
-- o más de Madrid, segmentados por tramo de población y por tramo de BIC
-- BIC = monumentos + conjuntos históricos (figura BIC)
-- Se excluyen los de menos de 60 km de Madrid (cinturón metropolitano).
-- Entrada: v_kmeans
-- Salida: v_comparables

DROP VIEW IF EXISTS v_comparables;

CREATE VIEW v_comparables AS
SELECT
    codigo_ine,
    municipio,
    provincia,
    comunidad_autonoma,
    habitantes,
    distancia_madrid_km,
    distancia_cogolludo_km,
    num_monumentos,
    num_conjuntos,
    (num_monumentos + num_conjuntos) AS total_bic,
    renta_neta_media_persona,
    renta_imputada,
    CASE
        WHEN habitantes < 1000 THEN '1) 500-999 hab'
        WHEN habitantes < 2500 THEN '2) 1000-2499 hab'
        ELSE                        '3) 2500-5000 hab'
    END AS tramo_habitantes,
    CASE
        WHEN num_monumentos + num_conjuntos >= 5 THEN '3) 5 o más BIC'
        WHEN num_monumentos + num_conjuntos = 4  THEN '2) 4 BIC'
        ELSE                                          '1) 3 BIC'
    END AS tramo_bic
FROM v_kmeans
WHERE habitantes BETWEEN 500 AND 5000
  AND distancia_madrid_km >= 60
  AND num_monumentos + num_conjuntos >= 3;


SELECT
    m.*,
    c.total_bic,
    c.tramo_habitantes,
    c.tramo_bic,
    c.renta_neta_media_persona AS renta_usada,
    c.renta_imputada
FROM v_comparables c
JOIN municipios_final m ON m.codigo_ine = c.codigo_ine
ORDER BY c.tramo_habitantes, c.total_bic DESC, m.habitantes;