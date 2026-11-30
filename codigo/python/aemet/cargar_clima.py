"""Carga clima_diario.csv en PostgreSQL (tabla raw_clima), todo como texto.
Busca el archivo en data/raw/aemet/ y, si aun no se ha movido, en data/aemet/."""
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

RAIZ = Path(__file__).resolve().parents[3]      # carpeta del repositorio
CANDIDATAS = [
    RAIZ / "data" / "raw" / "aemet" / "clima_diario.csv",
    RAIZ / "data" / "aemet" / "clima_diario.csv",
]


def main():
    ruta = next((r for r in CANDIDATAS if r.exists()), None)
    if ruta is None:
        raise FileNotFoundError("No encuentro clima_diario.csv en " + ", ".join(map(str, CANDIDATAS)))
    df = pd.read_csv(ruta, sep=";", dtype=str)          # en crudo: todo texto
    password = os.environ["PGPASSWORD"]
    engine = create_engine(f"postgresql+psycopg://postgres:{password}@localhost:5432/tfg_cogolludo")
    df.to_sql("raw_clima", engine, if_exists="replace", index=False)
    print(f"raw_clima: {len(df)} filas (desde {ruta})")


if __name__ == "__main__":
    main()
