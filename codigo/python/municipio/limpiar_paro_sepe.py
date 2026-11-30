"""Une los Excel mensuales del SEPE (data/raw/municipio/paro/) en una sola tabla larga:
una fila por municipio y mes, solo de los municipios de v_kmeans.
Salida: data/processed/municipio/paro_mensual.csv

Reglas (no se inventa nada):
 - El SEPE pone "<5" cuando hay menos de 5 personas (secreto estadistico) y deja la celda
   vacia en otros casos: ambos quedan como vacio (NULL), no como 0. paro_censurado = True
   marca los meses en que el TOTAL de paro es "<5".
 - El mes y el año salen del nombre del fichero (PROVINCIA_MMAA.xls). El SEPE puso mal el nombre de
   SORIA, TOLEDO y VALLADOLID de enero y febrero de 2024 (0142 y 0242): se corrigen a 0124 y 0224.
Necesita: pip install python-calamine"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]      # carpeta del repositorio
ENTRADA = RAIZ / "data" / "raw" / "municipio" / "paro"
KMEANS = RAIZ / "data" / "processed" / "municipio" / "v_kmeans.csv"
SALIDA = RAIZ / "data" / "processed" / "municipio" / "paro_mensual.csv"

COLS_PARO = {2: "paro_total", 9: "paro_agricultura", 10: "paro_industria",
             11: "paro_construccion", 12: "paro_servicios", 13: "paro_sin_empleo_anterior"}


def numero(serie):
    """'<5', vacios y espacios -> NaN; el resto, numero."""
    return pd.to_numeric(serie.astype(str).str.strip(), errors="coerce")


def hoja_a_tabla(df, columnas):
    df = df[pd.to_numeric(df[0], errors="coerce").notna()].copy()     # solo filas de municipio
    out = pd.DataFrame({"codigo_ine": df[0].astype(float).astype(int).astype(str).str.zfill(5)})
    for idx, nombre in columnas.items():
        out[nombre] = numero(df[idx])
        if nombre.endswith("_total"):
            out[nombre + "_censurado"] = df[idx].astype(str).str.strip().eq("<5")
    return out


def main():
    validos = set(pd.read_csv(KMEANS, sep=";", dtype={"codigo_ine": str})["codigo_ine"])
    trozos, fallos = [], []
    ficheros = sorted(ENTRADA.glob("*.xls"))
    for i, f in enumerate(ficheros, 1):
        try:
            mmaa = f.stem.rsplit("_", 1)[1]
            mes, aa = int(mmaa[:2]), int(mmaa[2:])
            if aa > 26:                      # el SEPE escribio mal 2 nombres (0142, 0242): año con cifras cambiadas
                aa = int(mmaa[3] + mmaa[2])
            anio = 2000 + aa
            hojas = pd.read_excel(f, sheet_name=None, header=None, engine="calamine", dtype=object)
            paro = hoja_a_tabla(hojas["PARO"], COLS_PARO)
            contr = hoja_a_tabla(hojas["CONTRATOS"], {2: "contratos_total"}).drop(columns="contratos_total_censurado")
            t = paro.merge(contr, on="codigo_ine", how="left")
            t = t[t["codigo_ine"].isin(validos)]
            t.insert(1, "anio", anio)
            t.insert(2, "mes", mes)
            trozos.append(t)
        except Exception as e:
            fallos.append((f.name, str(e)[:80]))
        if i % 100 == 0:
            print(f"  {i}/{len(ficheros)}")
    df = pd.concat(trozos, ignore_index=True).sort_values(["codigo_ine", "anio", "mes"])
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SALIDA, sep=";", index=False, encoding="utf-8-sig")
    print(f"{SALIDA}: {len(df)} filas, {df['codigo_ine'].nunique()} municipios, "
          f"de {df.sort_values(['anio', 'mes']).iloc[0][['anio', 'mes']].astype(int).tolist()} "
          f"a {df.sort_values(['anio', 'mes']).iloc[-1][['anio', 'mes']].astype(int).tolist()} (año, mes)")
    print("Ficheros con fallo:", fallos if fallos else "ninguno")
    cog = df[df["codigo_ine"] == "19092"]
    print("\nCogolludo (primeros y ultimos meses):")
    print(cog[["anio", "mes", "paro_total", "contratos_total"]].iloc[[0, 1, 2, -3, -2, -1]].to_string(index=False))


if __name__ == "__main__":
    main()
