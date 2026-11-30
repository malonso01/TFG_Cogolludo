-- Pueblos cuyo clima no es fiable para modelar, con el motivo (se mantienen en la base de datos)
DROP VIEW IF EXISTS v_clima_municipio_mensual_fiable;
DROP TABLE IF EXISTS clima_excluidos;

CREATE TABLE clima_excluidos AS
SELECT DISTINCT codigo_ine,
       municipio,
       'Estacion 3319D (Puerto del Pico, 1285 m) con gran desnivel respecto al pueblo; lluvia sobreestimada' AS motivo
FROM municipio_estacion
WHERE municipio = 'Mombeltrán';

-- Clima mensual solo de los pueblos fiables (para usar en los modelos)
CREATE VIEW v_clima_municipio_mensual_fiable AS
SELECT m.*
FROM clima_municipio_mensual m
WHERE m.codigo_ine NOT IN (SELECT codigo_ine FROM clima_excluidos);

-- Comprobacion: debe salir 1 pueblo excluido y 22 pueblos en la vista
SELECT (SELECT COUNT(*) FROM clima_excluidos) AS excluidos,
       (SELECT COUNT(DISTINCT codigo_ine) FROM v_clima_municipio_mensual_fiable) AS pueblos_fiables;