"""Volumen de la producción minera de Durango, del país y de los principales municipios (INEGI).

Entrada: data/raw/inegi/mineria.parquet (`make inegi_mineria`).
Salida: data/processed/mineria_mensual.csv con mes, area (Nacional, Durango o el nombre del municipio), cvegeo,
metal (oro, plata, plomo, cobre, zinc), unidad (kg para oro y plata; t para el resto) y volumen.

INEGI publica por municipio solo a los principales productores de cada metal; la suma de los municipios es
menor que el total estatal y la diferencia es producción de municipios no publicados.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED, RAW

UNIDAD = {"oro": "kg", "plata": "kg", "plomo": "t", "cobre": "t", "zinc": "t"}


def main() -> None:
    d = pd.read_parquet(RAW / "inegi" / "mineria.parquet")
    d = d[d["tipo"] == "volumen"].copy()
    mun = (pd.read_csv(PROCESSED / "poblacion_municipal_durango.csv", dtype=str)[["cvegeo", "municipio"]]
           .drop_duplicates().set_index("cvegeo")["municipio"])
    d["area_nombre"] = d["area"].map({"00": "Nacional", "10": "Durango"}).fillna(d["area"].map(mun))
    if d["area_nombre"].isna().any():
        raise SystemExit(f"Áreas sin nombre: {d.loc[d['area_nombre'].isna(), 'area'].unique()}")
    d["mes"] = d["periodo"].str.replace("/", "-") + "-01"
    d["unidad"] = d["metal"].map(UNIDAD)
    t = d.rename(columns={"area": "cvegeo", "valor": "volumen"})
    t = t.assign(area=t["area_nombre"])[["mes", "area", "cvegeo", "metal", "unidad", "volumen"]]
    # Control: los municipios publicados no suman más que el estado.
    m = t[t["cvegeo"].str.len() == 5].groupby(["mes", "metal"])["volumen"].sum()
    e = t[t["cvegeo"] == "10"].set_index(["mes", "metal"])["volumen"]
    exceso = (m - e.reindex(m.index)).max()
    if exceso > 1:
        raise SystemExit(f"Los municipios suman más que el estado ({exceso:.0f})")
    t.sort_values(["metal", "cvegeo", "mes"]).to_csv(PROCESSED / "mineria_mensual.csv", index=False)
    print(f"[clean] mineria_mensual.csv: {len(t):,} filas; {t[t.cvegeo.str.len() == 5].area.nunique()} municipios; "
          f"último {t['mes'].max()}")


if __name__ == "__main__":
    main()
