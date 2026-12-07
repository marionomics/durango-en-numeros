# Diccionario de datos

Cada tabla de `data/processed/` se documenta aquí con su fuente, fecha de corte y definición de variables.
Esta información alimenta la nota metodológica en `paper/`.

## imss_durango_mensual.parquet

- Fuente: IMSS, datos abiertos de asegurados (datos.imss.gob.mx, conjuntos `asg-AAAA`)
- Corte: último día de cada mes, de 2015-01 al último mes publicado (2026-10 al 7 dic. 2026)
- Llaves: `fecha`, `cvegeo` (clave INEGI), `sector_economico_1` (`sin_empleo` = asegurados sin empleo asociado), `sexo` (1 hombre, 2 mujer), `ptpd` (1 trabajador de plataforma digital, 0 no, `sd` mes sin esa columna)
- Variables: `asegurados`, `ta` (puestos de trabajo afiliados), `teu`/`tec` (eventuales urbanos/del campo), `tpu`/`tpc` (permanentes urbanos/del campo), `ta_sal` (puestos con salario), `masa_sal_ta` (masa salarial diaria). Salario diario promedio = `masa_sal_ta / ta_sal`
- Control: dic. 2025 da 257,291 puestos (`ta`), igual a la cifra publicada
- Pendiente: patrones registrados (no están en los datos abiertos)

## equivalencias_municipios.csv

- Fuente: diccionario de datos de asegurados del IMSS (hoja `entidad-municipio`) y Catálogo Único de Claves Geoestadísticas de INEGI (servicio `wscatgeo`)
- Una fila por municipio (39). Cruce por nombre sin acentos; el script falla si alguno queda sin pareja
- Variables: `cvegeo`, `cve_mun_inegi`, `municipio`, `pob_total_2020` (Censo 2020), `cve_municipio_imss`

## tracker_inversiones.csv

- Fuente: boletines oficiales y prensa (captura manual)
- Una fila por anuncio de inversión
- `estatus_verificable`: anunciado / en construcción / operando / sin evidencia
- `evidencia`: liga a la fuente que respalda el estatus
