"""Descarga la tabla INE 30832 (Atlas de Renta: Indicadores demograficos) y la guarda tal cual en
data/raw/municipio/demografia/demografia_adrh.csv.

Solo descarga y ENSEÑA que indicadores y anios trae a nivel municipio (sin distrito ni seccion),
para decidir despues cuales filtrar (edad media, % mayores de 65...). No filtra nada todavia."""
from collections import Counter
from pathlib import Path

import requests

URL = "https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/30832.csv?nocab=1"
RAIZ = Path(__file__).resolve().parents[3]
SALIDA = RAIZ / "data" / "raw" / "municipio" / "demografia" / "demografia_adrh.csv"


def main():
    print("Descargando", URL)
    r = requests.get(URL, timeout=300)
    r.raise_for_status()
    texto = r.content.decode("utf-8-sig")

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(texto, encoding="utf-8")

    lineas = texto.splitlines()
    print("Guardado en:", SALIDA)
    print("Filas (con cabecera):", len(lineas))
    print("CABECERA:", lineas[0])
    print("FILA 1:", lineas[1])
    print("FILA 2:", lineas[2])

    # Misma estructura que la renta (30824): municipio;distrito;seccion;indicador;periodo;valor
    indicadores, periodos = Counter(), Counter()
    for linea in lineas[1:]:
        campos = linea.split(";")
        if len(campos) < 6:
            continue
        municipio, distrito, seccion, indicador, periodo = campos[:5]
        if distrito == "" and seccion == "":
            indicadores[indicador] += 1
            periodos[periodo] += 1
    print("\nINDICADORES a nivel municipio (nombre: filas):")
    for nombre, n in indicadores.most_common():
        print("  -", nombre, ":", n)
    print("\nPERIODOS:", sorted(periodos))
    cog = [l for l in lineas if l.startswith("19092 Cogolludo") and ";;;" in l]
    print("\nFilas de COGOLLUDO (municipio):")
    for l in cog[:20]:
        print(" ", l)


if __name__ == "__main__":
    main()
