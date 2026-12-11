"""Tabla de indicadores de INEGI para Durango (BIE y BISE).

Entrada: data/raw/inegi/bie.parquet (make inegi).
Salida: data/processed/inegi_durango.csv, formato largo:
  indicador, frecuencia, periodo, fecha, valor, unidad.

- periodo: "2026T2" para trimestrales (INEGI los da como "2026/02") y "2025" para anuales.
- frecuencia: trimestral, o censal para la población (años de censo y conteo).
- fecha: último día del periodo, para alinear con series mensuales.

Controles: cada (indicador, periodo) aparece una vez, sin valores vacíos, y todos los
indicadores del extractor tienen unidad asignada aquí.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED, RAW

UNIDADES = {
    "itaee_indice_desest": "índice 2018=100",
    "itaee_var_trimestral_desest": "%",
    "itaee_var_anual_desest": "%",
    "enoe_tasa_desocupacion": "% de la PEA",
    "poblacion_total": "personas",
    "pib_nacional_desest": "millones de pesos de 2018",
}


def _periodo(p: pd.Series) -> tuple[pd.Series, pd.Series, pd.Series]:
    trimestral = p.str.contains("/")
    anio = p.str[:4]
    trim = p.str[-2:].where(trimestral).astype("Int64")
    periodo = (anio + "T" + trim.astype(str)).where(trimestral, anio)
    fecha = pd.Series(pd.NaT, index=p.index, dtype="datetime64[ns]")
    q = pd.PeriodIndex(anio[trimestral] + "Q" + trim[trimestral].astype(str), freq="Q")
    fecha[trimestral] = q.to_timestamp(how="end").normalize()
    fecha[~trimestral] = pd.PeriodIndex(anio[~trimestral], freq="Y").to_timestamp(how="end").normalize()
    frecuencia = trimestral.map({True: "trimestral", False: "anual"})
    return periodo, fecha, frecuencia


def main() -> None:
    b = pd.read_parquet(RAW / "inegi" / "bie.parquet")

    sin_unidad = set(b["indicador"]) - set(UNIDADES)
    if sin_unidad:
        raise SystemExit(f"Indicadores sin unidad en clean/inegi.py: {sin_unidad}")
    if b.duplicated(["indicador", "periodo"]).any():
        raise SystemExit("Periodos duplicados en el BIE")

    vacios = b["valor"].isna().sum()
    b = b.dropna(subset=["valor"]).copy()
    b["periodo"], b["fecha"], b["frecuencia"] = _periodo(b["periodo"])
    b["unidad"] = b["indicador"].map(UNIDADES)
    # La población del BISE viene de censos y conteos (1910, 1921, ..., 2020, 2025), no es anual.
    b.loc[b["indicador"] == "poblacion_total", "frecuencia"] = "censal"

    out = b[["indicador", "frecuencia", "periodo", "fecha", "valor", "unidad"]]
    out = out.sort_values(["indicador", "fecha"])
    out.to_csv(PROCESSED / "inegi_durango.csv", index=False, date_format="%Y-%m-%d")

    resumen = out.groupby("indicador")["periodo"].agg(["first", "last", "size"])
    print(f"[clean] inegi_durango.csv: {len(out):,} filas ({vacios} vacíos descartados)")
    print(resumen.to_string())


if __name__ == "__main__":
    main()
