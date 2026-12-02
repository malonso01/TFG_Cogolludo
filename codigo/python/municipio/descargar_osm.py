"""Oferta turistica y de servicios por municipio desde OpenStreetMap (Overpass API).

Gratis, sin clave. Cuenta, dentro del limite de cada municipio (etiqueta ref:ine = codigo INE):
  alojamiento : tourism = hotel, hostel, guest_house, apartment, motel, chalet, camp_site
  restaurantes: amenity = restaurant
  bares       : amenity = bar, cafe, pub
  atracciones : tourism = attraction, museum, viewpoint, gallery
  patrimonio  : historic = *   (castillos, ruinas, monumentos, etc.)
  comercio    : shop = *
Uso (desde la raiz del proyecto):
  python codigo\\python\\municipio\\descargar_osm.py            # prueba: Cogolludo
  python codigo\\python\\municipio\\descargar_osm.py --todos     # Cogolludo + 22 comparables
Si Overpass principal falla, prueba servidores alternativos. Las respuestas vacias NO se guardan.
Salida (data\\raw\\municipio\\osm\\):
  osm_<ine>.json   respuesta cruda de Overpass sin modificar (retoma sin repetir)
  osm_oferta.csv   codigo_ine;municipio;categoria;n;fecha_consulta
Limites a declarar: OSM es colaborativo; en pueblos pequenos puede faltar algun negocio,
no hay plazas ni categoria oficial, y es una foto del dia de la consulta (cita la fecha).
Datos (c) colaboradores de OpenStreetMap, licencia ODbL: hay que citarlo.
"""
import csv
import json
import sys
import time
from datetime import date
from pathlib import Path

import requests

URLS = ["https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
        "https://overpass.private.coffee/api/interpreter"]
SALIDA = Path("data/raw/municipio/osm")
SALIDA.mkdir(parents=True, exist_ok=True)

CATEGORIAS = {
    "alojamiento": lambda t: t.get("tourism") in {"hotel", "hostel", "guest_house", "apartment", "motel", "chalet", "camp_site"},
    "restaurantes": lambda t: t.get("amenity") == "restaurant",
    "bares": lambda t: t.get("amenity") in {"bar", "cafe", "pub"},
    "atracciones": lambda t: t.get("tourism") in {"attraction", "museum", "viewpoint", "gallery"},
    "patrimonio": lambda t: "historic" in t,
    "comercio": lambda t: "shop" in t,
}


CUERPO = """(
  nwr["tourism"~"^(hotel|hostel|guest_house|apartment|motel|chalet|camp_site|attraction|museum|viewpoint|gallery)$"](area.a);
  nwr["amenity"~"^(restaurant|bar|cafe|pub)$"](area.a);
  nwr["historic"](area.a);
  nwr["shop"](area.a);
);
out tags center;"""


def consulta(ine, nombre=None):
    if nombre is None:  # 1) por codigo INE (dos etiquetas usadas en Espana)
        area = (f'(area["ref:ine"="{ine}"]["boundary"="administrative"];'
                f'area["ine:municipio"="{ine}"]["boundary"="administrative"];)->.a;')
    else:  # 2) respaldo por nombre (puede confundir municipios homonimos)
        area = f'area["name"="{nombre}"]["boundary"="administrative"]["admin_level"="8"]->.a;'
    return "[out:json][timeout:90];\n" + area + "\n" + CUERPO


def pedir(q):
    for intento in range(3):
        for url in URLS:
            try:
                r = requests.post(url, data={"data": q}, headers={"User-Agent": "tfg-cogolludo (academico)"}, timeout=120)
            except requests.RequestException as e:
                print(f"  {url.split('/')[2]}: {type(e).__name__}", flush=True); continue
            if r.status_code == 200:
                return r
            print(f"  {url.split('/')[2]}: HTTP {r.status_code}", flush=True)
        time.sleep(10 * (intento + 1))
    return None


def descargar(ine, nombre):
    """Devuelve (datos, metodo). Solo guarda en disco respuestas con elementos."""
    f = SALIDA / f"osm_{ine}.json"
    if f.exists():
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("elements"):
            return d, d.get("_metodo", "ine")
    for metodo, q in (("ine", consulta(ine)), ("nombre", consulta(ine, nombre))):
        r = pedir(q)
        if r is None:
            continue
        d = r.json()
        time.sleep(2)
        if d.get("elements"):
            d["_metodo"] = metodo
            f.write_text(json.dumps(d), encoding="utf-8")
            return d, metodo
    return None, None


if __name__ == "__main__":
    todos = "--todos" in sys.argv
    filas = list(csv.DictReader(open("data/processed/municipio/v_comparables.csv", encoding="utf-8-sig"), delimiter=";"))
    if not todos:
        filas = [x for x in filas if x["codigo_ine"] == "19092"]
    hoy = str(date.today())
    salida = []
    for x in filas:
        ine = x["codigo_ine"].zfill(5)
        datos, metodo = descargar(ine, x["municipio"])
        if datos is None:
            print(x["municipio"], "-> SIN DATOS (Overpass no responde o no encuentra el limite); pegame esta linea"); continue
        elementos = datos.get("elements", [])
        if metodo == "nombre":
            print("  AVISO: localizado por nombre, no por codigo INE: comprueba que es el pueblo correcto")
        cuenta = {c: 0 for c in CATEGORIAS}
        for e in elementos:
            t = e.get("tags", {})
            for c, test in CATEGORIAS.items():
                if test(t):
                    cuenta[c] += 1
        print(x["municipio"], metodo, cuenta, flush=True)
        for c, n in cuenta.items():
            salida.append([ine, x["municipio"], c, n, hoy, metodo])
    with open(SALIDA / "osm_oferta.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codigo_ine", "municipio", "categoria", "n", "fecha_consulta", "metodo"])
        w.writerows(salida)
    print("Guardado en", SALIDA / "osm_oferta.csv")
