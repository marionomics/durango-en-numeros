"""Cruces mensuales de ganado de engorda (becerros y vaquillas) de México a EE. UU., por puerto.

Fuente: USDA AMS, reporte 3486 (estimaciones diarias por puerto, desde mayo de 2023).
Se usa el total de "All Crossing States"; los puertos se suman aparte. No distingue el estado
de origen: Durango cruza sobre todo por Santa Teresa (NM) y Presidio (TX), junto con Chihuahua.

Salida: data/processed/becerros_cruces_mensual.csv (mes, puerto, cabezas; puerto "Total").
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED, RAW


def main() -> None:
    archivos = sorted((RAW / "ams").glob("ams_3486_volumen_*.csv"))
    d = pd.concat([pd.read_csv(f, parse_dates=["report_date"]) for f in archivos])
    d = d.drop_duplicates(["report_date", "crossing_state", "crossing_point"], keep="last")
    total = d[d["crossing_state"] == "All Crossing States"].assign(crossing_point="Total")
    puertos = d[d["crossing_point"] != "All Crossing Points"]
    t = pd.concat([total, puertos])
    t["mes"] = t["report_date"].dt.to_period("M").dt.to_timestamp()
    # Los meses sin reporte (frontera cerrada) cuentan como cero cruces.
    meses = pd.date_range(t["mes"].min(), t["mes"].max(), freq="MS", name="mes")
    m = (t.groupby(["mes", "crossing_point"])["receipts_current_est"].sum()
         .unstack(fill_value=0).reindex(meses, fill_value=0)
         .stack().rename("cabezas").reset_index()
         .rename(columns={"crossing_point": "puerto"}))
    m["cabezas"] = m["cabezas"].astype(int)
    m["ultimo_dia"] = d["report_date"].max().date()
    destino = PROCESSED / "becerros_cruces_mensual.csv"
    m.to_csv(destino, index=False)
    print(f"[clean] {destino.name}: {m['mes'].min():%Y-%m} a {m['mes'].max():%Y-%m}, "
          f"{m['puerto'].nunique() - 1} puertos, corte {d['report_date'].max():%Y-%m-%d}")


if __name__ == "__main__":
    main()
