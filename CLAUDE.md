# Durango en Números 2027

Diagnóstico económico de Durango y sus 39 municipios con datos públicos. El plan completo está en `docs/interno/plan_v1.md`: léelo antes de proponer análisis. Esa carpeta no se sube a GitHub.

## Convenciones

- Python con uv. Paquete en `src/durango/`: `extract/` baja datos crudos a `data/raw/` y `clean/` genera tablas en `data/processed/`.
- `data/raw/` no se versiona; `data/processed/` sí.
- Cada tabla procesada se documenta en `data/README.md` (fuente, corte y variables).
- Lente municipal: todo análisis se desagrega por municipio cuando los datos lo permitan y señala los "municipios a vigilar".
- Las gráficas finales van a `figures/` en SVG y PNG, con paleta y tipografía fijas, porque se montan en Canva.
- Los tokens van en `.env` (BANXICO_TOKEN, INEGI_TOKEN) y nunca se versionan.
- Las cifras que vayan al reporte deben poder reproducirse con `make`.

## Estado

Los extractores de IMSS, Banxico e INEGI son esqueletos sin probar. Hay que verificar la URL y las columnas del IMSS, y llenar los ids de series de Banxico e INEGI.
