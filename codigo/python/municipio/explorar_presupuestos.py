"""Paso 1b: enseña filas reales de cada tabla del .accdb y busca Cogolludo.
Uso: python codigo\\python\\municipio\\explorar_presupuestos.py 2023
Genera data\\raw\\presupuestos\\detalle_<ANIO>.txt (pegamelo).
"""
import sys
from pathlib import Path
from access_parser import AccessParser


def ruta_bd(anio, carpeta="data/raw/presupuestos"):
    from pathlib import Path
    for ext in ("accdb", "mdb"):
        p = Path(carpeta) / f"Liquidaciones{anio}.{ext}"
        if p.exists():
            return str(p)
    raise SystemExit(f"No encuentro Liquidaciones{anio}.accdb/.mdb en {carpeta}; descargalo primero")

anio = sys.argv[1] if len(sys.argv) > 1 else "2023"
ruta = Path(ruta_bd(anio))
db = AccessParser(str(ruta))
out = [f"# {ruta.name}", f"access_parser tablas: {sorted(db.catalog)}"]


def filas(t, n=4):
    """Devuelve (nombres_columna, primeras n filas) tanto si t es dict como lista."""
    if isinstance(t, dict):
        cols = list(t.keys())
        total = len(t[cols[0]]) if cols else 0
        return cols, total, [[t[c][i] for c in cols] for i in range(min(n, total))]
    return [], len(t), [list(r.values()) if isinstance(r, dict) else r for r in t[:n]]


for nombre in sorted(db.catalog):
    if nombre.startswith("MSys"):
        continue
    print("leyendo", nombre, flush=True)
    try:
        t = db.parse_table(nombre)
        cols, total, muestra = filas(t)
        out.append(f"\n## {nombre}  ({total} filas)")
        out.append(f"columnas: {cols}")
        for f in muestra:
            out.append(f"  {f}")
        # buscar Cogolludo en cualquier columna de texto
        if isinstance(t, dict):
            for c, vals in t.items():
                for i, v in enumerate(vals):
                    if isinstance(v, str) and "cogolludo" in v.lower():
                        out.append(f"  >>> COGOLLUDO fila {i}: " + str({k: t[k][i] for k in t}))
                        break
    except Exception as e:
        out.append(f"\n## {nombre}: ERROR {e}")

salida = Path(f"data/raw/presupuestos/detalle_{anio}.txt")
salida.write_text("\n".join(map(str, out)), encoding="utf-8")
print("guardado en", salida)
