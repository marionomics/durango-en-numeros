"""Tablas trimestrales de remesas por municipio de Durango y por entidad.

Salidas:
- data/processed/remesas_municipio.csv: cvegeo, municipio, trimestre, mdd.
  "No identificado" queda con cvegeo vacío para que la suma cuadre con el estado.
- data/processed/remesas_entidad.csv: entidad (32 más "Nacional"), trimestre, mdd.

Controles: la suma de los municipios debe igualar el total estatal de Durango
(CE100) en cada trimestre desde 2013, con tolerancia de redondeo.
"""

from __future__ import annotations

import pandas as pd

from durango.clean.municipios import normaliza
from durango.config import PROCESSED, RAW

TOLERANCIA_MDD = 0.5


def main() -> None:
    df = pd.read_parquet(RAW / "banxico" / "remesas.parquet")
    df["trimestre"] = df["fecha"].dt.to_period("Q").astype(str)

    ent = df[df["nivel"] == "entidad"][["nombre", "trimestre", "mdd"]]
    ent = ent.rename(columns={"nombre": "entidad"})

    mun = df[df["nivel"] == "municipio"][["nombre", "trimestre", "mdd"]].copy()
    eq = pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype=str)
    clave = dict(zip(eq["municipio"].map(normaliza), eq["cvegeo"]))
    mun["cvegeo"] = mun["nombre"].map(normaliza).map(clave)
    sin_clave = set(mun.loc[mun["cvegeo"].isna(), "nombre"]) - {"No identificado"}
    if sin_clave:
        raise SystemExit(f"Municipios de Banxico sin clave INEGI: {sin_clave}")
    mun = mun.rename(columns={"nombre": "municipio"})[["cvegeo", "municipio", "trimestre", "mdd"]]

    suma = mun.groupby("trimestre")["mdd"].sum()
    estatal = ent[ent["entidad"] == "Durango"].set_index("trimestre")["mdd"]
    dif = (suma - estatal.reindex(suma.index)).abs()
    if (dif > TOLERANCIA_MDD).any():
        raise SystemExit(f"Municipios no cuadran con el total de Durango:\n{dif[dif > TOLERANCIA_MDD]}")

    mun.sort_values(["cvegeo", "trimestre"]).to_csv(PROCESSED / "remesas_municipio.csv", index=False)
    ent.sort_values(["entidad", "trimestre"]).to_csv(PROCESSED / "remesas_entidad.csv", index=False)
    print(f"[clean] remesas_municipio.csv: {len(mun):,} filas; remesas_entidad.csv: {len(ent):,} filas; "
          f"máx. diferencia municipios vs. estado: {dif.max():.3f} mdd")


if __name__ == "__main__":
    main()
