"""Descarga el paro registrado por municipio (SEPE), un Excel por provincia y mes.
Solo las provincias de tus municipios de interes. Guarda en data/raw/municipio/paro/.
La web del SEPE tiene una pagina por mes; de cada una saca los enlaces a los Excel provinciales.
Al final imprime la estructura de un fichero para escribir despues la limpieza."""
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

RAIZ = Path(__file__).resolve().parents[3]      # carpeta del repositorio
SALIDA = RAIZ / "data" / "raw" / "municipio" / "paro"
BASE = "https://www.sepe.es/HomeSepe/en/que-es-el-sepe/estadisticas/datos-estadisticos/municipios/{anio}/{mes}.html"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
PROVINCIAS = ["GUADALAJARA", "MADRID", "CUENCA", "TOLEDO", "AVILA", "SEGOVIA", "SORIA", "VALLADOLID",
              "BURGOS", "CIUDAD_REAL", "SALAMANCA"]   # las 11 provincias de v_kmeans
ANIOS = range(2019, 2027)
CABECERAS = {"User-Agent": "TFG-Cogolludo/1.0 (proyecto academico)"}
ENLACE = re.compile(r'href=["\']([^"\']*MUNI_([A-Z_]+)_(\d{4})\.xls)["\']', re.IGNORECASE)


INDICE = "https://www.sepe.es/HomeSepe/en/que-es-el-sepe/estadisticas/datos-estadisticos/municipios/{anio}.html"


def paginas_del_anio(anio):
    """URLs de las paginas mensuales. Se leen del indice del año (los nombres no siempre son
    'enero', 'febrero'...); si el indice falla, se prueban los nombres de los meses."""
    r = requests.get(INDICE.format(anio=anio), headers=CABECERAS, timeout=30)
    if r.status_code == 200:
        enlaces = re.findall(r'href=["\']([^"\']*/municipios/%d/[^"\']+\.html)["\']' % anio, r.text)
        if enlaces:
            return sorted({urljoin(r.url, e) for e in enlaces})
    return [BASE.format(anio=anio, mes=m) for m in MESES]


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    nuevos = 0
    for anio in ANIOS:
        for url in paginas_del_anio(anio):
            mes = url.rsplit("/", 1)[1].replace(".html", "")
            r = requests.get(url, headers=CABECERAS, timeout=30)
            if r.status_code != 200:
                print(f"{anio}-{mes}: sin pagina ({r.status_code})")
                continue
            for href, provincia, codigo in ENLACE.findall(r.text):
                if provincia.upper() not in PROVINCIAS:
                    continue
                destino = SALIDA / f"{provincia.upper()}_{codigo}.xls"
                if destino.exists():
                    continue
                f = requests.get(urljoin(url, href), headers=CABECERAS, timeout=60)
                if f.status_code == 200:
                    destino.write_bytes(f.content)
                    nuevos += 1
                else:
                    print(f"  fallo {destino.name}: {f.status_code}")
                time.sleep(0.5)
            print(f"{anio}-{mes}: ok")
    print(f"\nDescargados {nuevos} ficheros en {SALIDA}")

    # Estructura de un fichero (para escribir la limpieza)
    import pandas as pd
    muestra = sorted(SALIDA.glob("GUADALAJARA_*.xls"))
    if muestra:
        hojas = pd.read_excel(muestra[-1], sheet_name=None, header=None, engine="calamine")
        print("\nFichero:", muestra[-1].name, "| hojas:", list(hojas))
        for nombre, h in hojas.items():
            print(f"\n--- hoja {nombre} {h.shape} ---")
            print(h.head(12).to_string())
            fila = h[h.astype(str).apply(lambda c: c.str.contains("Cogolludo", na=False)).any(axis=1)]
            if not fila.empty:
                print("Cogolludo:\n", fila.to_string())


if __name__ == "__main__":
    main()
