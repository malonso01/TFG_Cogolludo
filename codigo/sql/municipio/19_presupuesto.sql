-- Presupuesto municipal por habitante (liquidaciones Hacienda, CONPREL).
-- Capitulos gasto: 1 personal, 2 bienes corrientes, 3 financieros, 4 transf. corrientes, 6 inversiones, 7 transf. capital.
-- Programas turisticos/culturales: 432 turismo, 336 patrimonio, 334 cultura, 433 desarrollo empresarial, 431 comercio.
CREATE OR REPLACE VIEW v_presupuesto_anual AS
SELECT e.codigo_ine, e.anio,
  SUM(e.reconocido) FILTER (WHERE e.tipo='G' AND e.cuenta='1') AS gasto_personal,
  SUM(e.reconocido) FILTER (WHERE e.tipo='G' AND e.cuenta='6') AS gasto_inversiones,
  SUM(e.reconocido) FILTER (WHERE e.tipo='G' AND length(e.cuenta)=1) AS gasto_total,
  SUM(e.reconocido) FILTER (WHERE e.tipo='I' AND length(e.cuenta)=1) AS ingreso_total,
  ROUND((100.0*SUM(e.reconocido) FILTER (WHERE e.tipo='G' AND e.cuenta='6')
        / NULLIF(SUM(e.reconocido) FILTER (WHERE e.tipo='G' AND length(e.cuenta)=1),0))::numeric,1) AS pct_inversion
FROM raw_presupuesto_eco e GROUP BY e.codigo_ine, e.anio;

CREATE OR REPLACE VIEW v_presupuesto_turismo AS
SELECT f.codigo_ine, f.anio,
  SUM(f.gasto_reconocido) FILTER (WHERE f.programa IN ('432','336','334','433','431')) AS gasto_turismo_cultura,
  ROUND((SUM(f.gasto_reconocido) FILTER (WHERE f.programa IN ('432','336','334','433','431')) / NULLIF(p.poblacion,0))::numeric,2) AS eur_hab_turismo_cultura
FROM raw_presupuesto_fun f
LEFT JOIN raw_padron p ON p.codigo_ine=f.codigo_ine AND p.anio=f.anio
GROUP BY f.codigo_ine, f.anio, p.poblacion;
