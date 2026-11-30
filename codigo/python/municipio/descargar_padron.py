"""Descarga la poblacion de todos los municipios (INE, tabla 29005: cifras oficiales
del padron por municipio, 1996-2024) y la guarda en data/padron_municipios.csv.

Solo descarga y enseña la cabecera y las primeras filas, para comprobar el formato
antes de filtrar o cargar nada."""
from pathlib import Path

import requests

URL = "https://www.ine.es/jaxiT3/files/t/csv_bdsc/29005.csv"
# Este fichero esta en codigo/python/municipio/, asi que la raiz del repo esta 3 niveles arriba
RAIZ = Path(__file__).resolve().parents[3]
SALIDA = RAIZ / "data" / "padron_municipios.csv"


def main():
    print("Descargando", URL)
    r = requests.get(URL, timeout=180)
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


if __name__ == "__main__":
    main()
