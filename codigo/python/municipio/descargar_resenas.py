"""Valoraciones y resenas de Google Places y Tripadvisor para Cogolludo y sus comparables.

USA APIS OFICIALES (no scraping de las webs). Necesitas claves creadas por ti:
  Google : Google Cloud -> activar "Places API (New)" -> clave API       (GOOGLE_PLACES_KEY)
  TripAdv: tripadvisor.com/developers -> Content API -> clave            (TRIPADVISOR_KEY)
No pegues las claves en el chat ni las subas a GitHub. En PowerShell:
  $env:GOOGLE_PLACES_KEY="..." ; $env:TRIPADVISOR_KEY="..."
  python codigo\\python\\municipio\\descargar_resenas.py            # prueba: solo Cogolludo
  python codigo\\python\\municipio\\descargar_resenas.py --todos     # los 23 municipios
Antes de lanzar --todos, limita las consultas por dia en Google Cloud (APIs y servicios >
Places API (New) > Cuotas). Las alertas de presupuesto avisan pero NO cortan el gasto.

TOPES DE SEGURIDAD (para no salir del uso gratuito mensual):
  Google      <= 900 consultas   (gratis hasta 1.000/mes en el nivel con resenas)
  Tripadvisor <= 4.500 llamadas  (gratis hasta 5.000/mes)
Al llegar al tope el script se para y guarda lo descargado. Si se corta, vuelve a lanzarlo:
las consultas ya hechas (JSON existentes) se saltan y NO gastan cuota.

Cada API da como maximo 5 resenas por sitio: sirve para valoracion y popularidad, no para
un analisis de sentimiento masivo. Los terminos de cada API limitan el almacenamiento y la
reutilizacion: usalos solo para el TFG, cita la fuente y anota la fecha de descarga.

Salida (data\\raw\\resenas\\):
  google_*.json, tripadvisor_*.json   respuesta cruda SIN modificar (lo que pide el profesor)
  resenas_sitios.csv                  una fila por sitio (valoracion, n_resenas, tipo)
  resenas_textos.csv                  texto, nota y fecha; SIN nombre del autor
  llamadas.json                       contador de llamadas realizadas
"""
import csv
import json
import os
import sys
import time
import unicodedata
from datetime import date
from pathlib import Path

import requests

SALIDA = Path("data/raw/resenas")
SALIDA.mkdir(parents=True, exist_ok=True)
G_KEY = os.environ.get("GOOGLE_PLACES_KEY")
T_KEY = os.environ.get("TRIPADVISOR_KEY")
TOPE = {"google": 900, "tripadvisor": 4500}
llamadas = {"google": 0, "tripadvisor": 0}
MES = date.today().strftime("%Y-%m")
try:  # el contador es MENSUAL y se acumula entre ejecuciones (las cuotas gratuitas son por mes)
    _prev = json.loads((SALIDA / "llamadas.json").read_text(encoding="utf-8"))
    if _prev.get("mes") == MES:
        llamadas["google"] = int(_prev.get("google", 0))
        llamadas["tripadvisor"] = int(_prev.get("tripadvisor", 0))
except (OSError, ValueError):
    pass
PAGINAS_GOOGLE = 3  # 20 resultados por pagina

CONSULTAS = {
    "alojamiento": "alojamiento hotel hostal casa rural en {m}, {p}",
    "restauracion": "restaurante en {m}, {p}",
    "bares": "bar cafeteria en {m}, {p}",
    "bodegas": "bodega vinos queseria productos locales en {m}, {p}",
    "turismo": "monumento atraccion turistica en {m}, {p}",
    "museos": "museo centro de interpretacion en {m}, {p}",
    "comercio": "tienda comercio en {m}, {p}",
    "ocio": "ruta senderismo naturaleza ocio en {m}, {p}",
}
TA_CATEGORIA = {"alojamiento": "hotels", "restauracion": "restaurants", "bares": "restaurants",
                "bodegas": "attractions", "turismo": "attractions", "museos": "attractions",
                "comercio": "attractions", "ocio": "attractions"}


def norm(t):
    t = unicodedata.normalize("NFD", str(t or "")).encode("ascii", "ignore").decode().lower()
    return t


def en_municipio(direccion, muni, prov):
    """True si la direccion de Google nombra el municipio (y la provincia). Text Search
    devuelve tambien sitios de pueblos cercanos cuando hay pocos resultados."""
    d = norm(direccion)
    return norm(muni) in d and norm(prov) in d


class TopeAlcanzado(Exception):
    pass


def contar(api):
    if llamadas[api] >= TOPE[api]:
        raise TopeAlcanzado(api)
    llamadas[api] += 1


def guardar_contador():
    (SALIDA / "llamadas.json").write_text(json.dumps({"fecha": str(date.today()), "mes": MES, **llamadas}), encoding="utf-8")


def municipios(todos):
    filas = list(csv.DictReader(open("data/processed/municipio/v_comparables.csv",
                                     encoding="utf-8-sig"), delimiter=";"))
    if not todos:
        filas = [f for f in filas if f["codigo_ine"] == "19092"]
    return [(f["codigo_ine"], f["municipio"], f["provincia"]) for f in filas]


def procesar_google(ine, muni, prov, r, clave, sitios, textos, vistos):
    for p in r.json().get("places", []):
        if p["id"] in vistos:
            continue
        vistos.add(p["id"])
        sitios.append([ine, "google", p["id"], p.get("displayName", {}).get("text"), clave,
                       p.get("rating"), p.get("userRatingCount"), ",".join(p.get("types", [])[:3]),
                       p.get("formattedAddress", ""), en_municipio(p.get("formattedAddress", ""), muni, prov)])
        for rv in p.get("reviews", []):
            textos.append([ine, "google", p["id"], rv.get("rating"), rv.get("publishTime"),
                           (rv.get("text") or {}).get("text", "").replace("\n", " ")])


