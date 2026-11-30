import os
from pathlib import Path

import pandas as pd
import requests


class DescargadorEstaciones:
    """Descarga el inventario de estaciones de AEMET y lo guarda en CSV."""

    BASE = "https://opendata.aemet.es/opendata/api"
    ENDPOINT = "/valores/climatologicos/inventarioestaciones/todasestaciones"
    COLUMNAS = ["indicativo", "nombre", "provincia", "altitud", "latitud", "longitud"]

    def __init__(self, ruta_salida, variable_clave="AEMET_API_KEY"):
        self.ruta_salida = Path(ruta_salida)
        self.clave = os.environ[variable_clave]    # la clave no va en el código

    # --- 1. Descarga (dos llamadas: ticket + datos) ---
    def _pedir(self, url, con_clave):
        cabeceras = {"api_key": self.clave} if con_clave else {}
        r = requests.get(url, headers=cabeceras, timeout=30)
        r.raise_for_status()
        return r.json()

    def descargar(self):
        ticket = self._pedir(self.BASE + self.ENDPOINT, con_clave=True)
        print(ticket["estado"], ticket["descripcion"])          # 200 exito
        return self._pedir(ticket["datos"], con_clave=False)    # lista de diccionarios

    # --- 2. Limpieza ---
    @staticmethod
    def a_decimal(coord):
        """'394924N' o '025309E' (grados, minutos, segundos + hemisferio) -> decimal."""
        hemisferio = coord[-1]                 # N, S, E o W
        grados = int(coord[:-5])
        minutos = int(coord[-5:-3])
        segundos = int(coord[-3:-1])
        valor = grados + minutos / 60 + segundos / 3600
        return -valor if hemisferio in ("S", "W") else valor

    def a_dataframe(self, estaciones):
        df = pd.DataFrame(estaciones)
        df["latitud"] = df["latitud"].apply(self.a_decimal)
        df["longitud"] = df["longitud"].apply(self.a_decimal)
        df["altitud"] = pd.to_numeric(df["altitud"], errors="coerce")
        return df[self.COLUMNAS]

    # --- 3. Guardado ---
    def guardar(self, df):
        self.ruta_salida.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(self.ruta_salida, sep=";", index=False)
        print("Guardado en", self.ruta_salida)

    # --- Orquestador ---
    def ejecutar(self):
        df = self.a_dataframe(self.descargar())
        print(df.head())
        print(len(df), "estaciones;", df["altitud"].isna().sum(), "sin altitud")
        self.guardar(df)
        return df


if __name__ == "__main__":
    RAIZ = Path(__file__).resolve().parents[3]  # carpeta del repositorio
    DescargadorEstaciones(RAIZ / "data" / "raw" / "aemet" / "estaciones_aemet.csv").ejecutar()