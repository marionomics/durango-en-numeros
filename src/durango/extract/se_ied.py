"""Inversión extranjera directa (IED) por entidad federativa, Secretaría de Economía.

La SE publica cada trimestre dos libros de Excel por entidad federativa, cada uno con tres
hojas (tipo de inversión, país de origen y actividad económica SCIAN):
- *_Flujos_EF_AC_*.xlsx: cifras actualizadas (revisadas), 2006 en adelante.
- *_Flujos_EF_OR_*.xlsx: cifras originalmente publicadas al cierre de cada trimestre.
  Cada columna es una publicación distinta; a veces llega un trimestre más que la AC.

Los enlaces (ids de attachment de gob.mx) cambian cada trimestre, así que se leen de la
página de la SE en cada corrida. Los CSV de datos.gob.mx (repodatos.atdt.gob.mx) traen lo
mismo con un trimestre de retraso y el servidor rechaza descargas automatizadas.

Fuente: https://www.gob.mx/se/acciones-y-programas/competitividad-y-normatividad-inversion-extranjera-directa
Salida: data/raw/se_ied/flujos_ef_{ac,or}.xlsx y fuente.txt (URLs y fecha de descarga).
"""

from __future__ import annotations

import re
from datetime import date

import requests

from durango.config import RAW

PAGINA = ("https://www.gob.mx/se/acciones-y-programas/"
          "competitividad-y-normatividad-inversion-extranjera-directa")
ENLACE = re.compile(r'href="(https://www\.gob\.mx/cms/uploads/attachment/file/\d+/'
                    r'(\d{4})_(\d)T_Flujos_EF_(AC|OR)[^"]*\.xlsx)"')
DIR = RAW / "se_ied"
CABECERAS = {"User-Agent": "Mozilla/5.0 (compatible; durango-en-numeros/0.1)"}


def enlaces() -> dict[str, tuple[str, str]]:
    """{'ac': (url, '2026-3T'), 'or': (...)}: el corte más reciente de cada serie."""
    html = requests.get(PAGINA, headers=CABECERAS, timeout=60)
    html.raise_for_status()
    mejores: dict[str, tuple[tuple[int, int], str]] = {}
    for url, anio, trim, serie in ENLACE.findall(html.text):
        k = serie.lower()
        corte = (int(anio), int(trim))
        if k not in mejores or corte > mejores[k][0]:
            mejores[k] = (corte, url)
    faltan = {"ac", "or"} - set(mejores)
    if faltan:
        raise RuntimeError(f"No encontré los libros {sorted(faltan)} en {PAGINA}")
    return {k: (url, f"{a}-{t}T") for k, ((a, t), url) in mejores.items()}


def main() -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    lineas = [f"Página: {PAGINA}", f"Descarga: {date.today():%Y-%m-%d}"]
    for serie, (url, corte) in enlaces().items():
        resp = requests.get(url, headers=CABECERAS, timeout=180)
        resp.raise_for_status()
        if not resp.content.startswith(b"PK"):
            raise RuntimeError(f"{url} no devolvió un .xlsx")
        (DIR / f"flujos_ef_{serie}.xlsx").write_bytes(resp.content)
        lineas.append(f"{serie}: corte {corte} {url}")
        print(f"[se_ied] {serie}: {corte} ({len(resp.content) / 1e6:.1f} MB)")
    (DIR / "fuente.txt").write_text("\n".join(lineas) + "\n")


if __name__ == "__main__":
    main()
