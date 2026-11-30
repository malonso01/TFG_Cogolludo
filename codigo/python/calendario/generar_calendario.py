"""Genera el calendario diario 2019-2026 (data/raw/calendario/calendario.csv).
Variables para los modelos de afluencia: fin de semana, festivos (nacional, Castilla-La Mancha,
Madrid) y puentes. No incluye fiestas locales de cada pueblo (hay que pedirlas al ayuntamiento)."""
from pathlib import Path

import holidays
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]      # carpeta del repositorio
SALIDA = RAIZ / "data" / "raw" / "calendario" / "calendario.csv"
ANIOS = range(2019, 2027)


def main():
    nacional = holidays.Spain(years=ANIOS, language="es")
    castilla_mancha = holidays.Spain(subdiv="CM", years=ANIOS, language="es")
    madrid = holidays.Spain(subdiv="MD", years=ANIOS, language="es")

    dias = pd.date_range("2019-01-01", "2026-12-31", freq="D")
    df = pd.DataFrame({"fecha": dias})
    df["dia_semana"] = df["fecha"].dt.dayofweek            # 0 = lunes ... 6 = domingo
    df["fin_de_semana"] = df["dia_semana"] >= 5
    df["festivo_nacional"] = df["fecha"].dt.date.map(lambda d: d in nacional)
    df["festivo_clm"] = df["fecha"].dt.date.map(lambda d: d in castilla_mancha)
    df["festivo_madrid"] = df["fecha"].dt.date.map(lambda d: d in madrid)
    df["festivo_nombre"] = df["fecha"].dt.date.map(lambda d: castilla_mancha.get(d) or madrid.get(d) or "")

    # Dia de descanso = fin de semana o festivo de Madrid (de donde viene el visitante)
    descanso = df["fin_de_semana"] | df["festivo_madrid"]
    df["es_descanso_madrid"] = descanso
    # Puente: dia laborable entre un festivo y un fin de semana (festivo en martes o jueves)
    fest, finde = df["festivo_madrid"], df["fin_de_semana"]
    df["puente"] = (~descanso) & (
        (fest.shift(1, fill_value=False) & finde.shift(-1, fill_value=False))
        | (fest.shift(-1, fill_value=False) & finde.shift(1, fill_value=False))
    )

    df["mes"] = df["fecha"].dt.month
    df["anio"] = df["fecha"].dt.year
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SALIDA, sep=";", index=False, encoding="utf-8-sig")
    print(f"{SALIDA}: {len(df)} dias, {int(df['festivo_madrid'].sum())} festivos Madrid, {int(df['puente'].sum())} puentes")


if __name__ == "__main__":
    main()
