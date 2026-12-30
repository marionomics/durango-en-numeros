.PHONY: precios marco-geo mapa web-datos emec censos enec inegi_mineria enoe inegi_actividad contexto ams-local extract clean analisis figures all catalogos imss imss-lote imss-lento imss-local efipem conagua siap banxico inegi denue semarnat se_ied

all: extract clean analisis figures

extract: catalogos imss contexto inegi_actividad enoe emec enec inegi_mineria censos banxico inegi denue semarnat se_ied efipem conagua siap

catalogos:
	uv run python -m durango.extract.catalogos

imss:
	uv run python -m durango.extract.imss --desde 2015-01 --hasta 2026-12

imss-lote:
	caffeinate -i uv run python -m durango.extract.imss --desde 2015-01 --hasta 2026-12 --max-archivos 3

# Desatendido: 1 archivo por hora; ante un 403 espera 3 h y reintenta (hasta 12 veces).
# Corre en segundo plano y escribe en data/raw/imss/descarga.log.
imss-lento:
	nohup caffeinate -i uv run python -m durango.extract.imss --desde 2015-01 --hasta 2026-12 \
		--pausa-min 60 --esperar-bloqueo-h 3 >> data/raw/imss/descarga.log 2>&1 &
	@echo "IMSS en segundo plano; avance: tail -f data/raw/imss/descarga.log"

# CSV bajados a mano desde datos.imss.gob.mx (cuando el portal bloquea al script).
IMSS_CSV ?= $(HOME)/Downloads
imss-local:
	uv run python -m durango.extract.imss --locales "$(IMSS_CSV)"

enec:
	uv run python -m durango.extract.enec

inegi_mineria:
	uv run python -m durango.extract.inegi_mineria

enoe:
	uv run python -m durango.extract.enoe

emec:
	uv run python -m durango.extract.emec

inegi_actividad:
	uv run python -m durango.extract.inegi_actividad

contexto:
	uv run python -m durango.extract.contexto

banxico:
	uv run python -m durango.extract.banxico

inegi:
	uv run python -m durango.extract.inegi

denue:
	uv run python -m durango.extract.denue

semarnat:
	uv run python -m durango.extract.semarnat

AMS_CSV ?= $(HOME)/Downloads/ams_3486_volumen_2023-05_2026-12.csv
ams-local:
	uv run python -m durango.extract.ams --csv $(AMS_CSV)

siap:
	uv run python -m durango.extract.siap

conagua:
	uv run python -m durango.extract.conagua

efipem:
	uv run python -m durango.extract.efipem

se_ied:
	uv run python -m durango.extract.se_ied

clean:
	uv run python -m durango.clean.municipios
	uv run python -m durango.clean.imss
	uv run python -m durango.clean.imss_ramas
	uv run python -m durango.clean.contexto
	uv run python -m durango.clean.actividad
	uv run python -m durango.clean.enoe
	uv run python -m durango.clean.emec
	uv run python -m durango.clean.construccion
	uv run python -m durango.clean.mineria
	uv run python -m durango.clean.censos
	uv run python -m durango.clean.remesas
	uv run python -m durango.clean.conapo
	uv run python -m durango.clean.inegi
	uv run python -m durango.clean.semarnat
	uv run python -m durango.clean.ied
	uv run python -m durango.clean.finanzas
	uv run python -m durango.clean.sequia
	uv run python -m durango.clean.ganaderia
	uv run python -m durango.clean.becerros

analisis:
	uv run python -m durango.analisis.empleo
	uv run python -m durango.analisis.inversiones
	uv run python -m durango.analisis.pib2026
	uv run python -m durango.analisis.ied_revision
	uv run python -m durango.analisis.censos
	uv run python -m durango.analisis.oportunidades
	uv run python -m durango.analisis.oportunidades_municipal
	uv run python -m durango.analisis.fichas
	uv run python -m durango.analisis.comparables
	uv run python -m durango.analisis.enoe
	uv run python -m durango.analisis.cifras

figures:
	uv run python -m durango.figures.remesas
	uv run python -m durango.figures.empleo
	uv run python -m durango.figures.energia
	uv run python -m durango.figures.ied
	uv run python -m durango.figures.inversiones
	uv run python -m durango.figures.finanzas
	uv run python -m durango.figures.agua
	uv run python -m durango.figures.ganaderia
	uv run python -m durango.figures.contexto
	uv run python -m durango.figures.actividad
	uv run python -m durango.figures.enoe
	uv run python -m durango.figures.construccion
	uv run python -m durango.figures.mineria
	uv run python -m durango.figures.pib2026
	uv run python -m durango.figures.censos
	uv run python -m durango.figures.oportunidades
	uv run python -m durango.figures.fichas

censos:
	uv run python -m durango.extract.censos

# Mapa municipal para la web (Marco Geoestadístico del INEGI).
marco-geo:
	uv run python -m durango.extract.marco_geo

mapa:
	npx -y mapshaper@0.8.25 data/raw/marco_geo/mgem_10.json -filter-fields cvegeo,nomgeo -rename-fields nombre=nomgeo \
		-simplify 8% keep-shapes -rename-layers municipios -o format=topojson quantization=1e5 \
		data/processed/durango_municipios.topo.json

# Precios e inflación: INPC por ciudad y componentes, líneas de pobreza, expectativas y salarios reales.
precios:
	uv run python -m durango.extract.precios
	uv run python -m durango.clean.precios
	uv run python -m durango.analisis.precios

# Datos de la web (edición congelada: solo se regeneran a propósito).
web-datos:
	uv run python -m durango.web.exportar
