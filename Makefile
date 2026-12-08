.PHONY: extract clean figures all catalogos imss banxico inegi

all: extract clean figures

extract: catalogos imss banxico inegi

catalogos:
	uv run python -m durango.extract.catalogos

imss:
	uv run python -m durango.extract.imss --desde 2015-01 --hasta 2026-12

banxico:
	uv run python -m durango.extract.banxico

inegi:
	uv run python -m durango.extract.inegi

clean:
	uv run python -m durango.clean.municipios
	uv run python -m durango.clean.imss
	uv run python -m durango.clean.remesas

figures:
	uv run python -m durango.figures.remesas
	uv run python -m durango.figures.empleo
