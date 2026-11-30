"""Carga data/processed/municipio/paro_mensual.csv en PostgreSQL (tabla raw_paro).
Una fila por municipio y mes (nov 2019 - oct 2026). Vacio = dato no publicado o '<5' (secreto estadistico)."""
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

RAIZ = Path(__file__).resolve().parents[3]      # carpeta del repositorio
RUTA = RAIZ / "data" / "processed" / "municipio" / "paro_mensual.csv"


def main():
    df = pd.read_csv(RUTA, sep=";", dtype={"codigo_ine": str}, encoding="utf-8-sig")
    password = os.environ["PGPASSWORD"]
    engine = create_engine(f"postgresql+psycopg://postgres:{password}@localhost:5432/tfg_cogolludo")
    df.to_sql("raw_paro", engine, if_exists="replace", index=False)
    with engine.begin() as con:
        con.execute(text("ALTER TABLE raw_paro ADD PRIMARY KEY (codigo_ine, anio, mes)"))
        n, m, d, h = con.execute(text(
            "SELECT COUNT(*), COUNT(DISTINCT codigo_ine), MIN(anio*100+mes), MAX(anio*100+mes) FROM raw_paro")).one()
    print(f"raw_paro: {n} filas, {m} municipios, de {d} a {h}")


if __name__ == "__main__":
    main()
