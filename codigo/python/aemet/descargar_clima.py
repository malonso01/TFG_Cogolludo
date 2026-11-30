"""Descarga el clima diario (temperatura y precipitacion) de las estaciones AEMET
asignadas a Cogolludo y a los comparables (tabla municipio_estacion de PostgreSQL)."""
import os
import time
from pathlib import Path

import pandas as pd
import requests
from sqlalchemy import create_engine


class DescargadorClima:
    BASE = "https://opendata.aemet.es/opendata/api"
    ENDPOINT = "/valores/climatologicos/diarios/datos/fechaini/{ini}/fechafin/{fin}/estacion/{idema}"
    COLUMNAS = ["fecha", "indicativo", "nombre", "provincia", "altitud", "tmed", "prec", "tmin", "tmax", "sol"]
    PAUSA = 3  # segundos entre peticiones (AEMET limita las peticiones por minuto)

    def __init__(self, ruta_salida, inicio="2019-01-01", fin="2026-10-31"):
        self.ruta_salida = Path(ruta_salida)
        self.clave = os.environ["AEMET_API_KEY"]
        self.inicio, self.fin = pd.Timestamp(inicio), pd.Timestamp(fin)

    # --- 1. Que estaciones hay que bajar (las que salieron del SQL 09) ---
    def estaciones(self):
        password = os.environ["PGPASSWORD"]
        engine = create_engine(f"postgresql+psycopg://postgres:{password}@localhost:5432/tfg_cogolludo")
        df = pd.read_sql("SELECT DISTINCT indicativo FROM municipio_estacion ORDER BY 1", engine)
        return df["indicativo"].tolist()

    # --- 2. Trozos de 6 meses (limite de AEMET por peticion) ---
    def ventanas(self):
        ventanas, ini = [], self.inicio
        while ini <= self.fin:
            fin = min(ini + pd.DateOffset(months=6) - pd.Timedelta(days=1), self.fin)
            ventanas.append((ini, fin))
            ini = fin + pd.Timedelta(days=1)
        return ventanas

    # --- 3. Peticion con reintentos si AEMET dice "demasiadas peticiones" (429) ---
    def _pedir(self, url, con_clave, intentos=4):
        cabeceras = {"api_key": self.clave} if con_clave else {}
        for n in range(1, intentos + 1):
            r = requests.get(url, headers=cabeceras, timeout=30)
            if r.status_code == 429:
                time.sleep(10 * n)
                continue
            r.raise_for_status()
            return r.json()
        raise RuntimeError(f"Sin respuesta tras {intentos} intentos: {url}")

    def descargar_ventana(self, idema, ini, fin):
        url = self.BASE + self.ENDPOINT.format(
            ini=ini.strftime("%Y-%m-%dT00:00:00UTC"),
            fin=fin.strftime("%Y-%m-%dT23:59:59UTC"),
            idema=idema,
        )
        ticket = self._pedir(url, con_clave=True)             # 1a llamada: el "ticket"
        if ticket["estado"] != 200:                           # p. ej. 404: sin datos ese periodo
            print(f"  {idema} {ini.date()}: {ticket['estado']} {ticket['descripcion']}")
            return pd.DataFrame()
        return pd.DataFrame(self._pedir(ticket["datos"], con_clave=False))   # 2a llamada: los datos

    # --- 4. Guardado (en crudo: la limpieza se hace luego en SQL) ---
    def guardar(self, trozos):
        if not trozos:
            return
        df = pd.concat(trozos, ignore_index=True)
        self.ruta_salida.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(self.ruta_salida, sep=";", index=False)
        print(f"  -> {len(df)} filas guardadas")

    # --- Orquestador ---
    def ejecutar(self):
        trozos = []
        estaciones = self.estaciones()
        for i, idema in enumerate(estaciones, 1):
            print(f"[{i}/{len(estaciones)}] estacion {idema}")
            for ini, fin in self.ventanas():
                df = self.descargar_ventana(idema, ini, fin)
                if not df.empty:
                    trozos.append(df.reindex(columns=self.COLUMNAS))
                time.sleep(self.PAUSA)
            self.guardar(trozos)            # guarda tras cada estacion, por si se corta
        print("Terminado")


if __name__ == "__main__":
    RAIZ = Path(__file__).resolve().parents[3]      # carpeta del repositorio
    DescargadorClima(RAIZ / "data" / "raw" / "aemet" / "clima_diario.csv").ejecutar()
