"""Convierte data/raw/municipio/demografia/demografia_adrh.csv (INE 30832) en una tabla ancha
de un solo anio (2024, igual que la renta): una fila por municipio y una columna por indicador.

Salida: data/raw/municipio/demografia/demografia_2024.csv
Tambien cuenta cuantos municipios tienen cada indicador vacio."""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
ENTRADA = RAIZ / "data" / "raw" / "municipio" / "demografia" / "demografia_adrh.csv"
SALIDA = RAIZ / "data" / "raw" / "municipio" / "demografia" / "demografia_2024.csv"
ANYO = "2024"

COLUMNAS = {
    "Edad media de la población": "edad_media",
    "Porcentaje de población menor de 18 años": "pct_menor_18",
    "Porcentaje de población de 65 y más años": "pct_65_mas",
    "Tamaño medio del hogar": "tamano_medio_hogar",
    "Porcentaje de hogares unipersonales": "pct_hogares_unipersonales",
    "Porcentaje de población española": "pct_poblacion_espanola",
}


def a_numero(texto):
    """'47,7' -> 47.7 ; vacio o no numerico -> None"""
    t = texto.strip().strip('"').replace(".", "").replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def main():
    municipios = {}  # codigo -> {"municipio": nombre, columna: valor}
    with open(ENTRADA, encoding="utf-8") as f:
        next(f)  # cabecera
        for linea in f:
            campos = linea.rstrip("\n").split(";")
            if len(campos) < 6:
                continue
            municipio, distrito, seccion, indicador, periodo, valor = campos[:6]
            if distrito or seccion or periodo != ANYO or indicador not in COLUMNAS:
                continue
            codigo, nombre = municipio[:5], municipio[6:]
            fila = municipios.setdefault(codigo, {"municipio": nombre})
            fila[COLUMNAS[indicador]] = a_numero(valor)

    cols = list(COLUMNAS.values())
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with open(SALIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codigo_ine", "municipio"] + cols)
        for codigo in sorted(municipios):
            fila = municipios[codigo]
            w.writerow([codigo, fila["municipio"]] + [fila.get(c, "") if fila.get(c) is not None else "" for c in cols])

    print("Guardado en:", SALIDA)
    print("Municipios:", len(municipios))
    for c in cols:
        vacios = sum(1 for m in municipios.values() if m.get(c) is None)
        print(f"  {c}: {vacios} municipios sin dato")
    cog = municipios.get("19092")
    print("COGOLLUDO:", cog)


if __name__ == "__main__":
    main()
