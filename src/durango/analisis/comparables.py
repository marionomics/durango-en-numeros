"""Municipios comparables para la web: misma región y tamaño de población similar.

Regla: candidatos de la misma región (ver `REGIONES` en config.py) con población entre la mitad y el doble de la
del municipio. Si son menos de tres, se completa con los municipios más cercanos en tamaño (distancia
|log(pob_j / pob_i)|), de cualquier región: así Gómez Palacio se compara con Lerdo antes que con un municipio
serrano. Máximo cinco; los de la misma región van primero y cada grupo se ordena por esa
distancia.

Entrada: fichas_municipales.csv (población CONAPO 2025).
Salida: data/processed/comparables_municipios.csv con `cvegeo, comparable_cvegeo, orden, misma_region`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from durango.config import PROCESSED, region_de

MINIMO = 3
MAXIMO = 5


def comparables(pob: pd.DataFrame) -> pd.DataFrame:
    """`pob` con columnas `cvegeo`, `region`, `poblacion`."""
    filas = []
    for _, m in pob.iterrows():
        otros = pob[pob["cvegeo"] != m["cvegeo"]].copy()
        otros["dist"] = np.abs(np.log(otros["poblacion"] / m["poblacion"]))
        ratio = otros["poblacion"] / m["poblacion"]
        propios = otros[(otros["region"] == m["region"]) & ratio.between(0.5, 2)].sort_values("dist")
        propios = propios.head(MAXIMO)
        elegidos = [(c, True) for c in propios["cvegeo"]]
        if len(elegidos) < MINIMO:
            resto = otros[~otros["cvegeo"].isin(propios["cvegeo"])].sort_values("dist")
            extra = resto.head(MINIMO - len(elegidos))
            elegidos += list(zip(extra["cvegeo"], extra["region"] == m["region"]))
        for orden, (c, misma) in enumerate(elegidos, start=1):
            filas.append({"cvegeo": m["cvegeo"], "comparable_cvegeo": c, "orden": orden, "misma_region": misma})
    return pd.DataFrame(filas)


def main() -> None:
    f = pd.read_csv(PROCESSED / "fichas_municipales.csv", dtype={"cvegeo": str})
    pob = pd.DataFrame({"cvegeo": f["cvegeo"], "poblacion": f["poblacion_2025"]})
    pob["region"] = pob["cvegeo"].map(region_de)
    res = comparables(pob)
    res.to_csv(PROCESSED / "comparables_municipios.csv", index=False)
    print(f"comparables_municipios.csv: {res['cvegeo'].nunique()} municipios, {len(res)} filas")


if __name__ == "__main__":
    main()
