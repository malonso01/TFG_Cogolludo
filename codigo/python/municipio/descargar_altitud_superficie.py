"""Descarga altitud y superficie de los municipios de Espana desde Wikidata
y las guarda en data/raw/municipio/geografia/municipios_altitud_superficie.csv.

Wikidata es colaborativa: las columnas pueden venir vacias en pueblos pequenos. El script
cuenta cuantos municipios traen cada dato, y si Cogolludo lo tiene."""
import csv
from pathlib import Path

import requests

ENDPOINT = "https://query.wikidata.org/sparql"
RAIZ = Path(__file__).resolve().parents[3]
SALIDA = RAIZ / "data" / "raw" / "municipio" / "geografia" / "municipios_altitud_superficie.csv"

# Q2074737 = municipio de Espana; P772 = codigo INE; P2044 = altitud (m); P2046 = superficie
CONSULTA = """
SELECT ?codigo ?nombre
       (SAMPLE(?alt) AS ?altitud_m)
       (SAMPLE(?sup) AS ?superficie) WHERE {
  ?m wdt:P31 wd:Q2074737 ;
     wdt:P772 ?codigo ;
     rdfs:label ?nombre .
  FILTER(LANG(?nombre) = "es")
  OPTIONAL { ?m wdt:P2044 ?alt . }
  OPTIONAL { ?m wdt:P2046 ?sup . }
}
GROUP BY ?codigo ?nombre
"""


def main():
    r = requests.get(
        ENDPOINT,
        params={"query": CONSULTA, "format": "json"},
        headers={"User-Agent": "TFG-Cogolludo/1.0 (proyecto academico)"},
        timeout=300,
    )
    r.raise_for_status()
    filas = r.json()["results"]["bindings"]

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    con_alt = con_sup = 0
    with open(SALIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codigo_ine", "municipio", "altitud_m", "superficie_km2"])
        for b in filas:
            alt = b.get("altitud_m", {}).get("value", "")
            sup = b.get("superficie", {}).get("value", "")
            con_alt += bool(alt)
            con_sup += bool(sup)
            w.writerow([b["codigo"]["value"], b["nombre"]["value"], alt, sup])

    print("Guardado en:", SALIDA)
    print("Municipios:", len(filas), "| con altitud:", con_alt, "| con superficie:", con_sup)
    for b in filas:
        if "Cogolludo" in b["nombre"]["value"]:
            print("COGOLLUDO:", b["codigo"]["value"], b.get("altitud_m", {}).get("value", "SIN altitud"),
                  b.get("superficie", {}).get("value", "SIN superficie"))


if __name__ == "__main__":
    main()
