"""Limpia data/padron_municipios.csv (INE, tabla 29005) y genera data/padron_total.csv
con una fila por municipio y anio: codigo_ine, municipio, anio, poblacion.

Solo se queda con Sexo = Total y con filas que tengan codigo INE de 5 digitos
(descarta totales de provincia/pais). Despues enseña la serie de Cogolludo."""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
ENTRADA = RAIZ / "data" / "padron_municipios.csv"
SALIDA = RAIZ / "data" / "padron_total.csv"


def main():
    df = pd.read_csv(ENTRADA, sep=";", dtype=str, encoding="utf-8")
    df = df[df["Sexo"] == "Total"].copy()

    # "44001 Ababuj" -> codigo 44001 + nombre Ababuj
    partes = df["Municipios"].str.extract(r"^(\d{5})\s+(.+)$")
    df["codigo_ine"] = partes[0]
    df["municipio"] = partes[1]
    df = df[df["codigo_ine"].notna()].copy()

    df["anio"] = pd.to_numeric(df["Periodo"], errors="coerce").astype("Int64")
    # por si el INE usa punto de miles ("1.234") o ".." para dato no disponible
    df["poblacion"] = pd.to_numeric(
        df["Total"].str.replace(".", "", regex=False), errors="coerce"
    ).astype("Int64")

    salida = df[["codigo_ine", "municipio", "anio", "poblacion"]].sort_values(
        ["codigo_ine", "anio"]
    )
    salida.to_csv(SALIDA, index=False, encoding="utf-8")

    print("Guardado en:", SALIDA)
    print("Filas:", len(salida), "| municipios:", salida["codigo_ine"].nunique())
    print("Anios:", salida["anio"].min(), "-", salida["anio"].max())
    print("Poblacion nula:", int(salida["poblacion"].isna().sum()))

    cog = salida[salida["municipio"].str.contains("Cogolludo", case=False)]
    print("\nCOGOLLUDO:")
    print(cog.to_string(index=False))


if __name__ == "__main__":
    main()
