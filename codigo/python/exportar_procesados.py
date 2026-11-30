"""Exporta a CSV las tablas y vistas ya procesadas en PostgreSQL (data/processed/<tema>/)."""
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

RAIZ = Path(__file__).resolve().parents[2]      # carpeta del repositorio
SALIDA = RAIZ / "data" / "processed"

# tema -> tablas o vistas a exportar
EXPORTAR = {
    "municipio": [
        "bic_unificado",
        "municipios_final",
        "v_kmeans",
        "v_kmeans_ampliada",   # v_kmeans + padron 2015/2025, altitud, superficie, demografia 2024
        "v_comparables",
    ],
    "aemet": ["municipio_estacion"],
}

# tema -> {nombre del CSV: consulta}. Para exportar solo una parte de una tabla grande.
CONSULTAS = {
    "municipio": {
        # Serie de poblacion 1996-2025 solo de los municipios de v_kmeans (no del padron entero)
        "padron_serie_municipios": (
            "SELECT p.codigo_ine, p.municipio, p.anio, p.poblacion "
            "FROM raw_padron p JOIN v_kmeans k ON k.codigo_ine = p.codigo_ine "
            "ORDER BY p.codigo_ine, p.anio"
        ),
    },
}


def main():
    password = os.environ["PGPASSWORD"]
    engine = create_engine(f"postgresql+psycopg://postgres:{password}@localhost:5432/tfg_cogolludo")
    for tema, objetos in EXPORTAR.items():
        carpeta = SALIDA / tema
        carpeta.mkdir(parents=True, exist_ok=True)
        for objeto in objetos:
            df = pd.read_sql(f"SELECT * FROM {objeto}", engine)
            df.to_csv(carpeta / f"{objeto}.csv", sep=";", index=False, encoding="utf-8-sig")
            print(f"{tema}/{objeto}.csv: {len(df)} filas")
    for tema, consultas in CONSULTAS.items():
        carpeta = SALIDA / tema
        carpeta.mkdir(parents=True, exist_ok=True)
        for nombre, consulta in consultas.items():
            df = pd.read_sql(consulta, engine)
            df.to_csv(carpeta / f"{nombre}.csv", sep=";", index=False, encoding="utf-8-sig")
            print(f"{tema}/{nombre}.csv: {len(df)} filas")


if __name__ == "__main__":
    main()
