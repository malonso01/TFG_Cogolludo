"""Rellena octubre y noviembre de 2025 (paginas SEPE caidas, 404) con la media de ese ano.

Para cada municipio, cada variable numerica de oct-nov 2025 = media de sus meses
disponibles de 2025 (ene-sep y dic). Las filas nuevas llevan imputado=True.
Nota: la media ignora la estacionalidad; es una aproximacion declarada, no un dato real.

Uso: python codigo\\python\\municipio\\imputar_paro.py
Entrada : data\\processed\\municipio\\paro_mensual.csv  (no se modifica)
Salida  : data\\processed\\municipio\\paro_mensual_completo.csv
"""
import pandas as pd

D = "data/processed/municipio/"
df = pd.read_csv(D + "paro_mensual.csv", sep=";", dtype={"codigo_ine": str})
df["imputado"] = False
num = ["paro_total", "paro_agricultura", "paro_industria", "paro_construccion",
       "paro_servicios", "paro_sin_empleo_anterior", "contratos_total"]

media = df[df.anio == 2025].groupby("codigo_ine")[num].mean().round(1)
faltan = [(2025, 10), (2025, 11)]
nuevas = []
for anio, mes in faltan:
    assert not ((df.anio == anio) & (df.mes == mes)).any(), "ese mes ya existe"
    n = media.reset_index()
    n["anio"], n["mes"] = anio, mes
    n["paro_total_censurado"] = False
    n["imputado"] = True
    nuevas.append(n)

out = pd.concat([df] + nuevas, ignore_index=True)[list(df.columns)]
out = out.sort_values(["codigo_ine", "anio", "mes"]).reset_index(drop=True)
out.to_csv(D + "paro_mensual_completo.csv", sep=";", index=False)
print(len(df), "->", len(out), "filas;", out.imputado.sum(), "imputadas;",
      out.groupby(["anio", "mes"]).size().loc[[(2025, 9), (2025, 10), (2025, 11), (2025, 12)]].to_dict())
