"""Cierre de la producción pecuaria por municipio, SIAP (Agricultura), datos abiertos.

Un CSV por año (2006 al último cierre) con volumen, peso, precio, valor y animales
sacrificados por municipio, especie y producto. No trae inventario de cabezas.
El dominio cambió de nube.siap.gob.mx a nube.agricultura.gob.mx en 2026.

Fuente: https://nube.agricultura.gob.mx/datosAbiertos/Pecuario.php
Salida: data/raw/siap/cierre_pecuario_AAAA.csv y fuente.txt.
"""

from __future__ import annotations

import argparse
import time
from datetime import date

import requests

from durango.config import RAW

URL = "https://nube.agricultura.gob.mx/index.php?view=E370DEBE-390827E8-72838350-94616860&ANIO={anio}"
DIR = RAW / "siap"
CABECERAS = {"User-Agent": "Mozilla/5.0 (compatible; durango-en-numeros/0.1)"}
PAUSA_S = 5


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--desde", type=int, default=2015)
    p.add_argument("--hasta", type=int, default=2025)
    args = p.parse_args()
    DIR.mkdir(parents=True, exist_ok=True)
    for anio in range(args.desde, args.hasta + 1):
        destino = DIR / f"cierre_pecuario_{anio}.csv"
        if destino.exists():
            continue
        resp = requests.get(URL.format(anio=anio), headers=CABECERAS, timeout=180)
        resp.raise_for_status()
        if not resp.content.lstrip(b"\xef\xbb\xbf").startswith(b"Anio,"):
            raise RuntimeError(f"{anio}: la respuesta no es el CSV esperado")
        destino.write_bytes(resp.content)
        print(f"[siap] {anio}: {len(resp.content) / 1e6:.1f} MB", flush=True)
        time.sleep(PAUSA_S)
    (DIR / "fuente.txt").write_text(f"Descarga: {date.today():%Y-%m-%d}\n{URL}\n")


if __name__ == "__main__":
    main()
