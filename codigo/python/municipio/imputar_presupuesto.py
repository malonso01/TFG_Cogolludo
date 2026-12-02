"""Completa los huecos del presupuesto municipal (capitulos de gasto e ingreso) 2015-2024.

Metodo (aproximacion declarada, NO dato real):
  Para un municipio sin dato en el ano y, se toma su ano observado mas cercano y0 y se
  multiplica por el factor de crecimiento mediano del gasto (o ingreso) total entre y0 e y,
  calculado con los municipios del mismo tamano (<5.000 o >=5.000 hab) que SI tienen
  ambos anos. Cada fila imputada lleva imputado=True, el ano base y el factor usado.
Solo se imputan capitulos (cuenta de 1 digito); articulos y funcional no se imputan.

Uso: python codigo\\python\\municipio\\imputar_presupuesto.py
Entrada : data\\processed\\municipio\\presupuesto_economica.csv, padron_serie_municipios.csv, paro_mensual.csv
Salida  : data\\processed\\municipio\\presupuesto_capitulos_completo.csv
"""
import numpy as np
import pandas as pd

D = "data/processed/municipio/"
ANIOS = list(range(2015, 2025))
e = pd.read_csv(D + "presupuesto_economica.csv", sep=";", dtype={"codigo_ine": str, "cuenta": str})
e["codigo_ine"] = e["codigo_ine"].str.zfill(5)
cap = e[e.cuenta.str.len() == 1].copy()
cap["cuenta"] = cap["cuenta"].str.strip()

pad = pd.read_csv(D + "padron_serie_municipios.csv", sep=";", dtype={"codigo_ine": str})
pad = pad[pad.anio <= 2024].sort_values("anio").groupby("codigo_ine").poblacion.last()
muni = set(pd.read_csv(D + "paro_mensual.csv", sep=";", dtype={"codigo_ine": str}, usecols=["codigo_ine"])["codigo_ine"].str.zfill(5))
grande = (pad >= 5000).reindex(sorted(muni)).fillna(False)

# totales por municipio, ano y tipo (G/I)
tot = cap.groupby(["codigo_ine", "anio", "tipo"]).reconocido.sum().unstack("anio")


def factor(tipo, y0, y, es_grande):
    t = tot.xs(tipo, level="tipo")[[y0, y]].dropna()
    t = t[(t[y0] > 0) & (t[y] > 0)]
    t = t[grande.reindex(t.index).fillna(False) == es_grande]
    return float(np.median(t[y] / t[y0])) if len(t) >= 10 else np.nan


cache, nuevas = {}, []
obs = cap.groupby("codigo_ine").anio.apply(lambda s: sorted(set(s)))
for ine in sorted(muni):
    vistos = obs.get(ine, [])
    if not vistos:
        continue
    for y in ANIOS:
        if y in vistos:
            continue
        y0 = min(vistos, key=lambda a: (abs(a - y), a))
        base = cap[(cap.codigo_ine == ine) & (cap.anio == y0)]
        for tipo in ("G", "I"):
            k = (tipo, y0, y, bool(grande[ine]))
            if k not in cache:
                cache[k] = factor(*k)
            f = cache[k]
            b = base[base.tipo == tipo]
            if np.isnan(f) or b.empty:
                continue
            for _, r in b.iterrows():
                nuevas.append((ine, y, tipo, r.cuenta, r.prevision * f, r.reconocido * f, r.liquido * f, True, y0, round(f, 3)))

imp = pd.DataFrame(nuevas, columns=["codigo_ine", "anio", "tipo", "cuenta", "prevision", "reconocido", "liquido",
                                    "imputado", "anio_base", "factor"])
real = cap.assign(imputado=False, anio_base=cap.anio, factor=1.0)
out = pd.concat([real, imp], ignore_index=True).sort_values(["codigo_ine", "anio", "tipo", "cuenta"])
out.to_csv(D + "presupuesto_capitulos_completo.csv", sep=";", index=False)

print(len(real), "filas reales +", len(imp), "imputadas;", out.codigo_ine.nunique(), "municipios")
c = out[(out.codigo_ine == "19092")].groupby(["anio", "tipo"]).agg(total=("reconocido", "sum"), imp=("imputado", "max")).unstack("tipo")
print("\nCogolludo (G = gasto, I = ingreso, EUR):\n", c.round(0).to_string())
