"""Monitor de Sequía de México por municipio (Conagua, Servicio Meteorológico Nacional).

Un libro de Excel con la categoría de sequía de cada municipio del país, quincenal desde
2003 (mensual al inicio): D0 anormalmente seco, D1 moderada, D2 severa, D3 extrema,
D4 excepcional; vacío = sin sequía.

Fuente: https://smn.conagua.gob.mx/es/climatologia/monitor-de-sequia/monitor-de-sequia-en-mexico
Salida: data/raw/conagua/MunicipiosSequia.xlsx y fuente.txt.

El almacenamiento de presas (sinav30.conagua.gob.mx) está detrás de un filtro anti-bots y
no se descarga aquí.
"""

from __future__ import annotations

from datetime import date

import requests

from durango.config import RAW

URL = ("https://smn.conagua.gob.mx/tools/RESOURCES/Monitor%20de%20Sequia%20en%20Mexico/"
       "MunicipiosSequia.xlsx")
DIR = RAW / "conagua"
CABECERAS = {"User-Agent": "Mozilla/5.0 (compatible; durango-en-numeros/0.1)"}


def main() -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    resp = requests.get(URL, headers=CABECERAS, timeout=300)
    resp.raise_for_status()
    if not resp.content.startswith(b"PK"):
        raise RuntimeError(f"{URL} no devolvió un .xlsx")
    (DIR / "MunicipiosSequia.xlsx").write_bytes(resp.content)
    (DIR / "fuente.txt").write_text(f"Descarga: {date.today():%Y-%m-%d}\n{URL}\n")
    print(f"[conagua] MunicipiosSequia.xlsx ({len(resp.content) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
