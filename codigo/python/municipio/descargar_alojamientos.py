"""Descarga los registros de alojamientos turisticos de Castilla-La Mancha (datos abiertos JCCM).

Fuentes (datos.gob.es -> datosabiertos.castillalamancha.es):
  Hoteles.csv            hoteles, hostales, pensiones, moteles (registro hotelero)
  Apartamentos y VUT.csv apartamentos turisticos y viviendas de uso turistico
Uso    : python codigo\\python\\municipio\\descargar_alojamientos.py
Salida : data\\raw\\municipio\\alojamientos\\hoteles.csv y apartamentos_vut.csv  (tal cual vienen)
Despues pegame las columnas que imprime y escribo el paso de limpieza/agregado por municipio.
Solo cubre Castilla-La Mancha (no las comparables de otras comunidades).
"""
from pathlib import Path

import requests

BASE = "https://datosabiertos.castillalamancha.es/sites/datosabiertos.castillalamancha.es/files/"
FICHEROS = {"Hoteles.csv": "hoteles.csv", "Apartamentos%20y%20VUT.csv": "apartamentos_vut.csv"}
DESTINO = Path("data/raw/municipio/alojamientos")
DESTINO.mkdir(parents=True, exist_ok=True)

for origen, nombre in FICHEROS.items():
    r = requests.get(BASE + origen, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    if r.content[:15].lstrip().lower().startswith((b"<!doctype", b"<html")):
        print(f"{nombre}: la web devolvio HTML, no un CSV. Descargalo a mano desde datos.gob.es "
              "(dataset 'Alojamientos Turisticos Hoteleros de Castilla-La Mancha') y guardalo en", DESTINO)
        continue
    (DESTINO / nombre).write_bytes(r.content)
    texto = r.content.decode("utf-8", errors="replace").splitlines()
    print(f"{nombre}: {len(r.content)/1e3:.0f} KB, {len(texto)-1} filas")
    print("  cabecera:", texto[0][:300])
    for l in texto[1:]:
        if "cogolludo" in l.lower():
            print("  COGOLLUDO:", l[:300])
