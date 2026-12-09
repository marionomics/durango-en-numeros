.PHONY: extract clean figures all catalogos imss imss-lote banxico inegi denue semarnat

all: extract clean figures

extract: catalogos imss banxico inegi denue semarnat

catalogos:
	uv run python -m durango.extract.catalogos

imss:
	uv run python -m durango.extract.imss --desde 2015-01 --hasta 2026-12

imss-lote:
	caffeinate -i uv run python -m durango.extract.imss --desde 2015-01 --hasta 2026-12 --max-archivos 3

banxico:
	uv run python -m durango.extract.banxico

inegi:
	uv run python -m durango.extract.inegi

denue:
	uv run python -m durango.extract.denue

semarnat:
	uv run python -m durango.extract.semarnat

clean:
	uv run python -m durango.clean.municipios
	uv run python -m durango.clean.imss
	uv run python -m durango.clean.remesas
	uv run python -m durango.clean.inegi
	uv run python -m durango.clean.semarnat

figures:
	uv run python -m durango.figures.remesas
	uv run python -m durango.figures.empleo
