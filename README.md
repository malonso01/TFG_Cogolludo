# TFG Cogolludo — Dinamización económica y turística de un municipio de la España vaciada

Trabajo Fin de Grado (modalidad consultoría, datos reales) del Grado en Business Analytics (UFV).
Analiza el potencial turístico y económico de **Cogolludo (Guadalajara, INE 19092)** comparándolo con
municipios similares en un radio de 150 km de Madrid.

## Pipeline

```
Descarga (Python) -> raw_* en PostgreSQL (carga) -> transformaciones (SQL) -> vistas v_* -> modelos (Python / Jupyter)
```

Se sigue un enfoque **ELT**: Python extrae y carga los datos tal cual (`raw_*`); SQL limpia y transforma.

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `codigo/python/` | Descarga, limpieza e imputación, carga a PostgreSQL. Subcarpetas `municipio/`, `aemet/`, `calendario/` |
| `codigo/sql/` | Transformaciones en SQL. `municipio/` y `aemet/`; el número del fichero marca el orden global (00-19) |
| `codigo/sql/consultas/` | `consultas_demo.sql`: consultas de ejemplo para ver los datos |
| `data/raw/` | Datos sin modificar, tal como se descargan |
| `data/processed/` | Datos procesados (exportados desde PostgreSQL) |
| `notebooks/` | K-Means (`kmeans_v2.ipynb`) |
| `docs/er/` | Diagramas entidad-relación (A: base, B: tablas nuevas) en `.png`, `.svg` y `.mmd` |
| `airflow/dags/` | Esbozo de orquestación (opcional, no necesario para reproducir) |

## Fuentes de datos

| Tema | Fuente | Carpeta / tabla |
|---|---|---|
| Municipios, distancias, patrimonio (BIC) | INE y registros BIC de Castilla-La Mancha, Castilla y León y Madrid | `municipios_final`, `bic_unificado` |
| Renta | INE (renta neta media por persona, 2024) | `raw_renta` |
| Población y demografía | INE (padrón, ADRH) | `raw_padron`, `raw_demografia` |
| Empleo | SEPE (paro y contratos por municipio) | `raw_paro_completo` |
| Presupuestos municipales | Ministerio de Hacienda (CONPREL) | `raw_presupuesto_*` |
| Empresas | INE-DIRCE | `raw_dirce` |
| Interés turístico | Google Trends | `raw_trends`, `raw_trends_relativo` |
| Oferta (alojamiento, restauración, patrimonio) | OpenStreetMap (ODbL, © OpenStreetMap contributors) | `raw_osm_oferta` |
| Reseñas | Google Places API (New), clave propia | `raw_resenas_sitios`, `raw_resenas_textos` |
| Clima | AEMET OpenData | `raw_clima`, `clima_*` |
| Tráfico | Informes de IMD (PDF) transcritos a CSV | `raw_trafico` |
| Calendario | Festivos y eventos | `data/raw/calendario/` |

## Requisitos

- Python 3.11+ con `pandas`, `sqlalchemy`, `psycopg2`, `requests`, `scikit-learn`, `jupyter`
- PostgreSQL 17 (base de datos `tfg_cogolludo`)

### Variables de entorno (nunca se suben claves al repositorio)

| Variable | Para qué |
|---|---|
| `PGPASSWORD` o `TFG_DB_URL` | Conexión a PostgreSQL |
| `AEMET_API_KEY` | Descarga de clima |
| `GOOGLE_PLACES_KEY` | Descarga de reseñas |

## Cómo reproducirlo

1. Crear la base de datos `tfg_cogolludo` y definir las variables de entorno.
2. **Descargar** los datos con los scripts `descargar_*.py` de `codigo/python/` (municipios, renta, padrón, demografía,
   altitud, paro SEPE, presupuestos, DIRCE, OSM, reseñas, clima).
3. **Limpiar e imputar** donde proceda: `limpiar_padron.py`, `limpiar_paro_sepe.py`, `imputar_paro.py`,
   `procesar_presupuestos.py`, `imputar_presupuesto.py`. Los valores estimados se marcan con `imputado = true`.
4. **Cargar** a PostgreSQL: `codigo/python/cargar_raw.py` y `codigo/python/municipio/cargar_todo.py`
   (paro, presupuestos, DIRCE, tráfico, OSM y reseñas).
5. **Transformar**: ejecutar los SQL de `codigo/sql/` en orden numérico (00 a 19, mezclando `municipio/` y `aemet/`).
6. **Exportar** lo procesado: `python codigo/python/exportar_procesados.py`.
7. **Modelar**: abrir `notebooks/kmeans_v2.ipynb`.
8. Para explorar los datos: `codigo/sql/consultas/consultas_demo.sql`.

## Datos que no están en el repositorio

Por tamaño o por licencia se excluyen (ver `.gitignore`) y se regeneran con los scripts:
- Padrón en bruto (`demografia_adrh.csv`, ~450 MB) y `padron_municipios.csv`.
- Ficheros Excel del SEPE (`descargar_paro_sepe.py`).
- Bases de presupuestos de Hacienda en bruto (`.mdb`/`.accdb`, `descargar_presupuestos.py`).
- Respuestas JSON en bruto de Google Places.

## Modelos

| # | Modelo | Estado |
|---|---|---|
| 1 | K-Means (k=3) para agrupar municipios comparables | Hecho (`kmeans_v2.ipynb`) |
| 2 | SARIMAX frente a regresión lineal y naive estacional | Previsto |
| 3 | Random Forest + SHAP frente a Ridge | Previsto |
| 4 | Prophet | Previsto |
| 5 | Análisis de picos de eventos | Previsto |
| 6 | Simulación de escenarios | Previsto |
| 7 | Text mining y BERT sobre reseñas | Previsto |
| 8 | LSTM con Transfer Learning | Previsto, riesgo alto |

## Limitaciones conocidas

- No existe una variable objetivo de visitantes por municipio; se usan proxies (Google Trends, reseñas, paro, tráfico, presupuestos, empresas, OSM).
- Presupuestos reales de Cogolludo solo disponibles para 2015-2016; el resto está imputado.
- OpenStreetMap es colaborativo y puede estar incompleto en pueblos pequeños.
- Tráfico solo para 2023-2024 y transcrito desde PDF.
- Las reseñas de Google Places se limitan a 5 por sitio.

## Uso de IA

Se declara en el apartado de contribuciones (CRediT) de la memoria.
