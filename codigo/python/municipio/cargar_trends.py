"""Carga los CSV de Google Trends (data/raw/trends/) en PostgreSQL: raw_trends y raw_trends_relativo.
trends_individual.csv: interes mensual 0-100 (escala propia de cada pueblo). Cero = por debajo del umbral de Google.
trends_relativo.csv: interes de cada pueblo respecto a Cogolludo (=1), medido en lotes de 5 con Cogolludo dentro."""
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

RAIZ = Path(__file__).resolve().parents[3]      # carpeta del repositorio
CARPETA = RAIZ / "data" / "raw" / "trends"


def main():
    password = os.environ["PGPASSWORD"]
    engine = create_engine(f"postgresql+psycopg://postgres:{password}@localhost:5432/tfg_cogolludo")
    ind = pd.read_csv(CARPETA / "trends_individual.csv", sep=";", dtype={"codigo_ine": str})
    ind["mes"] = pd.to_datetime(ind["mes"] + "-01")
    rel = pd.read_csv(CARPETA / "trends_relativo.csv", sep=";", dtype={"codigo_ine": str})
    ind.to_sql("raw_trends", engine, if_exists="replace", index=False)
    rel.to_sql("raw_trends_relativo", engine, if_exists="replace", index=False)
    with engine.begin() as con:
        n = con.execute(text("SELECT COUNT(*), COUNT(DISTINCT codigo_ine) FROM raw_trends")).one()
    print(f"raw_trends: {n[0]} filas, {n[1]} pueblos; raw_trends_relativo: {len(rel)} filas")


if __name__ == "__main__":
    main()
