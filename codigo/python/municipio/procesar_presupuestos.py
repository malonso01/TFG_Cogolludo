"""Paso 2: extrae de las liquidaciones de Hacienda (.accdb) solo los ayuntamientos
de los municipios del TFG y deja CSV pequenos.

Uso (desde la raiz del proyecto):
    python codigo\\python\\municipio\\procesar_presupuestos.py 2022 2023 2024
Entrada : data\\raw\\presupuestos\\Liquidaciones<ANIO>.accdb
          data\\processed\\municipio\\paro_mensual.csv  (lista de codigo_ine a conservar)
Salida  : data\\processed\\municipio\\presupuesto_economica.csv
          data\\processed\\municipio\\presupuesto_funcional.csv

Tablas usadas (esquema CONPREL):
  tb_inventario  codbdgel[:5] = codigo INE del municipio; la entidad principal es la que
                 tiene codente == codbdgel (ayuntamiento, sin organismos autonomos).
  tb_economica   tipreig G/I, cdcta = clasificacion economica,
                 imported = prevision definitiva, importer = obligaciones/derechos reconocidos,
                 importel = pagos/cobros liquidos.
  tb_funcional   cdfgr = politica de gasto/programa, importe = obligaciones reconocidas.
Se guardan capitulos (1 digito) y articulos (2 digitos) en economica, y programas de
hasta 3 digitos (sumados sobre capitulos) en funcional.
"""
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd
from access_parser import AccessParser


def ruta_bd(anio, carpeta="data/raw/presupuestos"):
    from pathlib import Path
    for ext in ("accdb", "mdb"):
        p = Path(carpeta) / f"Liquidaciones{anio}.{ext}"
        if p.exists():
            return str(p)
    raise SystemExit(f"No encuentro Liquidaciones{anio}.accdb/.mdb en {carpeta}; descargalo primero")

RAW = Path("data/raw/presupuestos")
OUT = Path("data/processed/municipio")
ANIOS = [int(a) for a in sys.argv[1:]] or [2022, 2023, 2024]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def clave(x):
    return str(x).strip().rstrip(".")  # '11504.' -> '11504'


def procesar(anio, municipios):
    db = AccessParser(ruta_bd(anio))

    inv = db.parse_table("tb_inventario")
    ente_ine = {}
    nombre = {}
    for cod, ente, idente, nom in zip(inv["codbdgel"], inv["codente"], inv["idente"], inv["nombreppal"]):
        ine = str(cod)[:5]
        if ine in municipios and str(cod).strip() == str(ente).strip() and str(cod).strip()[5:7] == "AA":
            ente_ine[clave(idente)] = ine
            nombre[ine] = str(nom).strip()
    print(f"{anio}: {len(ente_ine)} ayuntamientos encontrados de {len(municipios)}", flush=True)

    eco = db.parse_table("tb_economica")
    filas = []
    for idente, tip, cta, ip, ir, il in zip(
        eco["idente"], eco["tipreig"], eco["cdcta"], eco["imported"], eco["importer"], eco["importel"]
    ):
        ine = ente_ine.get(clave(idente))
        if ine is None:
            continue
        c = str(cta).strip()
        if len(c) <= 2 and "." not in c:
            filas.append((ine, anio, str(tip).strip(), c, num(ip), num(ir), num(il)))
    df_e = pd.DataFrame(filas, columns=["codigo_ine", "anio", "tipo", "cuenta", "prevision", "reconocido", "liquido"])
    del eco

    fun = db.parse_table("tb_funcional")
    acum = defaultdict(float)
    for idente, prog, imp in zip(fun["idente"], fun["cdfgr"], fun["importe"]):
        ine = ente_ine.get(clave(idente))
        if ine is None:
            continue
        p = str(prog).strip()
        if len(p) <= 3:
            acum[(ine, p)] += num(imp)
    df_f = pd.DataFrame(
        [(i, anio, p, v) for (i, p), v in acum.items()], columns=["codigo_ine", "anio", "programa", "gasto_reconocido"]
    )
    return df_e, df_f, nombre


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    municipios = set(pd.read_csv(OUT / "paro_mensual.csv", sep=";", dtype={"codigo_ine": str})["codigo_ine"].str.zfill(5))
    todo_e, todo_f = [], []
    for a in ANIOS:
        e, f, _ = procesar(a, municipios)
        todo_e.append(e)
        todo_f.append(f)
    pd.concat(todo_e).to_csv(OUT / "presupuesto_economica.csv", sep=";", index=False)
    pd.concat(todo_f).to_csv(OUT / "presupuesto_funcional.csv", sep=";", index=False)
    e = pd.concat(todo_e)
    c = e[e.codigo_ine == "19092"]
    print("\nCogolludo (19092), gasto reconocido por capitulo:")
    print(c[(c.tipo == "G") & (c.cuenta.str.len() == 1)].pivot_table(index="cuenta", columns="anio", values="reconocido"))
