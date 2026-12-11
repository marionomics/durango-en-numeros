"""Baja los datos abiertos de la Encuesta Nacional de Empresas Constructoras (ENEC, INEGI, serie 2018).

El zip mensual trae el valor de producción por entidad federativa (dónde se ejecuta la obra), por tipo de
obra y por sector contratante (público o privado), desde ene. 2018. Salida: data/raw/enec/enec_mensual_csv.zip.
Se vuelve a bajar en cada corrida porque INEGI revisa los meses recientes.
"""

from __future__ import annotations

import requests

from durango.config import RAW

URL = ("https://www.inegi.org.mx/contenidos/programas/enec/2018/datosabiertos/"
       "conjunto_de_datos_enec_mensual_csv.zip")


def main() -> None:
    destino = RAW / "enec"
    destino.mkdir(parents=True, exist_ok=True)
    r = requests.get(URL, timeout=600, headers={"User-Agent": "durango-en-numeros"})
    r.raise_for_status()
    if not r.content.startswith(b"PK"):
        raise SystemExit("ENEC: la respuesta no es un zip")
    (destino / "enec_mensual_csv.zip").write_bytes(r.content)
    print(f"[enec] enec_mensual_csv.zip: {len(r.content) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
