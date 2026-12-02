"""Carga data/raw/trafico/trafico_imd.csv en PostgreSQL (tabla raw_trafico).
Fuente: Junta de Castilla-La Mancha, informes IMD por provincia (Guadalajara).
Uso: set PGPASSWORD=... && python codigo\python\municipio\cargar_trafico.py
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text

df = pd.read_csv("data/raw/trafico/trafico_imd.csv", sep=";")
eng = create_engine(f"postgresql+psycopg2://postgres:{os.environ['PGPASSWORD']}@localhost:5432/tfg_cogolludo")
df.to_sql("raw_trafico", eng, if_exists="replace", index=False)
with eng.begin() as c:
    c.execute(text("ALTER TABLE raw_trafico ADD PRIMARY KEY (estacion, anio, periodo, tipo_dia)"))
print(len(df), "filas cargadas en raw_trafico")
