# Durango en Números 2027

Diagnóstico económico de Durango y sus 39 municipios con datos públicos, código abierto y escenarios para 2027.
Un proyecto de [Marionomics](https://marionomics.com) con el Colegio de Economistas de Durango.

## Estructura

```
data/raw/         descargas originales (no se versionan; los scripts las bajan)
data/processed/   tablas limpias por eje (sí se versionan)
src/durango/      paquete: config, extractores y limpieza
notebooks/        exploración y análisis por eje
figures/          gráficas finales (SVG/PNG) para el reporte en Canva
paper/            nota metodológica en LaTeX
```

## Cómo reproducir

```bash
uv sync                 # crea el entorno e instala dependencias
cp .env.example .env    # agrega tus tokens de Banxico e INEGI
make extract            # baja los datos crudos
make clean              # genera data/processed/
```

## Fuentes

| Eje | Fuente | Extractor |
| --- | --- | --- |
| Empleo | IMSS, datos abiertos de asegurados | `src/durango/extract/imss.py` |
| Remesas | Banxico SIE (API) | `src/durango/extract/banxico.py` |
| Indicadores INEGI | API de INEGI (BIE) | `src/durango/extract/inegi.py` |
| Inversiones | Captura manual | `data/processed/tracker_inversiones.csv` |

El diccionario de datos está en `data/README.md`.

## Licencia

El código se publica bajo licencia MIT (ver `LICENSE`). Los datos procesados y los textos se publican bajo CC BY 4.0.

## Cómo citar

Ver `CITATION.cff`. Cada release tiene DOI en Zenodo.
