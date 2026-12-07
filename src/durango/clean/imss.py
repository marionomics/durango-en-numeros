"""Une los parquet mensuales del IMSS y genera la tabla mensual por municipio.

Salida: data/processed/imss_durango_mensual.parquet

Llaves: fecha, cvegeo (clave INEGI), sector_economico_1, sexo, ptpd.
- sector_economico_1 vacío = asegurados sin un empleo asociado (ta = 0); se
  conserva como "sin_empleo" para no perder `asegurados`.
- ptpd (persona trabajadora de plataforma digital) solo existe desde que el IMSS
  la agregó en 2026: "1" sí, "0" no, "sd" = mes sin esa columna.
- Salario diario promedio = masa_sal_ta / ta_sal.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED, RAW

SUMAS = [
    "asegurados", "ta", "teu", "tec", "tpu", "tpc", "ta_sal", "masa_sal_ta",
]
LLAVES = ["fecha", "cvegeo", "sector_economico_1", "sexo", "ptpd"]


def lee_mes(ruta, equivalencias: dict[str, str]) -> pd.DataFrame:
    df = pd.read_parquet(ruta)
    if "ptpd" not in df.columns:
        df["ptpd"] = "sd"
    df["ptpd"] = df["ptpd"].fillna("sd")
    df["sector_economico_1"] = df["sector_economico_1"].fillna("sin_empleo")

    claves = df["cve_municipio"].str.strip()
    desconocidas = set(claves) - set(equivalencias)
    if desconocidas:
        raise SystemExit(f"{ruta.name}: claves IMSS sin equivalencia INEGI: {desconocidas}")
    df["cvegeo"] = claves.map(equivalencias)

    for c in SUMAS:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df.groupby(LLAVES, as_index=False, dropna=False)[SUMAS].sum()


def main() -> None:
    archivos = sorted((RAW / "imss").glob("asg_durango_*.parquet"))
    if not archivos:
        raise SystemExit("No hay archivos en data/raw/imss. Corre primero: make imss")

    eq = pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype=str)
    equivalencias = dict(zip(eq["cve_municipio_imss"], eq["cvegeo"]))

    tabla = pd.concat((lee_mes(a, equivalencias) for a in archivos), ignore_index=True)
    tabla["fecha"] = pd.to_datetime(tabla["fecha"])
    tabla = tabla.sort_values(LLAVES, ignore_index=True)

    destino = PROCESSED / "imss_durango_mensual.parquet"
    tabla.to_parquet(destino, index=False)
    print(f"[clean] {destino.name}: {len(tabla):,} filas, {tabla['fecha'].nunique()} meses")


if __name__ == "__main__":
    main()
