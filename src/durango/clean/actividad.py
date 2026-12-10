"""PIB por actividad (anual) y actividad industrial (mensual), Durango y nacional.

Entrada: data/raw/inegi/actividad.parquet (make inegi_actividad).
Salidas:
- data/processed/pib_actividad.csv: anio, area (Durango, Nacional), id, actividad, nivel
  (total, gran_actividad, sector, rama) y mdp_2018 (millones de pesos a precios de 2018).
- data/processed/actividad_industrial_mensual.csv: mes, area, id, actividad, indice (2018 = 100,
  serie original).
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED, RAW

AREAS = {"10": "Durango", "00": "Nacional"}
GRANDES = {"756261": "total", "756262": "gran_actividad", "756268": "gran_actividad",
           "756287": "gran_actividad"}
SECTORES = {"756263", "756269", "756272", "756273", "756274"} | {str(i) for i in range(756288, 756303)}


def _nivel(i: str) -> str:
    if i in GRANDES:
        return GRANDES[i]
    return "sector" if i in SECTORES else "rama"


def main() -> None:
    d = pd.read_parquet(RAW / "inegi" / "actividad.parquet")
    d["area"] = d["area"].map(AREAS)
    d["actividad"] = d["nombre"].str.strip()

    p = d[d["fuente"] == "pibe"].copy()
    p["anio"] = p["periodo"].astype(int)
    p["nivel"] = p["id"].map(_nivel)
    p = p.dropna(subset=["valor"]).rename(columns={"valor": "mdp_2018"})
    p = p[["anio", "area", "id", "actividad", "nivel", "mdp_2018"]].sort_values(["area", "id", "anio"])
    p.to_csv(PROCESSED / "pib_actividad.csv", index=False)

    a = d[d["fuente"] == "aief"].copy()
    a["mes"] = pd.to_datetime(a["periodo"].str.replace("/", "-") + "-01")
    a = a.dropna(subset=["valor"]).rename(columns={"valor": "indice"})
    a = a[["mes", "area", "id", "actividad", "indice"]].sort_values(["area", "id", "mes"])
    a.to_csv(PROCESSED / "actividad_industrial_mensual.csv", index=False, date_format="%Y-%m-%d")
    print(f"[clean] pib_actividad.csv: {p['anio'].min()}–{p['anio'].max()}, {p['id'].nunique()} actividades; "
          f"actividad_industrial_mensual.csv: hasta {a['mes'].max():%Y-%m}")


if __name__ == "__main__":
    main()
