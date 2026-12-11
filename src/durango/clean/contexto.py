"""Tabla mensual de contexto: tipo de cambio, tasa objetivo, inflación y producción de autos de EE. UU.

Entrada: data/raw/contexto/series.parquet (make contexto).
Salida: data/processed/contexto_mensual.csv (mes, serie, valor).
- tipo_cambio_fix: promedio mensual, pesos por dólar.
- inpc: INPC general (SP1, base 2a. quincena de julio 2018 = 100), sirve para deflactar.
- tasa_objetivo: último dato del mes, por ciento.
- inflacion_anual: INPC, variación anual, por ciento.
- eeuu_produccion_autos: índice 2017 = 100, desestacionalizado.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED, RAW

AGREGACION = {"tipo_cambio_fix": "mean", "tasa_objetivo": "last",
              "inflacion_anual": "last", "eeuu_produccion_autos": "last",
              "inpc": "last"}


def main() -> None:
    d = pd.read_parquet(RAW / "contexto" / "series.parquet")
    d["mes"] = d["fecha"].dt.to_period("M").dt.to_timestamp()
    d = d.sort_values("fecha")
    partes = [g.groupby("mes")["valor"].agg(AGREGACION[s]).rename("valor").reset_index().assign(serie=s)
              for s, g in d.groupby("serie")]
    t = pd.concat(partes)[["mes", "serie", "valor"]].sort_values(["serie", "mes"])
    t["valor"] = t["valor"].round(4)
    destino = PROCESSED / "contexto_mensual.csv"
    t.to_csv(destino, index=False)
    print(f"[clean] {destino.name}: {len(t):,} filas; {sorted(t['serie'].unique())}")


if __name__ == "__main__":
    main()
