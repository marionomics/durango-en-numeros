"""Baja los microdatos de la ENOE (INEGI) del tercer trimestre de los años elegidos.

Se usa el mismo trimestre cada año para no mezclar estacionalidad. El de 2019 tiene otro nombre
de archivo. Salida: data/raw/enoe/enoe_AAAA_trim3_csv.zip (~40 MB cada uno). No vuelve a bajar
los que ya existen.
"""

from __future__ import annotations

import requests

from durango.config import RAW

BASE = "https://www.inegi.org.mx/contenidos/programas/enoe/15ymas/microdatos/"
ANIOS = [2019, 2023, 2024, 2025, 2026]


def url(anio: int) -> str:
    return BASE + ("2019trim3_csv.zip" if anio == 2019 else f"enoe_{anio}_trim3_csv.zip")


def main() -> None:
    destino = RAW / "enoe"
    destino.mkdir(parents=True, exist_ok=True)
    for anio in ANIOS:
        ruta = destino / f"enoe_{anio}_trim3_csv.zip"
        if ruta.exists():
            continue
        r = requests.get(url(anio), timeout=600, headers={"User-Agent": "durango-en-numeros"})
        r.raise_for_status()
        if not r.content.startswith(b"PK"):
            raise SystemExit(f"{anio}: la respuesta no es un zip")
        ruta.write_bytes(r.content)
        print(f"[enoe] {ruta.name}: {len(r.content) / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
