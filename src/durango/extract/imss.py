"""Descarga los archivos mensuales de asegurados del IMSS y conserva solo Durango.

Fuente: http://datos.imss.gob.mx (conjunto "Asegurados").
Cada archivo nacional pesa cientos de MB, así que se lee por bloques, se filtra
la entidad y se guarda un parquet por mes en data/raw/imss/.

POR VERIFICAR antes de la primera corrida completa:
- El patrón de URL (URL_TEMPLATE) contra la página del conjunto de datos.
- El separador, la codificación y el nombre de la columna de entidad.
- Las claves de municipio del IMSS no son las de INEGI: hay que construir
  una tabla de equivalencias (data/processed/equivalencias_municipios.csv).
"""

from __future__ import annotations

import argparse
import calendar
import io

import pandas as pd
import requests
from tqdm import tqdm

from durango.config import CVE_ENT_INEGI, RAW

URL_TEMPLATE = "http://datos.imss.gob.mx/sites/default/files/asg-{fecha}.csv"
SEP = "|"
ENCODING = "latin-1"
COL_ENTIDAD = "cve_entidad"
CHUNK = 500_000


def fin_de_mes(anio: int, mes: int) -> str:
    dia = calendar.monthrange(anio, mes)[1]
    return f"{anio}-{mes:02d}-{dia:02d}"


def meses(desde: str, hasta: str) -> list[tuple[int, int]]:
    rango = pd.period_range(desde, hasta, freq="M")
    return [(p.year, p.month) for p in rango]


def descargar_mes(anio: int, mes: int, sobrescribir: bool = False) -> None:
    fecha = fin_de_mes(anio, mes)
    destino = RAW / "imss" / f"asg_durango_{fecha}.parquet"
    if destino.exists() and not sobrescribir:
        return
    destino.parent.mkdir(parents=True, exist_ok=True)

    url = URL_TEMPLATE.format(fecha=fecha)
    resp = requests.get(url, timeout=600)
    if resp.status_code != 200:
        print(f"[imss] {fecha}: HTTP {resp.status_code}, se omite")
        return

    partes = []
    lector = pd.read_csv(
        io.BytesIO(resp.content),
        sep=SEP,
        encoding=ENCODING,
        dtype=str,
        chunksize=CHUNK,
    )
    for bloque in lector:
        bloque.columns = [c.strip().lower() for c in bloque.columns]
        ent = bloque[COL_ENTIDAD].str.strip().str.zfill(2)
        partes.append(bloque[ent == CVE_ENT_INEGI])

    df = pd.concat(partes, ignore_index=True)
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
