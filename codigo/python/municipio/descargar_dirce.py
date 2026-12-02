"""Descarga el DIRCE del INE (tabla 4721: empresas por municipio y grupo de actividad)
y deja solo los municipios del TFG.

Fuente : https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/4721.csv   (~100 MB, 2012-2025)
Uso    : python codigo\\python\\municipio\\descargar_dirce.py
Salida : data\\raw\\municipio\\empresas\\dirce_municipio.csv
         columnas: codigo_ine;municipio;anio;grupo;empresas
Notas  : en municipios pequenos el INE solo publica el TOTAL; los sectores salen
         en blanco por secreto estadistico (por eso se descartan las filas vacias).
"""
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

URL = "https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/4721.csv"
SALIDA = Path("data/raw/municipio/empresas")
SALIDA.mkdir(parents=True, exist_ok=True)

municipios = set(pd.read_csv("data/processed/municipio/paro_mensual.csv", sep=";",
                             dtype={"codigo_ine": str}, usecols=["codigo_ine"])["codigo_ine"].str.zfill(5))

print("Descargando (~100 MB)...", flush=True)
r = requests.get(URL, timeout=600)
r.raise_for_status()
df = pd.read_csv(StringIO(r.content.decode("iso-8859-15")), sep=";")
df.columns = ["nacional", "provincia", "municipio", "grupo", "anio", "empresas"]

df = df[df["municipio"].notna()].copy()
df["codigo_ine"] = df["municipio"].str[:5]
df["municipio"] = df["municipio"].str[6:]
df = df[df["codigo_ine"].isin(municipios)]
df["empresas"] = pd.to_numeric(df["empresas"].astype(str).str.replace(".", "", regex=False), errors="coerce")
df = df.dropna(subset=["empresas"])
df["empresas"] = df["empresas"].astype(int)
df = df[["codigo_ine", "municipio", "anio", "grupo", "empresas"]].sort_values(["codigo_ine", "grupo", "anio"])

df.to_csv(SALIDA / "dirce_municipio.csv", sep=";", index=False)
print(len(df), "filas;", df.codigo_ine.nunique(), "municipios con datos")
tot = df[(df.grupo == "Total") & (df.codigo_ine == "19092")]
print("\nCogolludo, total de empresas:\n", tot[["anio", "empresas"]].to_string(index=False))