def google(ine, muni, prov, clave, consulta, sitios, textos, vistos):
    token = None
    for pagina in range(1, PAGINAS_GOOGLE + 1):
        f = SALIDA / f"google_{ine}_{clave}_p{pagina}.json"
        if f.exists():  # ya descargado: no gasta cuota
            class R:  # reutiliza el JSON guardado
                status_code = 200
                text = f.read_text(encoding="utf-8")
                def json(self): return json.loads(self.text)
            r = R()
        else:
            contar("google")
            body = {"textQuery": consulta.format(m=muni, p=prov), "languageCode": "es", "pageSize": 20}
            if token:
                body["pageToken"] = token
            r = requests.post(
                "https://places.googleapis.com/v1/places:searchText",
                headers={"X-Goog-Api-Key": G_KEY, "Content-Type": "application/json",
                         "X-Goog-FieldMask": "nextPageToken,places.id,places.displayName,places.rating,"
                                             "places.userRatingCount,places.types,places.reviews,places.formattedAddress"},
                json=body, timeout=60)
            f.write_text(r.text, encoding="utf-8")
            time.sleep(0.3)
        if r.status_code != 200:
            print("  Google", ine, clave, "->", r.status_code, r.text[:200]); return
        procesar_google(ine, muni, prov, r, clave, sitios, textos, vistos)
        token = r.json().get("nextPageToken")
        if not token:
            return


def tripadvisor(ine, muni, prov, clave, consulta, sitios, textos, vistos):
    cat = TA_CATEGORIA[clave]
    f = SALIDA / f"tripadvisor_{ine}_{clave}.json"
    if f.exists():
        data = json.loads(f.read_text(encoding="utf-8"))
    else:
        contar("tripadvisor")
        r = requests.get("https://api.content.tripadvisor.com/api/v1/location/search",
                         params={"key": T_KEY, "searchQuery": f"{muni} {prov}", "category": cat, "language": "es"},
                         headers={"accept": "application/json"}, timeout=60)
        f.write_text(r.text, encoding="utf-8")
        if r.status_code != 200:
            print("  Tripadvisor", ine, clave, "->", r.status_code, r.text[:200]); return
        data = r.json()
    for loc in data.get("data", [])[:10]:
        lid = loc["location_id"]
        if lid in vistos:
            continue
        vistos.add(lid)
        fd, fr = SALIDA / f"tripadvisor_det_{lid}.json", SALIDA / f"tripadvisor_rev_{lid}.json"
        if not fd.exists():
            contar("tripadvisor")
            d = requests.get(f"https://api.content.tripadvisor.com/api/v1/location/{lid}/details",
                             params={"key": T_KEY, "language": "es"}, headers={"accept": "application/json"}, timeout=60)
            fd.write_text(d.text, encoding="utf-8")
            time.sleep(0.3)
        if not fr.exists():
            contar("tripadvisor")
            rv = requests.get(f"https://api.content.tripadvisor.com/api/v1/location/{lid}/reviews",
                              params={"key": T_KEY, "language": "es"}, headers={"accept": "application/json"}, timeout=60)
            fr.write_text(rv.text, encoding="utf-8")
            time.sleep(0.3)
        try:
            dj = json.loads(fd.read_text(encoding="utf-8"))
            rj = json.loads(fr.read_text(encoding="utf-8"))
        except ValueError:
            continue
        sitios.append([ine, "tripadvisor", lid, loc.get("name"), clave, dj.get("rating"), dj.get("num_reviews"), cat,
                       (dj.get("address_obj") or {}).get("address_string", ""),
                       en_municipio((dj.get("address_obj") or {}).get("address_string", ""), muni, prov)])
        for x in rj.get("data", []):
            textos.append([ine, "tripadvisor", lid, x.get("rating"), x.get("published_date"),
                           (x.get("text") or "").replace("\n", " ")])


def escribir(sitios, textos):
    with open(SALIDA / "resenas_sitios.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codigo_ine", "fuente", "id_sitio", "nombre", "tipo_consulta", "valoracion", "n_resenas", "tipo", "direccion", "en_municipio"])
        w.writerows(sitios)
    with open(SALIDA / "resenas_textos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codigo_ine", "fuente", "id_sitio", "nota", "fecha", "texto"])
        w.writerows(textos)


if __name__ == "__main__":
    if not (G_KEY or T_KEY):
        raise SystemExit("Define GOOGLE_PLACES_KEY y/o TRIPADVISOR_KEY (ver cabecera del script)")
    sitios, textos = [], []
    vistos_g, vistos_t = set(), set()
    try:
        for ine, muni, prov in municipios("--todos" in sys.argv):
            print(muni, f"(Google {llamadas['google']}/{TOPE['google']}, "
                        f"Tripadvisor {llamadas['tripadvisor']}/{TOPE['tripadvisor']})", flush=True)
            for clave, consulta in CONSULTAS.items():
                if G_KEY:
                    google(ine, muni, prov, clave, consulta, sitios, textos, vistos_g)
                if T_KEY:
                    tripadvisor(ine, muni, prov, clave, consulta, sitios, textos, vistos_t)
    except TopeAlcanzado as t:
        print(f"\nTOPE alcanzado en {t}: me paro para no pasar del uso gratuito. "
              "Vuelve a lanzar el script mas adelante (retoma sin repetir).")
    finally:
        guardar_contador()
        escribir(sitios, textos)
    print(f"\nLlamadas: Google {llamadas['google']}, Tripadvisor {llamadas['tripadvisor']}")
    print(len(sitios), "sitios;", len(textos), "resenas")
