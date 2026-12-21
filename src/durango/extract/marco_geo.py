"""Límites municipales de Durango: Marco Geoestadístico del INEGI (servicio web wscatgeo, GeoJSON).

Servicio: https://gaia.inegi.org.mx/wscatgeo/v2/geo/mgem/10 (documentado en
https://inegi.org.mx/servicios/descargas/Consulta_info_vectorial.pdf). Guarda data/raw/marco_geo/mgem_10.json.
`make mapa` lo simplifica a data/processed/durango_municipios.topo.json.
"""

from __future__ import annotations

import json

import requests

from durango.config import RAW

URL = "https://gaia.inegi.org.mx/wscatgeo/v2/geo/mgem/10"
DESTINO = RAW / "marco_geo" / "mgem_10.json"


def main() -> None:
    r = requests.get(URL, timeout=180)
    r.raise_for_status()
    datos = r.json()
    n = len(datos["features"])
    if n != 39:
        raise SystemExit(f"Se esperaban 39 municipios y llegaron {n}")
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(json.dumps(datos, ensure_ascii=False))
    print(f"{DESTINO}: {n} municipios ({datos['metadatos']['Fuente_informacion_vectorial']})")


if __name__ == "__main__":
    main()
