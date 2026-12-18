# Plan del manuscrito de PhenoSensing

Estado al 2026-12-17. Formato objetivo: artículo tipo Application de Methods in Ecology and
Evolution. Revisar en las instrucciones para autores vigentes el límite de palabras y el
formato del resumen antes de escribir; aquí no se verificaron.

## Contenido de la carpeta

| Ruta | Qué es |
|---|---|
| `main.tex` | esqueleto del manuscrito; lo pendiente va en `\falta{}` |
| `tables/feature_comparison.tex` | tabla comparativa de funciones (9 herramientas) |
| `refs.bib` | referencias copiadas de `docs/methods.md`, sin verificar contra Crossref |
| `analysis/` | scripts que producen los resultados |
| `results/` | tablas de salida de los scripts |
| `figures/` | figuras de salida de los scripts |

Compilar con `latexmk -pdf main.tex`.

## Tabla comparativa: qué dice y de dónde sale

Las columnas de las otras herramientas se llenaron el 2026-12-17 leyendo código fuente,
manuales y documentación. No se leyeron los artículos de phenofit, npphen ni greenbrown.

Funciones que no aparecen en ninguna otra herramienta revisada:

- ventana móvil de varios años para las métricas;
- error de ajuste separado por fenofase;
- incertidumbre de las métricas por bootstrap.

Funciones que otras herramientas cubren mejor:

- phenofit: 8 decodificadores de calidad, 5 funciones de repesado, varias temporadas por año;
- FORCE: 39 métricas;
- DATimeS: más de 25 métodos de reconstrucción.

Corrección a lo que dice hoy el README: el manejo por píxel del cruce de año no es exclusivo
de PhenoSensing. FORCE fija el inicio del año fenológico por píxel con una transformada polar,
TIMESAT 4 asigna cada temporada al año de su máximo, y el código de Aus_phenology usa
estadística circular. El aporte defendible es el método (primer armónico anual, rotación antes
de extraer, sobre un compuesto de varios años) y su disponibilidad en una librería de Python
sobre xarray.

Celdas sin determinar: escalado de DATimeS, error de ajuste de DATimeS, cruce de año en
DATimeS, pruebas de DATimeS. Su manual está tras registro.

Fuentes:

- phenofit: <https://github.com/eco-hydro/phenofit> (R/, NAMESPACE, README), CRAN DESCRIPTION
- npphen: <https://github.com/labGRS/npphen> (R/, NAMESPACE, NEWS), CRAN DESCRIPTION
- greenbrown: <https://github.com/r-forge/greenbrown>, <http://greenbrown.r-forge.r-project.org>
- TIMESAT 4: <https://github.com/TIMESAT/TIMESAT-Documentation>,
  <https://github.com/TIMESAT/TIMESAT-CLI>, <https://pypi.org/project/timesat/>
- FORCE: <https://github.com/davidfrantz/force> (parameter_TSA.prm),
  <https://force-eo.readthedocs.io>
- DATimeS: <https://pmc.ncbi.nlm.nih.gov/articles/PMC7613385>, <https://artmotoolbox.com>
- Phenolopy: <https://github.com/lewistrotter/PhenoloPy> (scripts/phenolopy.py)
- xr_phenology: <https://github.com/digitalearthafrica/deafrica-sandbox-notebooks>
  (Tools/deafrica_tools/temporal.py), <https://github.com/GeoscienceAustralia/dea-notebooks>

## Resultados en desarrollo

### 1. Cruce de año en parcelas con regímenes mezclados (hecho, preliminar)

`analysis/01_phase_anchoring_plots.py`, sobre las 1.082 parcelas de Parcelas-CL
(`Biodiversity_Chile/data/derived/obs_center_unified.parquet`). kNDVI del píxel central,
reconstrucción lineal, extracción por umbral. Falla = temporada de más de 300 días.

| Régimen (máximo del armónico) | n | north | south | auto |
|---|---|---|---|---|
| verano (ene-mar) | 103 | 0,971 | 0,068 | 0,097 |
| invierno | 140 | 0,000 | 0,857 | 0,000 |
| primavera | 556 | 0,029 | 0,424 | 0,018 |
| verano (dic) | 43 | 0,628 | 0,116 | 0,047 |
| todas las estacionales | 842 | 0,170 | 0,437 | 0,026 |

240 parcelas quedan marcadas como aseasonales y fuera de la tabla.

Falta: revisar las 22 parcelas que fallan con `auto`; repetir con la ventana de 5 por 5 y con
otro índice; justificar el umbral de 300 días o reemplazarlo por un criterio menos arbitrario;
decidir si 240 aseasonales es razonable para el umbral de fuerza 0,15.

### 2. Recuperación en series simuladas (por hacer, sin datos externos)

Curvas con SOS, POS y EOS conocidos, más ruido, huecos y valores negativos tipo nube. Sesgo y
error por par reconstrucción y extracción. Es la validación con verdad conocida.

### 3. Reproducibilidad (por hacer, datos locales)

Invariancia al orden de las observaciones y a días repetidos, sobre las muestras incluidas y
las parcelas. Ya hay pruebas en `tests/test_periodicity.py`; falta la cifra para el texto.

### 4. Concordancia con phenofit (por hacer, requiere instalar)

Mismas series por ambas implementaciones. El entorno R local no tiene phenofit instalado.

### 5. Error por fenofase frente a composición (por hacer, datos locales)

`interannual_stability.parquet` y las tablas de composición ya existen en Biodiversity_Chile.
Antes de usarlo, acordar qué queda para el manuscrito de biodiversidad.

### 6. Anomalías frente a perturbaciones mapeadas (por decidir)

Hay productos de LandTrendr y MapBiomas en Biodiversity_Chile. Demostración secundaria.

## Qué se puede hacer con lo local y qué no

| Tarea | Local ahora | Bloqueo |
|---|---|---|
| 1 cruce de año | sí, hecho | |
| 2 series simuladas | sí | |
| 3 reproducibilidad | sí | |
| 5 fenofase y composición | sí | decisión de reparto con el otro manuscrito |
| 6 anomalías | sí, por explorar | |
| 4 concordancia con phenofit | no | instalar phenofit en el entorno R |
| caso ráster con Dask (SIF Chile, 0,5 GB) | no | datos en pop-os, sin acceso configurado |
| notebook de Earth Engine | no | cuenta y autenticación |
| medición del camino compilado | parcial | reunir numba y las demás dependencias en un entorno |

## Pendientes del software antes de enviar

- Integración continua en rojo desde mayo; confirmar que los goldens regenerados la arreglan.
- Publicar en PyPI (el nombre `phenosensing` está libre), etiqueta de versión, DOI de archivo.
- `CITATION.cff`.
- Volver a ejecutar los notebooks de ejemplo con el código actual.
- Datos de Living Trees Chile: no usar hasta que tengan cita publicada.
