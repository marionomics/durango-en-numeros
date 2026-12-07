"""Une los parquet mensuales del IMSS y genera la tabla mensual por municipio y sector.

Salida: data/processed/imss_durango_mensual.parquet

POR VERIFICAR: nombres de columnas de conteo (ta, teu, tec, tpu, tpc) y de
sector (sector_economico_1, etc.) contra el diccionario de datos del IMSS.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED, RAW

CONTEOS = ["ta", "teu", "tec", "tpu", "tpc"]
LLAVES = ["fecha", "cve_municipio", "sector_economico_1"]


def main() -> None:
    archivos = sorted((RAW / "imss").glob("asg_durango_*.parquet"))
    if not archivos:
        raise SystemExit("No hay archivos en data/raw/imss. Corre primero: make imss")

    df = pd.concat((pd.read_parquet(a) for a in archivos), ignore_index=True)
    presentes = [c for c in CONTEOS if c in df.columns]
    for c in presentes:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

    tabla = df.groupby(LLAVES, as_index=False)[presentes].sum()
    tabla["fecha"] = pd.to_datetime(tabla["fecha"])

    PROCESSED.mkdir(parents=True, exist_ok=True)
    destino = PROCESSED / "imss_durango_mensual.parquet"
    tabla.to_parquet(destino, index=False)
    print(f"[clean] {destino.name}: {len(tabla):,} filas")


if __name__ == "__main__":
    main()
