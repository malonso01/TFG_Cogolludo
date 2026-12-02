-- Indicador de afluencia turistica por carretera (estacion permanente GU-12f, CM-1001)
-- ratio_finde: IMD fin de semana / IMD laborables (>1 = mas trafico en finde = trafico de ocio)
CREATE OR REPLACE VIEW v_trafico_ocio AS
SELECT estacion, anio, periodo,
  MAX(imd) FILTER (WHERE tipo_dia='Laborables') AS imd_laborables,
  MAX(imd) FILTER (WHERE tipo_dia='Sabados')    AS imd_sabados,
  MAX(imd) FILTER (WHERE tipo_dia='Domingos')   AS imd_domingos,
  ROUND((MAX(imd) FILTER (WHERE tipo_dia='Sabados') + MAX(imd) FILTER (WHERE tipo_dia='Domingos'))::numeric
        / 2 / NULLIF(MAX(imd) FILTER (WHERE tipo_dia='Laborables'),0), 2) AS ratio_finde
FROM raw_trafico GROUP BY estacion, anio, periodo;
