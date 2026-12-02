"""Diagnostico: por que hay varias entidades por municipio en Hacienda.
Uso: python codigo\\python\\municipio\\diagnosticar_duplicados.py 2023 05002 40063 19185
"""
import sys
from pathlib import Path
from access_parser import AccessParser

anio = int(sys.argv[1])
codigos = sys.argv[2:] or ["05002", "40063"]
carpeta = Path("data/raw/presupuestos")
ruta = next((p for e in (".accdb", ".mdb") for p in carpeta.rglob(f"*{anio}*{e}")), None)
if ruta is None:
    raise SystemExit("no encuentro la BD de ese año")
db = AccessParser(str(ruta))
inv = db.parse_table("tb_inventario")
eco = db.parse_table("tb_economica")
tot = {}
for idente, tip, cta, imp in zip(eco["idente"], eco["tipreig"], eco["cdcta"], eco["importer"]):
    if str(tip).strip() == "G" and str(cta).strip() == "1":
        k = str(idente).strip().rstrip(".")
        tot[k] = tot.get(k, 0) + (float(imp) if imp not in (None, "") else 0)
cols = list(inv.keys())
for i in range(len(inv["codbdgel"])):
    if str(inv["codbdgel"][i])[:5] in codigos:
        fila = {c: inv[c][i] for c in cols}
        k = str(fila["idente"]).strip().rstrip(".")
        print(fila, "| gasto cap.1 reconocido:", tot.get(k))
