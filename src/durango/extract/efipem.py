"""Finanzas públicas estatales y municipales (EFIPEM), INEGI, datos abiertos.

Dos ZIP anuales (1989 al último año; el último suele venir como cifras preliminares en
municipios): ingresos y egresos por tema, capítulo, concepto y partida.

Fuente: https://www.inegi.org.mx/programas/finanzas/
Salida: data/raw/efipem/efipem_{estatal,municipal}.zip (el municipal pesa ~100 MB) y fuente.txt.
"""

from __future__ import annotations

from datetime import date

import requests

from durango.config import RAW

BASE = "https://www.inegi.org.mx/contenidos/programas/finanzas/datosabiertos"
ARCHIVOS = {
    "estatal": f"{BASE}/conjunto_de_datos_efipem_estatal_csv.zip",
    "municipal": f"{BASE}/conjunto_de_datos_efipem_municipal_csv.zip",
}
DIR = RAW / "efipem"
CABECERAS = {"User-Agent": "Mozilla/5.0 (compatible; durango-en-numeros/0.1)"}


def main() -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    lineas = [f"Descarga: {date.today():%Y-%m-%d}"]
    for nombre, url in ARCHIVOS.items():
        destino = DIR / f"efipem_{nombre}.zip"
        temporal = destino.with_suffix(".zip.part")
        with requests.get(url, headers=CABECERAS, stream=True, timeout=600) as resp:
            resp.raise_for_status()
            with open(temporal, "wb") as f:
                for trozo in resp.iter_content(chunk_size=1 << 20):
                    f.write(trozo)
        if not temporal.read_bytes()[:2] == b"PK":
            temporal.unlink()
            raise RuntimeError(f"{url} no devolvió un ZIP")
        temporal.replace(destino)
        lineas.append(f"{nombre}: {url}")
        print(f"[efipem] {nombre}: {destino.stat().st_size / 1e6:.0f} MB")
    (DIR / "fuente.txt").write_text("\n".join(lineas) + "\n")


if __name__ == "__main__":
    main()
