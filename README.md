# TFG_Cogolludo
TFG - Análisis del potencial turístico de Cogolludo (Guadalajara) mediante clustering K-Means, SARIMA, Random Forest y LSTM con Transfer Learning

## Estructura
- `data/raw/` datos **sin procesar**, tal como se descargan, organizados por tema:
  - `municipio/` (con `municipios/`, `bic/` y `renta/`)
  - `aemet/` (estaciones y clima diario)
- `data/processed/` datos **ya procesados** (exportados desde PostgreSQL), con los mismos temas.
- `codigo/python/` extracción y carga (una subcarpeta por tema, más `cargar_raw.py` y `exportar_procesados.py`).
- `codigo/sql/` transformaciones en SQL por tema. Los números marcan el orden global de ejecución (00 a 09).
- `notebooks/` análisis (K-Means).
- `docs/` diario de trabajo.

## Cómo reproducirlo
1. Crear la base de datos `tfg_cogolludo` en PostgreSQL y definir la variable de entorno `PGPASSWORD`.
2. Descargar los datos: `codigo/python/municipio/codigo_municipios_150km.py`, `codigo/python/municipio/descargar_renta.py`, `codigo/python/aemet/descargar_estaciones.py` y `codigo/python/aemet/descargar_clima.py` (los de AEMET necesitan la variable `AEMET_API_KEY`).
3. Cargar a PostgreSQL: `python codigo/python/cargar_raw.py`.
4. Ejecutar los scripts de `codigo/sql/` en orden numérico (primero `municipio/`, luego `aemet/`).
5. Exportar lo procesado: `python codigo/python/exportar_procesados.py`.
6. Abrir `notebooks/kmeans.ipynb`.
