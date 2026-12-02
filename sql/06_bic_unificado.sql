-- 07_municipios_final: tabla final por municipio y vista para K-Means
-- Criterio: solo figura BIC (se excluyen BIC-AUX y BIP de Madrid)
-- Se conservan dos tipos: 'Monumento' (en CyL incluye castillos) y 'Conjunto histórico'
-- Entrada: bic_cyl_mun, bic_madrid_mun, bic_clm_mun
-- Salida: bic_unificado

DROP TABLE IF EXISTS bic_unificado;

CREATE TABLE bic_unificado AS
SELECT 'CyL' AS ccaa,
       denominacion,
       categoria AS categoria_original,
       CASE WHEN categoria IN ('MONUMENTO', 'CASTILLOS')
            THEN 'Monumento' ELSE 'Conjunto histórico' END AS tipo,
       'BIC' AS figura,
       codigo_ine,
       municipio
FROM bic_cyl_mun
WHERE categoria IN ('MONUMENTO', 'CASTILLOS', 'CONJUNTO HISTÓRICO')

UNION ALL

SELECT 'Madrid',
       denominacion,
       categoria,
       CASE WHEN categoria = 'Monumento'
            THEN 'Monumento' ELSE 'Conjunto histórico' END,
       proteccion,
       codigo_ine,
       municipio
FROM bic_madrid_mun
WHERE categoria IN ('Monumento', 'Conjunto Histórico')
  AND TRIM(proteccion) = 'BIC'

UNION ALL

SELECT 'CLM',
       denominacion,
       categoria,
       CASE WHEN categoria = 'Monumento'
            THEN 'Monumento' ELSE 'Conjunto histórico' END,
       figura,
       codigo_ine,
       municipio
FROM bic_clm_mun
WHERE categoria IN ('Monumento', 'Conjunto Histórico')
  AND TRIM(figura) = 'BIC';




SELECT ccaa, tipo, COUNT(*) AS n
FROM bic_unificado
GROUP BY ccaa, tipo
ORDER BY ccaa, tipo;