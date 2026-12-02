import os
import time

import pandas as pd
import requests

BASE = "https://opendata.aemet.es/opendata/api"
ESTACIONES = ["3103", "3209Y", "3140Y"]        # las 3 de Cogolludo
INI, FIN = "2024-01-01T00:00:00UTC", "2024-01-31T23:59:59UTC"


def pedir(url, clave=None):
    cabeceras = {"api_key": clave} if clave else {}
    r = requests.get(url, headers=cabeceras, timeout=30)
    r.raise_for_status()
    return r.json()


def diario(idema, clave):
    url = f"{BASE}/valores/climatologicos/diarios/datos/fechaini/{INI}/fechafin/{FIN}/estacion/{idema}"
    ticket = pedir(url, clave)
    print(idema, ticket["estado"], ticket["descripcion"])
    if ticket["estado"] != 200:
        return pd.DataFrame()
    return pd.DataFrame(pedir(ticket["datos"]))


def main():
    clave = os.environ["AEMET_API_KEY"]
    for idema in ESTACIONES:
        df = diario(idema, clave)
        if df.empty:
            continue
        print(len(df), "dias; columnas:", list(df.columns))
        # cuantos dias tienen dato en cada variable que nos interesa
        for col in ["tmed", "prec", "sol"]:
            if col in df.columns:
                print(f"  {col}: {df[col].notna().sum()} dias con dato")
            else:
                print(f"  {col}: la estacion NO la mide")
        time.sleep(3)                           # para no pasarnos del limite por minuto


if __name__ == "__main__":
    main()