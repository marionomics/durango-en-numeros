# Diccionario de datos

Cada tabla de `data/processed/` se documenta aquí con su fuente, fecha de corte y definición de variables.
Esta información alimenta la nota metodológica en `paper/`.

## imss_durango_mensual.parquet

- Fuente: IMSS, datos abiertos de asegurados
- Corte: último día de cada mes, de 2015-01 a 2026-12
- Llaves: `fecha`, `cve_municipio` (clave IMSS), `sector_economico_1`
- Variables: `ta` (trabajadores asegurados), `teu`/`tec` (eventuales urbanos/del campo), `tpu`/`tpc` (permanentes urbanos/del campo)
- Pendiente: separar a los trabajadores de plataformas digitales; tabla de equivalencias de claves IMSS a claves INEGI

## tracker_inversiones.csv

- Fuente: boletines oficiales y prensa (captura manual)
- Una fila por anuncio de inversión
- `estatus_verificable`: anunciado / en construcción / operando / sin evidencia
- `evidencia`: liga a la fuente que respalda el estatus
