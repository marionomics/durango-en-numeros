"""Baja los datos abiertos de los Censos Económicos 2024 (INEGI) de Durango y del país.

INEGI publica un conjunto por entidad y otro nacional para cada censo, homologados a SCIAN 2023: el de 2024
(año de referencia 2023) y el histórico de 2019 (referencia 2018). Cada zip trae un CSV con 98 variables por
municipio, actividad SCIAN y estrato de personal ocupado.
Fuente: https://www.inegi.org.mx/programas/ce/2024/#datos_abiertos
Salida: data/raw/censos/conjunto_de_datos_ce_{dgo,nac}_{2024,2019}_csv.zip
"""

from __future__ import annotations

import requests

from durango.config import RAW

BASE = "https://www.inegi.org.mx/contenidos/programas/ce/2024/datosabiertos/"
ARCHIVOS = [f"conjunto_de_datos_ce_{a}_{c}_csv.zip" for a in ("dgo", "nac") for c in (2024, 2019)]


def main() -> None:
    destino = RAW / "censos"
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in ARCHIVOS:
        if (destino / nombre).exists():
            print(f"[censos] {nombre}: ya existe")
            continue
        r = requests.get(BASE + nombre, timeout=900, headers={"User-Agent": "durango-en-numeros"})
        r.raise_for_status()
        if not r.content.startswith(b"PK"):
            raise SystemExit(f"Censos: {nombre} no es un zip")
        (destino / nombre).write_bytes(r.content)
        print(f"[censos] {nombre}: {len(r.content) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
