"""Carga los CSV de presupuestos en PostgreSQL (raw_presupuesto_eco, raw_presupuesto_fun).
Uso: set PGPASSWORD=...  &&  python codigo\\python\\municipio\\cargar_presupuestos.py
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text

D = "data/processed/municipio/"
eco = pd.read_csv(D + "presupuesto_economica.csv", sep=";", dtype={"codigo_ine": str, "cuenta": str})
fun = pd.read_csv(D + "presupuesto_funcional.csv", sep=";", dtype={"codigo_ine": str, "programa": str})
eco["codigo_ine"] = eco["codigo_ine"].str.zfill(5)
fun["codigo_ine"] = fun["codigo_ine"].str.zfill(5)

eng = create_engine(f"postgresql+psycopg2://postgres:{os.environ['PGPASSWORD']}@localhost:5432/tfg_cogolludo")
eco.to_sql("raw_presupuesto_eco", eng, if_exists="replace", index=False)
fun.to_sql("raw_presupuesto_fun", eng, if_exists="replace", index=False)
with eng.begin() as c:
    c.execute(text("ALTER TABLE raw_presupuesto_eco ADD PRIMARY KEY (codigo_ine, anio, tipo, cuenta)"))
    c.execute(text("ALTER TABLE raw_presupuesto_fun ADD PRIMARY KEY (codigo_ine, anio, programa)"))
print(len(eco), "filas eco;", len(fun), "filas fun;", eco.codigo_ine.nunique(), "municipios")
