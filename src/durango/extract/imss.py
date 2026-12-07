"""Descarga los archivos mensuales de asegurados del IMSS y conserva solo Durango.

Fuente: https://datos.imss.gob.mx (portal CKAN, un conjunto por año: "asg-AAAA").
Cada mes es un recurso "asg-AAAA-MM-DD.csv" (último día del mes) con su propio
id, así que la URL se resuelve con la API de CKAN (package_show) y no se arma
a mano. Cada archivo nacional pesa ~370 MB: se descarga a disco por streaming,
se lee por bloques, se filtra la entidad y se guarda un parquet por mes en
data/raw/imss/.

Formato verificado con asg-2025-12-31.csv (dic. 2026):
- Separador "|", codificación ISO-8859-1 (latin-1), fin de línea CRLF.
- 29 columnas: cve_delegacion, cve_subdelegacion, cve_entidad, cve_municipio,
  sector_economico_1, sector_economico_2, sector_economico_4, tamaño_patron,
  sexo, rango_edad, rango_salarial, rango_uma, asegurados, no_trabajadores,
  ta, teu, tec, tpu, tpc, ta_sal, teu_sal, tec_sal, tpu_sal, tpc_sal,
  masa_sal_ta, masa_sal_teu, masa_sal_tec, masa_sal_tpu, masa_sal_tpc.
- cve_entidad viene sin ceros a la izquierda ("1", "10"); se normaliza a 2 dígitos.
- cve_municipio es clave IMSS alfanumérica (p. ej. "A01"), no la de INEGI: hay
  que construir data/processed/equivalencias_municipios.csv.
"""

from __future__ import annotations

import argparse
import calendar

import pandas as pd
import requests
from tqdm import tqdm

from durango.config import CVE_ENT_INEGI, RAW

CKAN_API = "https://datos.imss.gob.mx/api/3/action/package_show"
SEP = "|"
ENCODING = "latin-1"
COL_ENTIDAD = "cve_entidad"
CHUNK = 500_000

_cache_paquetes: dict[int, dict[str, str]] = {}


def fin_de_mes(anio: int, mes: int) -> str:
    dia = calendar.monthrange(anio, mes)[1]
    return f"{anio}-{mes:02d}-{dia:02d}"


def meses(desde: str, hasta: str) -> list[tuple[int, int]]:
    rango = pd.period_range(desde, hasta, freq="M")
    return [(p.year, p.month) for p in rango]


def recursos_del_anio(anio: int) -> dict[str, str]:
    """Devuelve {nombre_de_archivo: url} de los recursos del conjunto asg-AAAA."""
    if anio not in _cache_paquetes:
        resp = requests.get(CKAN_API, params={"id": f"asg-{anio}"}, timeout=60)
        if resp.status_code != 200 or not resp.json().get("success"):
            print(f"[imss] asg-{anio}: no se encontró el conjunto (HTTP {resp.status_code})")
            _cache_paquetes[anio] = {}
        else:
            recursos = resp.json()["result"]["resources"]
            _cache_paquetes[anio] = {
                r["url"].rsplit("/", 1)[-1]: r["url"] for r in recursos
            }
    return _cache_paquetes[anio]


def descargar_mes(anio: int, mes: int, sobrescribir: bool = False) -> None:
    fecha = fin_de_mes(anio, mes)
    destino = RAW / "imss" / f"asg_durango_{fecha}.parquet"
    if destino.exists() and not sobrescribir:
        return
    destino.parent.mkdir(parents=True, exist_ok=True)

    url = recursos_del_anio(anio).get(f"asg-{fecha}.csv")
    if url is None:
        print(f"[imss] {fecha}: no publicado en datos.imss.gob.mx, se omite")
        return
    # Solo se descarga por HTTPS y desde el dominio del IMSS.
    url = "https://" + url.split("://", 1)[-1]
    if not url.startswith("https://datos.imss.gob.mx/"):
        raise RuntimeError(f"[imss] {fecha}: URL fuera de datos.imss.gob.mx: {url}")

    temporal = destino.with_suffix(".csv.part")
    try:
        with requests.get(url, stream=True, timeout=600) as resp:
            resp.raise_for_status()
            with open(temporal, "wb") as f:
                for trozo in resp.iter_content(chunk_size=1 << 20):
                    f.write(trozo)

        partes = []
        lector = pd.read_csv(
            temporal,
            sep=SEP,
            encoding=ENCODING,
            dtype=str,
            chunksize=CHUNK,
        )
        for bloque in lector:
            bloque.columns = [c.strip().lower() for c in bloque.columns]
            ent = bloque[COL_ENTIDAD].str.strip().str.zfill(2)
            partes.append(bloque[ent == CVE_ENT_INEGI])
    finally:
        temporal.unlink(missing_ok=True)

    df = pd.concat(partes, ignore_index=True)
    if df.empty:
        raise RuntimeError(f"[imss] {fecha}: el filtro cve_entidad={CVE_ENT_INEGI} dejó 0 filas")
    df["fecha"] = fecha
    df.to_parquet(destino, index=False)
    print(f"[imss] {fecha}: {len(df):,} filas de Durango")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--desde", default="2015-01")
    p.add_argument("--hasta", default="2026-12")
    p.add_argument("--sobrescribir", action="store_true")
    args = p.parse_args()
    for anio, mes in tqdm(meses(args.desde, args.hasta)):
        descargar_mes(anio, mes, args.sobrescribir)


if __name__ == "__main__":
    main()
