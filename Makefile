.PHONY: extract clean all imss banxico inegi

all: extract clean

extract: imss banxico inegi

imss:
	uv run python -m durango.extract.imss --desde 2015-01 --hasta 2026-12

banxico:
	uv run python -m durango.extract.banxico

inegi:
	uv run python -m durango.extract.inegi

clean:
	uv run python -m durango.clean.imss
