"""Baja los microdatos de la ENOE (INEGI): los cuatro trimestres de 2019 y de 2023 en adelante.

INEGI cambió el nombre de los archivos con los años (2019trimT, enoe_n_AAAA_trimT, enoe_AAAA_trimT);
se prueban los nombres en orden y se acepta el primero que sea un zip (el sitio responde 200 con una
página HTML cuando el archivo no existe). Salida: data/raw/enoe/enoe_AAAA_trimT_csv.zip (~40 MB cada
uno). No vuelve a bajar los que ya existen y se salta los trimestres que aún no se publican.
"""

from __future__ import annotations

import requests

from durango.config import RAW

BASE = "https://www.inegi.org.mx/contenidos/programas/enoe/15ymas/microdatos/"
ANIOS = [2019, 2023, 2024, 2025, 2026]


def urls(anio: int, trim: int) -> list[str]:
    nombres = [f"enoe_{anio}_trim{trim}_csv.zip", f"enoe_n_{anio}_trim{trim}_csv.zip", f"{anio}trim{trim}_csv.zip"]
    return [BASE + n for n in nombres]


def main() -> None:
    destino = RAW / "enoe"
    destino.mkdir(parents=True, exist_ok=True)
    for anio in ANIOS:
        for trim in range(1, 5):
            ruta = destino / f"enoe_{anio}_trim{trim}_csv.zip"
            if ruta.exists():
                continue
            for u in urls(anio, trim):
                r = requests.get(u, timeout=600, headers={"User-Agent": "durango-en-numeros"})
                if r.status_code == 200 and r.content.startswith(b"PK"):
                    ruta.write_bytes(r.content)
                    print(f"[enoe] {ruta.name}: {len(r.content) / 1e6:.0f} MB ({u.rsplit('/', 1)[1]})")
                    break
            else:
                print(f"[enoe] {anio}T{trim}: no publicado o con otro nombre")


if __name__ == "__main__":
    main()
