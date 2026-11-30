"""Descarga la renta neta media por persona (INE, Atlas de Renta) de todos los municipios
y la guarda en un CSV con el código INE."""
import csv
from pathlib import Path

import requests

URL = "https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/30824.csv?nocab=1"
RAIZ = Path(__file__).resolve().parents[3]  # carpeta del repositorio
SALIDA = RAIZ / "data" / "raw" / "municipio" / "renta" / "renta_municipios_2024.csv"
INDICADOR = "Renta neta media por persona"
ANYO = "2024"



def main():
    filas = []
    sin_dato = []
    with requests.get(URL, stream=True, timeout=120) as r:
        r.raise_for_status()
        for linea in r.iter_lines():
            campos = linea.decode("utf-8").split(";")
            if len(campos) < 6:
                continue
            municipio, distrito, seccion, indicador, periodo, valor = campos[:6]
            if distrito == "" and seccion == "" and indicador == INDICADOR and periodo == ANYO:
                valor = valor.strip().strip('"').replace(".", "")
                if not valor.isdigit():
                    sin_dato.append(municipio)
                    continue
                filas.append((municipio[:5], municipio[6:], int(valor), ANYO))

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with open(SALIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codigo_ine", "municipio", "renta_neta_media_persona", "anyo"])
        w.writerows(filas)
    print(len(filas), "municipios guardados")
    print(len(sin_dato), "municipios sin dato de renta:", sin_dato)

if __name__ == "__main__":
    main()