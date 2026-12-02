"""Descarga las liquidaciones de presupuestos de Entidades Locales (Hacienda, CONPREL).

Fuente: https://serviciostelematicosext.hacienda.gob.es/SGFAL/CONPREL
Cada ano es un .zip de ~50 MB con una base ACCESS (.mdb) con todas las entidades locales.

Uso (desde la carpeta del proyecto):
    python codigo\\python\\municipio\\descargar_presupuestos.py            # 2022-2024
    python codigo\\python\\municipio\\descargar_presupuestos.py 2023        # solo un ano

Deja en data\\raw\\presupuestos\\:
    Liquidaciones<ANIO>.zip, el .mdb extraido y esquema_<ANIO>.txt (tablas y columnas).
Pegame esquema_<ANIO>.txt y escribo el paso 2 (filtrar Cogolludo y comparables).
Requisitos: pip install requests access-parser
"""
import sys
import zipfile
from pathlib import Path

import requests

BASE = "https://serviciostelematicosext.hacienda.gob.es/SGFAL/CONPREL"
DESTINO = Path("data/raw/presupuestos")
ANIOS = [int(a) for a in sys.argv[1:]] or [2022, 2023, 2024]


def descargar(sesion, anio):
    zip_path = DESTINO / f"Liquidaciones{anio}.zip"
    if zip_path.exists() and zip_path.stat().st_size > 1_000_000:
        print(f"{anio}: ya descargado ({zip_path.stat().st_size/1e6:.1f} MB)")
        return zip_path
    params = {"CCAA": "", "TipoDato": "Liquidaciones", "Ejercicio": anio, "TipoPublicacion": "Access"}
    ok = sesion.post(f"{BASE}/Consulta/ExisteFichero", data=params, timeout=60).json()
    if not ok.get("success"):
        raise SystemExit(f"{anio}: el fichero no existe en Hacienda")
    with sesion.get(f"{BASE}/Consulta/DescargaFichero", params=params, stream=True, timeout=300) as r:
        r.raise_for_status()
        with open(zip_path, "wb") as f:
            for trozo in r.iter_content(1 << 20):
                f.write(trozo)
    print(f"{anio}: descargado {zip_path.stat().st_size/1e6:.1f} MB")
    return zip_path


def extraer(zip_path):
    with zipfile.ZipFile(zip_path) as z:
        mdbs = [n for n in z.namelist() if n.lower().endswith((".mdb", ".accdb"))]
        for n in mdbs:
            z.extract(n, DESTINO)
        print(f"  contenido: {z.namelist()}")
    return [DESTINO / n for n in mdbs]


def esquema(mdb, anio):
    from access_parser import AccessParser
    db = AccessParser(str(mdb))
    lineas = [f"# {mdb.name}"]
    for tabla in sorted(db.catalog):
        if tabla.startswith("MSys"):
            continue
        try:
            t = db.parse_table(tabla)  # dict {columna: [valores]}; puede tardar en tablas grandes
            n = len(next(iter(t.values()))) if t else 0
            ejemplo = {c: v[0] for c, v in t.items() if v}
            lineas.append(f"{tabla} ({n} filas): {list(t.keys())}")
            lineas.append(f"   ejemplo: {ejemplo}")
        except Exception as e:
            lineas.append(f"{tabla}: (no se pudo leer: {e})")
    salida = DESTINO / f"esquema_{anio}.txt"
    salida.write_text("\n".join(lineas), encoding="utf-8")
    print(f"  esquema guardado en {salida}")


if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.get(BASE, timeout=60)  # cookies de sesion
    for anio in ANIOS:
        zp = descargar(s, anio)
        extraer(zp)  # el esquema ya lo conocemos; ver explorar_presupuestos.py si hiciera falta
