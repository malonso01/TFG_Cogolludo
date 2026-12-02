"""Carga en PostgreSQL (tfg_cogolludo) todos los CSV nuevos y crea las vistas.

Uso (desde la raiz del proyecto, con la contrasena en una variable de entorno):
    $env:PGPASSWORD="..."        # PowerShell; no la escribas en ningun archivo
    python codigo\\python\\municipio\\cargar_todo.py

Tablas que crea (se reemplazan si ya existen):
  raw_paro_completo          paro mensual con oct-nov 2025 imputados (columna imputado)
  raw_presupuesto_eco        presupuesto por cuenta economica 2015-2024 (solo datos reales)
  raw_presupuesto_fun        gasto por programa 2015-2024 (solo datos reales)
  raw_presupuesto_cap        capitulos 2015-2024 con huecos imputados (columna imputado)
  raw_dirce                  empresas por municipio (INE DIRCE)
  raw_trafico                IMD CM-1001 (Cogolludo) 2023-2024
  raw_osm_oferta             oferta turistica/servicios de OpenStreetMap
  raw_resenas_sitios         sitios de Google Places (en_municipio = True si es del pueblo)
  raw_resenas_textos         texto, nota y fecha de cada resena (sin nombre del autor)
Vista v_resenas_municipio. Para cargar solo las resenas:  python cargar_todo.py resenas
Vistas: 18_trafico.sql, 19_presupuesto.sql y v_presupuesto_cap_completo.
No toca raw_paro ni las tablas anteriores. Si un CSV no existe, lo salta y lo avisa.
"""
import os
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

URL = os.environ.get("TFG_DB_URL") or (
    f"postgresql+psycopg2://postgres:{os.environ.get('PGPASSWORD', '')}@localhost:5432/tfg_cogolludo")
eng = create_engine(URL)

M = Path("data/processed/municipio")
R = Path("data/raw")
# (tabla, csv, columnas texto, clave primaria)
TABLAS = [
    ("raw_paro_completo", M / "paro_mensual_completo.csv", ["codigo_ine"], ["codigo_ine", "anio", "mes"]),
    ("raw_presupuesto_eco", M / "presupuesto_economica.csv", ["codigo_ine", "cuenta"], ["codigo_ine", "anio", "tipo", "cuenta"]),
    ("raw_presupuesto_fun", M / "presupuesto_funcional.csv", ["codigo_ine", "programa"], ["codigo_ine", "anio", "programa"]),
    ("raw_presupuesto_cap", M / "presupuesto_capitulos_completo.csv", ["codigo_ine", "cuenta"], ["codigo_ine", "anio", "tipo", "cuenta"]),
    ("raw_dirce", R / "municipio/empresas/dirce_municipio.csv", ["codigo_ine"], ["codigo_ine", "grupo", "anio"]),
    ("raw_trafico", R / "trafico/trafico_imd.csv", [], ["estacion", "anio", "periodo", "tipo_dia"]),
    ("raw_osm_oferta", R / "municipio/osm/osm_oferta.csv", ["codigo_ine"], ["codigo_ine", "categoria"]),
    ("raw_resenas_sitios", R / "resenas/resenas_sitios.csv", ["codigo_ine"], ["id_sitio"]),
    ("raw_resenas_textos", R / "resenas/resenas_textos.csv", ["codigo_ine"], ["id"]),
]
SOLO = sys.argv[1:]  # opcional: python cargar_todo.py resenas   -> solo las tablas cuyo nombre lo contenga

VISTA_CAP = """
CREATE OR REPLACE VIEW v_presupuesto_cap_completo AS
SELECT codigo_ine, anio,
  SUM(reconocido) FILTER (WHERE tipo='G') AS gasto_total,
  SUM(reconocido) FILTER (WHERE tipo='I') AS ingreso_total,
  SUM(reconocido) FILTER (WHERE tipo='G' AND cuenta='6') AS gasto_inversiones,
  BOOL_OR(imputado) AS imputado
FROM raw_presupuesto_cap GROUP BY codigo_ine, anio;
"""

VISTA_RESENAS = """
CREATE OR REPLACE VIEW v_resenas_municipio AS
SELECT codigo_ine,
  COUNT(*) AS sitios,
  SUM(n_resenas) AS resenas_google,
  ROUND(AVG(valoracion)::numeric, 2) AS valoracion_media,
  ROUND((SUM(valoracion * n_resenas) / NULLIF(SUM(n_resenas), 0))::numeric, 2) AS valoracion_ponderada
FROM raw_resenas_sitios
WHERE en_municipio AND valoracion IS NOT NULL
GROUP BY codigo_ine;
"""

for tabla, csv, texto, pk in TABLAS:
    if SOLO and not any(n in tabla for n in SOLO):
        continue
    if not csv.exists():
        print(f"SALTO {tabla}: no existe {csv}")
        continue
    df = pd.read_csv(csv, sep=";", dtype={c: str for c in texto}, encoding="utf-8-sig")
    if "codigo_ine" in df:
        df["codigo_ine"] = df["codigo_ine"].str.zfill(5)
    if tabla == "raw_resenas_textos":
        df.insert(0, "id", range(1, len(df) + 1))  # los textos no tienen clave natural
    # PostgreSQL admite 65.535 parametros por sentencia: filas por bloque = 30000 // columnas
    df.to_sql(tabla, eng, if_exists="replace", index=False, chunksize=max(100, 30000 // len(df.columns)), method="multi")
    try:
        with eng.begin() as c:
            c.execute(text(f'ALTER TABLE {tabla} ADD PRIMARY KEY ({", ".join(pk)})'))
    except Exception as e:
        print(f"  aviso: {tabla} sin clave primaria ({str(e).splitlines()[0][:90]})")
    print(f"OK {tabla}: {len(df)} filas", flush=True)

if SOLO and not any(n in "vistas" for n in SOLO) and "resenas" not in " ".join(SOLO):
    sys.exit(0)
if "resenas" in " ".join(SOLO) or not SOLO:
    try:
        with eng.begin() as c:
            c.exec_driver_sql(VISTA_RESENAS)
        print("OK vista v_resenas_municipio")
    except Exception as e:
        print("FALLO v_resenas_municipio ->", str(e).splitlines()[0][:150])
if SOLO:
    sys.exit(0)

for sql in ["codigo/sql/municipio/18_trafico.sql", "codigo/sql/municipio/19_presupuesto.sql"]:
    f = Path(sql)
    if f.exists():
        try:
            with eng.begin() as c:
                c.exec_driver_sql(f.read_text(encoding="utf-8"))
            print("OK vistas", sql)
        except Exception as e:
            print("FALLO", sql, "->", str(e).splitlines()[0][:150])
try:
    with eng.begin() as c:
        c.exec_driver_sql(VISTA_CAP)
    print("OK vista v_presupuesto_cap_completo")
except Exception as e:
    print("FALLO v_presupuesto_cap_completo ->", str(e).splitlines()[0][:150])
