from pathlib import Path

import numpy as np
import pandas as pd
import requests

# Carpeta de salida: data/raw/municipio/municipios dentro del repositorio
CARPETA_SALIDA = Path(__file__).resolve().parents[3] / "data" / "raw" / "municipio" / "municipios"

# ==============================================================================
# 1. PARÁMETROS GEOGRÁFICOS
# ==============================================================================
SOL_LAT, SOL_LON = 40.4169, -3.7035  # Puerta del Sol (Madrid)
COGOLLUDO_LAT, COGOLLUDO_LON = 40.9472, -3.0886  # Cogolludo (Guadalajara)
RADIO_MAX_KM = 150.0

# Códigos INE provinciales (2 primeros dígitos)
PROVINCIAS_CCAA = {
    # Comunidad de Madrid
    "28": {"provincia": "Madrid", "ccaa": "Comunidad de Madrid"},
    # Castilla-La Mancha
    "02": {"provincia": "Albacete", "ccaa": "Castilla-La Mancha"},
    "13": {"provincia": "Ciudad Real", "ccaa": "Castilla-La Mancha"},
    "16": {"provincia": "Cuenca", "ccaa": "Castilla-La Mancha"},
    "19": {"provincia": "Guadalajara", "ccaa": "Castilla-La Mancha"},
    "45": {"provincia": "Toledo", "ccaa": "Castilla-La Mancha"},
    # Castilla y León
    "05": {"provincia": "Ávila", "ccaa": "Castilla y León"},
    "09": {"provincia": "Burgos", "ccaa": "Castilla y León"},
    "24": {"provincia": "León", "ccaa": "Castilla y León"},
    "34": {"provincia": "Palencia", "ccaa": "Castilla y León"},
    "37": {"provincia": "Salamanca", "ccaa": "Castilla y León"},
    "40": {"provincia": "Segovia", "ccaa": "Castilla y León"},
    "42": {"provincia": "Soria", "ccaa": "Castilla y León"},
    "47": {"provincia": "Valladolid", "ccaa": "Castilla y León"},
    "49": {"provincia": "Zamora", "ccaa": "Castilla y León"},
}


# ==============================================================================
# 2. CÁLCULO DE DISTANCIA (HAVERSINE)
# ==============================================================================
def haversine(lat1, lon1, lat2, lon2):
  R = 6371.0
  lat1_rad, lon1_rad = np.radians(lat1), np.radians(lon1)
  lat2_rad, lon2_rad = np.radians(lat2), np.radians(lon2)

  dlat = lat2_rad - lat1_rad
  dlon = lon2_rad - lon1_rad

  a = (
      np.sin(dlat / 2.0) ** 2
      + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2.0) ** 2
  )
  c = 2.0 * np.arcsin(np.sqrt(a))
  return R * c


# ==============================================================================
# 3. CONSULTA A LA API (INCLUYENDO POBLACIÓN / HABITANTES)
# ==============================================================================
def descargar_datos_api():
  url = "https://query.wikidata.org/sparql"

  # Añadimos 'OPTIONAL { ?m wdt:P1082 ?habitantes . }' para extraer la población censal
  sparql_query = """
    SELECT ?codigo_ine ?nombre ?lat ?lon ?habitantes WHERE {
      ?m wdt:P31 wd:Q2074737 ;
         wdt:P772 ?codigo_ine ;
         p:P625 [
           psv:P625 [
             wikibase:geoLatitude ?lat ;
             wikibase:geoLongitude ?lon ;
           ]
         ] .
      OPTIONAL { ?m wdt:P1082 ?habitantes . }
      SERVICE wikibase:label { 
        bd:serviceParam wikibase:language "es,ca,gl,eu,en". 
        ?m rdfs:label ?nombre. 
      }
    }
    """

  headers = {
      "User-Agent": "TFG_Cogolludo_UFV_Pipeline/1.0 (requests)",
      "Accept": "application/sparql-results+json",
  }

  print(" Conectando con la API para extraer municipios y población...")
  resp = requests.get(
      url,
      params={"query": sparql_query, "format": "json"},
      headers=headers,
      timeout=60,
  )

  if resp.status_code != 200:
    raise RuntimeError(
        f"Error en la API ({resp.status_code}): {resp.text[:200]}"
    )

  elementos = resp.json().get("results", {}).get("bindings", [])
  print(f" Datos recibidos ({len(elementos)} registros procesados).")

  filas = []
  for item in elementos:
    cod = item.get("codigo_ine", {}).get("value", "").strip().zfill(5)
    nom = item.get("nombre", {}).get("value", "")
    lat = float(item.get("lat", {}).get("value", 0))
    lon = float(item.get("lon", {}).get("value", 0))

    # Población (habitantes)
    pob_raw = item.get("habitantes", {}).get("value")
    habitantes = int(float(pob_raw)) if pob_raw else None

    if cod and nom:
      filas.append({
          "codigo_ine": cod,
          "nombre": nom,
          "habitantes": habitantes,
          "latitud": lat,
          "longitud": lon,
      })

  return pd.DataFrame(filas)


