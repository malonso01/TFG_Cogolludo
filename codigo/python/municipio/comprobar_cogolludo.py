"""Busca Cogolludo (INE 19092) en tb_inventario de cada ano, sin filtros.
Uso: python codigo\\python\\municipio\\comprobar_cogolludo.py 2022 2023 2024
"""
import sys
from access_parser import AccessParser


def ruta_bd(anio, carpeta="data/raw/presupuestos"):
    from pathlib import Path
    for ext in ("accdb", "mdb"):
        p = Path(carpeta) / f"Liquidaciones{anio}.{ext}"
        if p.exists():
            return str(p)
    raise SystemExit(f"No encuentro Liquidaciones{anio}.accdb/.mdb en {carpeta}; descargalo primero")

for anio in sys.argv[1:] or ["2022", "2023", "2024"]:
    db = AccessParser(ruta_bd(anio))
    t = db.parse_table("tb_inventario")
    print(f"\n== {anio}: {len(t['codbdgel'])} entidades en inventario")
    n = 0
    for i, cod in enumerate(t["codbdgel"]):
        nom = str(t["nombreppal"][i]) + " | " + str(t["nombreente"][i])
        if str(cod).startswith("19092") or "cogolludo" in nom.lower():
            n += 1
            print({k: str(t[k][i]).strip() for k in t})
    if not n:
        print("   Cogolludo NO aparece en el inventario de este ano")
    # cuantos municipios de Guadalajara hay
    gu = {str(c)[:5] for c in t["codbdgel"] if str(c).startswith("19")}
    print(f"   municipios de Guadalajara en el inventario: {len(gu)}")
