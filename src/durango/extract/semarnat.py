"""Proyectos de Durango en la Gaceta Ecológica de SEMARNAT (DGIRA).

La Gaceta es semanal y lista los proyectos que ingresan al procedimiento federal de
evaluación de impacto ambiental (MIA, informes preventivos) y los que se resuelven.
Sirve como evidencia independiente para el tracker de inversiones: un proyecto que
ingresó su MIA al menos entró a trámite.

Alcance: solo obras de jurisdicción federal (industria química, petróleo, energía,
carreteras, cambio de uso de suelo forestal, etc.). La mayoría de las plantas de
autopartes se evalúan en el estado, así que no aparecer aquí no es evidencia en contra.

Fuente: https://sinat.semarnat.gob.mx:8443/Gacetas/archivos{AAAA}/gaceta_{NNNN}-{AA}.pdf
Salidas:
- data/raw/semarnat/gacetas/*.pdf (caché; se salta lo ya bajado)
- data/raw/semarnat/gaceta_durango.parquet: una fila por entrada con clave de Durango
  (prefijo 10DU): gaceta, fecha_gaceta, seccion, clave, texto.
"""

from __future__ import annotations

import argparse
import re
import time

import pandas as pd
import requests
from pypdf import PdfReader

from durango.config import RAW

URL = "https://sinat.semarnat.gob.mx:8443/Gacetas/archivos{anio}/gaceta_{n:04d}-{aa}.pdf"
DIR = RAW / "semarnat"
PAUSA_S = 1.0

CLAVE = re.compile(r"\b\d{2}[A-Z]{2}\d{4}[A-Z]{1,2}\d{3,4}\b")
SECCION = re.compile(r"^\s*(\d\)\s+[A-ZÁÉÍÓÚÑ].*)$", re.M)
FECHA = re.compile(r"a\s+(\d{1,2}\s+de\s+\w+\s+de\s+\d{4})", re.I)


def bajar(anio: int, n: int) -> bool:
    """Descarga una gaceta si no está en caché. Devuelve False si no existe (404)."""
    destino = DIR / "gacetas" / f"gaceta_{n:04d}-{anio % 100:02d}.pdf"
    if destino.exists():
        return True
    url = URL.format(anio=anio, n=n, aa=f"{anio % 100:02d}")
    resp = requests.get(url, timeout=120)
    time.sleep(PAUSA_S)
    if resp.status_code == 404:
        return False
    resp.raise_for_status()
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(resp.content)
    return True


def entradas(pdf) -> list[dict]:
    texto = "\n".join(p.extract_text() or "" for p in PdfReader(pdf).pages)
    fecha = FECHA.search(texto)
    secciones = [(m.start(), m.group(1).strip()) for m in SECCION.finditer(texto)]
    claves = list(CLAVE.finditer(texto))
    filas = []
    for i, m in enumerate(claves):
        if not m.group().startswith("10DU"):
            continue
        # La entrada empieza en la línea de su clave (número, estado, municipio) y
        # termina donde empieza la línea de la siguiente clave.
        inicio = texto.rfind("\n", 0, m.start()) + 1
        fin = texto.rfind("\n", 0, claves[i + 1].start()) + 1 if i + 1 < len(claves) else len(texto)
        seccion = next((s for pos, s in reversed(secciones) if pos < m.start()), "")
        filas.append({
            "gaceta": pdf.stem,
            "fecha_gaceta": fecha.group(1) if fecha else "",
            "seccion": seccion,
            "clave": m.group(),
            "texto": re.sub(r"\s+", " ", texto[inicio:fin]).strip(),
        })
    return filas


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", type=int, default=2023)
    ap.add_argument("--hasta", type=int, default=2026)
    args = ap.parse_args()

    for anio in range(args.desde, args.hasta + 1):
        n, faltan = 1, 0
        while faltan < 3:  # tres 404 seguidos = fin del año
            faltan = 0 if bajar(anio, n) else faltan + 1
            n += 1
        print(f"[semarnat] {anio}: hasta la gaceta {n - 4}")

    filas = []
    for pdf in sorted((DIR / "gacetas").glob("*.pdf")):
        filas.extend(entradas(pdf))
    df = pd.DataFrame(filas, columns=["gaceta", "fecha_gaceta", "seccion", "clave", "texto"])
    df.to_parquet(DIR / "gaceta_durango.parquet", index=False)
    print(f"[semarnat] {len(df):,} entradas de Durango ({df['clave'].nunique()} claves)")


if __name__ == "__main__":
    main()