# ==============================================================================
# 4. PROCESAMIENTO, FILTRADO Y EXPORTACIÓN
# ==============================================================================
def main():
  df = descargar_datos_api()

  # En caso de haber más de una cifra censal histórica, conservar el registro con mayor valor
  df = df.sort_values(by="habitantes", ascending=False)
  df = df.drop_duplicates(subset=["codigo_ine"]).copy()

  # 1. Filtrar provincias de Madrid, Castilla-La Mancha y Castilla y León
  df["cod_prov"] = df["codigo_ine"].str[:2]
  df = df[df["cod_prov"].isin(PROVINCIAS_CCAA.keys())].copy()

  df["provincia"] = df["cod_prov"].apply(
      lambda c: PROVINCIAS_CCAA[c]["provincia"]
  )
  df["comunidad_autonoma"] = df["cod_prov"].apply(
      lambda c: PROVINCIAS_CCAA[c]["ccaa"]
  )

  # 2. Calcular distancias
  df["distancia_madrid_km"] = haversine(
      SOL_LAT, SOL_LON, df["latitud"].values, df["longitud"].values
  ).round(2)
  df["distancia_cogolludo_km"] = haversine(
      COGOLLUDO_LAT,
      COGOLLUDO_LON,
      df["latitud"].values,
      df["longitud"].values,
  ).round(2)
  CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
  df.to_csv(CARPETA_SALIDA / "municipios_ccaa_completo.csv", index=False, sep=";", encoding="utf-8-sig")
  # 3. Filtrar a menos o igual a 150 km de Sol
  df_resultado = df[df["distancia_madrid_km"] <= RADIO_MAX_KM].copy()

  # 4. Asegurar formato entero sin decimales para los habitantes
  df_resultado["habitantes"] = df_resultado["habitantes"].astype("Int64")

  # 5. Ordenar por cercanía a Madrid
  df_resultado = df_resultado.sort_values(by="distancia_madrid_km").reset_index(
      drop=True
  )

  # Columnas en orden lógico para el análisis
  columnas = [
      "codigo_ine",
      "nombre",
      "provincia",
      "comunidad_autonoma",
      "habitantes",
      "distancia_madrid_km",
      "distancia_cogolludo_km",
      "latitud",
      "longitud",
  ]
  df_resultado = df_resultado[columnas]

  print("\n" + "=" * 65)
  print(
      f" TOTAL MUNICIPIOS (<= {RADIO_MAX_KM} km de Sol): {len(df_resultado)}"
  )
  print("=" * 65)
  print("\nVista previa (primeros 5 registros):")
  print(
      df_resultado[
          ["nombre", "provincia", "habitantes", "distancia_madrid_km"]
      ].head()
  )

  # 6. Guardar en CSV y Excel
  fichero_csv = CARPETA_SALIDA / "municipios_150km_madrid.csv"
  df_resultado.to_csv(fichero_csv, index=False, sep=";", encoding="utf-8-sig")
  print(f"\n Actualizado CSV: {fichero_csv}")

  fichero_excel = CARPETA_SALIDA / "municipios_150km_madrid.xlsx"
  df_resultado.to_excel(fichero_excel, index=False, engine="openpyxl")
  print(f" Actualizado Excel: {fichero_excel}")


if __name__ == "__main__":
  main()