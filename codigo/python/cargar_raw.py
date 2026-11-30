"""Lee todas las fuentes (BIC, municipios, renta, estaciones AEMET) y las carga en PostgreSQL (tablas raw_*)."""
import os
from pathlib import Path
from abc import ABC, abstractmethod
from dataclasses import dataclass

import pandas as pd
import pdfplumber
from sqlalchemy import create_engine


@dataclass
class Config:
    """Rutas y conexion. Es el unico sitio donde se cambian."""
    base: str = str(Path(__file__).resolve().parents[2])  # carpeta del repositorio (codigo/python/..)
    db_url: str = ""

    def __post_init__(self):
        if not self.db_url:
            password = os.environ["PGPASSWORD"]
            self.db_url = f"postgresql+psycopg://postgres:{password}@localhost:5432/tfg_cogolludo"

    def ruta(self, *partes):
        """data/raw/<tema>/.../<archivo>: datos sin procesar, organizados por tema."""
        return os.path.join(self.base, "data", "raw", *partes)


class Lector(ABC):
    """Cualquier fuente de datos: recibe una ruta y devuelve un DataFrame."""

    def __init__(self, ruta):
        self.ruta = ruta

    @abstractmethod
    def leer(self) -> pd.DataFrame:
        ...


class LectorMunicipios(Lector):
    def leer(self):
        return pd.read_csv(self.ruta, sep=";", dtype={"codigo_ine": str})

class LectorRenta(Lector):
    def leer(self) -> pd.DataFrame:
        return pd.read_csv(self.ruta, sep=";", dtype={"codigo_ine": str})

class LectorEstaciones(Lector):
    def leer(self):
        return pd.read_csv(self.ruta, sep=";", dtype={"indicativo": str})

class LectorClima(Lector):
    """Clima diario en crudo: todo como texto (la limpieza se hace en SQL)."""
    def leer(self):
        return pd.read_csv(self.ruta, sep=";", dtype=str)


class LectorCyL(Lector):
    def leer(self):
        return pd.read_excel(self.ruta)


class LectorCLM(Lector):
    COLUMNAS = ["num", "provincia", "municipio", "denominacion", "categoria", "figura", "fecha"]

    def leer(self):
        filas = []
        with pdfplumber.open(self.ruta) as pdf:
            for pagina in pdf.pages:
                tabla = pagina.extract_table()
                if tabla:
                    filas.extend(tabla)
        df = pd.DataFrame(filas, columns=self.COLUMNAS)
        return df[df["num"] != "Nº"]  # cabeceras repetidas en cada pagina


class LectorMadridPDF(Lector):
    ETIQUETAS = {"BIC", "BIP", "BIC-AUX"}
    # Limites horizontales (x) de cada columna del PDF
    COL_MUNICIPIO = (0, 140)
    COL_SITUACION = (200, 265)
    COL_DENOMINACION = (265, 533)
    COL_CATEGORIA = (533, 668)
    COL_INCOACION = (668, 728)
    COL_DECLARACION = (728, 900)

    @staticmethod
    def _agrupar_lineas(palabras, tol=3):
        """Junta en una linea las palabras que estan a la misma altura."""
        palabras = sorted(palabras, key=lambda w: (w["top"], w["x0"]))
        lineas, actual, ref = [], [], None
        for w in palabras:
            if ref is None or abs(w["top"] - ref) <= tol:
                actual.append(w)
                ref = w["top"] if ref is None else ref
            else:
                lineas.append(sorted(actual, key=lambda x: x["x0"]))
                actual, ref = [w], w["top"]
        if actual:
            lineas.append(sorted(actual, key=lambda x: x["x0"]))
        return lineas

    @staticmethod
    def _texto(palabras, columna):
        x_min, x_max = columna
        return " ".join(w["text"] for w in palabras if x_min <= w["x0"] < x_max)

    def leer(self):
        filas, municipio, ultimo_fue_titulo, fila = [], None, False, None
        with pdfplumber.open(self.ruta) as pdf:
            for n, pagina in enumerate(pdf.pages):
                for linea in self._agrupar_lineas(pagina.extract_words()):
                    if n == 0 and linea[0]["top"] < 115:  # titulo de la pagina 1
                        continue
                    if linea[0]["top"] > 550:             # pie de pagina
                        continue
                    if linea[0]["text"] == "Municipio":   # titulos de columna
                        continue

                    titulo = self._texto(linea, self.COL_MUNICIPIO)
                    datos = [w for w in linea if w["x0"] >= self.COL_MUNICIPIO[1]]

                    if titulo and not datos:              # linea con solo el municipio
                        municipio = f"{municipio} {titulo}" if ultimo_fue_titulo else titulo
                        ultimo_fue_titulo = True
                        continue
                    ultimo_fue_titulo = False

                    etiqueta = [w["text"] for w in datos if w["x0"] < self.COL_SITUACION[0]]
                    if etiqueta and etiqueta[0] in self.ETIQUETAS:   # bien nuevo
                        fila = {
                            "municipio": municipio,
                            "proteccion": etiqueta[0],
                            "situacion": self._texto(datos, self.COL_SITUACION),
                            "denominacion": self._texto(datos, self.COL_DENOMINACION),
                            "categoria": self._texto(datos, self.COL_CATEGORIA),
                            "incoacion": self._texto(datos, self.COL_INCOACION),
                            "declaracion": self._texto(datos, self.COL_DECLARACION),
                        }
                        filas.append(fila)
                    elif fila is not None:                           # segunda linea del bien anterior
                        fila["denominacion"] += " " + self._texto(datos, self.COL_DENOMINACION)
                        fila["categoria"] += " " + self._texto(datos, self.COL_CATEGORIA)
                        fila["declaracion"] += self._texto(datos, self.COL_DECLARACION)

        df = pd.DataFrame(filas)
        for col in ["denominacion", "categoria", "declaracion"]:
            df[col] = df[col].str.strip()
        df["municipio"] = df["municipio"].fillna("Madrid")  # Talleres de Barajas, sin titulo
        return df


class CargadorPostgres:
    def __init__(self, db_url):
        self.engine = create_engine(db_url)

    def cargar(self, df, tabla):
        df.to_sql(tabla, self.engine, if_exists="replace", index=False)
        print(f"{tabla}: {len(df)} filas")


def main():
    cfg = Config()
    fuentes = {
        "raw_bic_clm": LectorCLM(cfg.ruta("municipio", "bic", "BIC_CLM.pdf")),
        "raw_bic_cyl": LectorCyL(cfg.ruta("municipio", "bic", "bic_cyl.xlsx")),
        "raw_bic_madrid_2026": LectorMadridPDF(cfg.ruta("municipio", "bic", "BIC_Madrid_2026.pdf")),
        "raw_municipios": LectorMunicipios(cfg.ruta("municipio", "municipios", "municipios_150km_madrid.csv")),
        "raw_municipios_ccaa": LectorMunicipios(cfg.ruta("municipio", "municipios", "municipios_ccaa_completo.csv")),
        "raw_renta": LectorRenta(cfg.ruta("municipio", "renta", "renta_municipios_2024.csv")),
        "raw_estaciones": LectorEstaciones(cfg.ruta("aemet", "estaciones_aemet.csv")),
        "raw_clima": LectorClima(cfg.ruta("aemet", "clima_diario.csv")),
    }
    cargador = CargadorPostgres(cfg.db_url)
    for tabla, lector in fuentes.items():
        cargador.cargar(lector.leer(), tabla)
    print("Cargado")


if __name__ == "__main__":
    main()