"""DAGs de Airflow del TFG Cogolludo (esqueleto; cada tarea llama a un script ya existente).

  tfg_cogolludo_mensual   ELT completo: descargar -> limpiar/imputar -> cargar en PostgreSQL
                          -> vistas SQL -> notebook de K-Means. Se ejecuta cada mes.
  tfg_resenas_snapshot    Foto unica de resenas (Google Places + Tripadvisor). Solo manual:
                          cada ejecucion gasta cuota de las APIs.

Requisitos : Airflow 2.x (p. ej. en Docker), la carpeta del proyecto montada en PROYECTO,
             y las variables de entorno PGPASSWORD, AEMET_API_KEY, GOOGLE_PLACES_KEY,
             TRIPADVISOR_KEY definidas en el entorno de Airflow (NUNCA en este archivo).
Estado     : escrito sin ejecutar. Probarlo con `airflow dags test tfg_cogolludo_mensual`.
Nota       : Google Trends no se automatiza aqui (se obtuvo por navegador); su CSV se
             trata como fuente estatica en data/raw/trends.
"""
from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup

PROYECTO = "/opt/airflow/proyecto"  # cambia si montas la carpeta en otra ruta
PY = f"cd {PROYECTO} && python"
PSQL = f'cd {PROYECTO} && psql -h localhost -U postgres -d tfg_cogolludo -v ON_ERROR_STOP=1 -f'
MUN = "codigo/python/municipio"
SQL = "codigo/sql/municipio"

args = {"owner": "miguel", "retries": 1}


def tarea(task_id, comando):
    return BashOperator(task_id=task_id, bash_command=comando)


with DAG(
    "tfg_cogolludo_mensual",
    description="ELT de datos de Cogolludo y municipios comparables",
    start_date=datetime(2026, 12, 1),
    schedule="@monthly",
    catchup=False,
    default_args=args,
    tags=["tfg", "cogolludo"],
) as dag:
    with TaskGroup("calendario") as g_cal:
        tarea("generar_calendario", f"{PY} codigo/python/calendario/generar_calendario.py")

    with TaskGroup("clima") as g_clima:
        tarea("descargar_clima", f"{PY} codigo/python/aemet/descargar_clima.py")

    with TaskGroup("paro") as g_paro:
        d = tarea("descargar_sepe", f"{PY} {MUN}/descargar_paro_sepe.py")
        l = tarea("limpiar", f"{PY} {MUN}/limpiar_paro_sepe.py")
        i = tarea("imputar_oct_nov_2025", f"{PY} {MUN}/imputar_paro.py")
        c = tarea("cargar_postgres", f"{PY} {MUN}/cargar_paro.py")
        d >> l >> i >> c

    with TaskGroup("presupuestos") as g_pres:
        d = tarea("descargar_hacienda", f"{PY} {MUN}/descargar_presupuestos.py 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024")
        p = tarea("procesar", f"{PY} {MUN}/procesar_presupuestos.py 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024")
        i = tarea("imputar_huecos", f"{PY} {MUN}/imputar_presupuesto.py")
        c = tarea("cargar_postgres", f"{PY} {MUN}/cargar_presupuestos.py")
        d >> p >> i >> c

    with TaskGroup("empresas_y_alojamientos") as g_emp:
        tarea("dirce_ine", f"{PY} {MUN}/descargar_dirce.py")
        tarea("alojamientos_clm", f"{PY} {MUN}/descargar_alojamientos.py")

    with TaskGroup("trafico") as g_traf:
        tarea("cargar_imd", f"{PY} {MUN}/cargar_trafico.py")

    with TaskGroup("vistas_sql") as g_sql:
        v1 = tarea("paro", f"{PSQL} {SQL}/17_paro.sql")
        v2 = tarea("trafico", f"{PSQL} {SQL}/18_trafico.sql")
        v3 = tarea("presupuesto", f"{PSQL} {SQL}/19_presupuesto.sql")
        v1 >> v2 >> v3

    modelo = tarea(
        "kmeans_notebook",
        f"cd {PROYECTO} && jupyter nbconvert --to notebook --execute notebooks/kmeans.ipynb "
        "--output kmeans_ejecutado.ipynb",
    )

    [g_cal, g_clima, g_paro, g_pres, g_emp, g_traf] >> g_sql >> modelo


with DAG(
    "tfg_resenas_snapshot",
    description="Foto unica de resenas por API. Solo manual (gasta cuota).",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    default_args=args,
    tags=["tfg", "resenas", "manual"],
) as dag_resenas:
    tarea("descargar_resenas", f"{PY} {MUN}/descargar_resenas.py --todos")
