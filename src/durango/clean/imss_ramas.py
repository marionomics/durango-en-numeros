"""Puestos de trabajo del IMSS por rama (sector_economico_2, 2 dígitos) y municipio, mensual.

Entrada: data/raw/imss/asg_durango_*.parquet y el diccionario del IMSS (hoja "sector 2").
Salida: data/processed/imss_ramas_mensual.parquet con fecha, cvegeo, rama, rama_nombre, ta y
ta_ajustada.

`ta_ajustada` quita el salto de nov. 2026 en Gómez Palacio: los puestos de agricultura (rama 01)
en patrones de más de 1,000 trabajadores (tamaño S7) de ese municipio, desde 2026-11. En octubre
de 2026 ese grupo tenía 0 puestos; en noviembre, 13,750 (ver data/README.md). Ningún mes previo
tiene puestos en ese grupo, así que el ajuste solo toca noviembre de 2026 en adelante.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED, RAW

GOMEZ_IMSS = "B28"
INICIO_SALTO = "2026-11"


def catalogo() -> dict[str, str]:
    c = pd.read_excel(RAW / "catalogos" / "imss_diccionario_asg.xlsx", sheet_name="sector 2", header=1)
    c = c.iloc[:, [2, 3]].dropna()
    c.columns = ["rama", "nombre"]
    c["rama"] = c["rama"].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(2)
    return dict(zip(c["rama"], c["nombre"].str.strip()))


def lee_mes(ruta, equivalencias: dict[str, str]) -> pd.DataFrame:
    d = pd.read_parquet(ruta)
    # Los meses viejos traen el BOM y la eñe mal codificados en los encabezados.
    d.columns = ["tamano_patron" if "tama" in c else c.replace("﻿", "").replace("ï»¿", "")
                 for c in d.columns]
    d = d[d["sector_economico_2"].notna()].copy()
    d["ta"] = pd.to_numeric(d["ta"], errors="coerce").fillna(0)
    d["rama"] = d["sector_economico_2"].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(2)
    fecha = pd.to_datetime(d["fecha"].iloc[0])
    salto = ((d["cve_municipio"].str.strip() == GOMEZ_IMSS) & (d["rama"] == "01")
             & (d["tamano_patron"] == "S7") & (fecha >= pd.Timestamp(INICIO_SALTO)))
    d["ta_ajustada"] = d["ta"].where(~salto, 0)
    d["cvegeo"] = d["cve_municipio"].str.strip().map(equivalencias)
    if d["cvegeo"].isna().any():
        raise SystemExit(f"{ruta.name}: claves IMSS sin equivalencia INEGI")
    g = d.groupby(["cvegeo", "rama"], as_index=False)[["ta", "ta_ajustada"]].sum()
    g.insert(0, "fecha", fecha)
    return g


def main() -> None:
    eq = pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype=str)
    equivalencias = dict(zip(eq["cve_municipio_imss"], eq["cvegeo"]))
    archivos = sorted((RAW / "imss").glob("asg_durango_*.parquet"))
    t = pd.concat((lee_mes(a, equivalencias) for a in archivos), ignore_index=True)
    nombres = catalogo()
    faltan = set(t["rama"]) - set(nombres)
    if faltan:
        raise SystemExit(f"Ramas sin nombre en el diccionario: {sorted(faltan)}")
    t["rama_nombre"] = t["rama"].map(nombres)
    t = t[t["ta"] > 0].sort_values(["fecha", "cvegeo", "rama"])
    t[["ta", "ta_ajustada"]] = t[["ta", "ta_ajustada"]].astype(int)
    t = t[["fecha", "cvegeo", "rama", "rama_nombre", "ta", "ta_ajustada"]]
    destino = PROCESSED / "imss_ramas_mensual.parquet"
    t.to_parquet(destino, index=False)
    quitado = (t["ta"] - t["ta_ajustada"]).groupby(t["fecha"]).sum()
    print(f"[clean] {destino.name}: {len(t):,} filas, {t['fecha'].nunique()} meses, "
          f"{t['rama'].nunique()} ramas; salto quitado: {quitado[quitado > 0].to_dict()}")


if __name__ == "__main__":
    main()
