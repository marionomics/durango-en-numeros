"""Indicadores de la ENOE (INEGI) para Durango y el país, a partir de los microdatos.

Entrada: data/raw/enoe/*trim*_csv.zip (los cuatro trimestres de 2019 y de 2023 en adelante; se bajan con
`make enoe`). Se usa la tabla sociodemográfica (SDEM).

Criterios de INEGI para la población de 15 años y más: residentes habituales (c_res 1 o 3), entrevista
completa (r_def = 0) y edad de 15 a 98 años. Factor de expansión: fac_tri (fac en 2019).

Salidas:
- data/processed/enoe_indicadores.csv: trimestre, area, indicador, valor, n_muestra.
  Indicadores: poblacion_ocupada, tasa_desocupacion (% de la PEA), tasa_informalidad (TIL1, % de
  ocupados con empleo informal), ingreso_mensual_mediana (pesos corrientes, ocupados con ingreso > 0),
  horas_semana_promedio.
- data/processed/enoe_sectores.csv: trimestre, area, sector (rama_est2), ocupados, informales,
  tasa_informalidad, n_muestra.
"""

from __future__ import annotations

import re
import zipfile

import numpy as np
import pandas as pd

from durango.config import PROCESSED, RAW

SECTORES = {
    1: "Agropecuario", 2: "Minería y electricidad", 3: "Manufacturas", 4: "Construcción", 5: "Comercio",
    6: "Restaurantes y alojamiento", 7: "Transportes y comunicaciones",
    8: "Servicios profesionales y financieros", 9: "Servicios sociales", 10: "Servicios diversos",
    11: "Gobierno", 12: "No especificado",
}
COLUMNAS = ["ent", "r_def", "c_res", "eda", "clase1", "clase2", "emp_ppal", "rama_est2", "ingocup",
            "hrsocup", "fac"]


def _lee(ruta) -> tuple[str, pd.DataFrame]:
    m = re.search(r"(\d{4})_?trim(\d)", ruta.name)
    trimestre = f"{m.group(1)}T{m.group(2)}"
    with zipfile.ZipFile(ruta) as z:
        nombre = next(n for n in z.namelist() if re.search(r"sdemt\d+\.csv$", n, re.I))
        with z.open(nombre) as f:
            d = pd.read_csv(f, encoding="latin-1", low_memory=False)
    d.columns = [c.lower().strip() for c in d.columns]
    d = d.rename(columns={"cve_ent": "ent", "fac_tri": "fac"})
    faltan = set(COLUMNAS) - set(d.columns)
    if faltan:
        raise SystemExit(f"{ruta.name}: faltan columnas {faltan}")
    d = d[COLUMNAS].apply(pd.to_numeric, errors="coerce")
    d = d[(d["r_def"] == 0) & d["c_res"].isin([1, 3]) & d["eda"].between(15, 98)]
    return trimestre, d


def _mediana_ponderada(x: pd.Series, w: pd.Series) -> float:
    orden = np.argsort(x.values)
    x, w = x.values[orden], w.values[orden]
    acum = np.cumsum(w)
    return float(x[np.searchsorted(acum, acum[-1] / 2)])


def _indicadores(d: pd.DataFrame) -> list[tuple[str, float, int]]:
    pea = d[d["clase1"] == 1]
    ocu = d[d["clase2"] == 1]
    con_ing = ocu[ocu["ingocup"] > 0]
    return [
        ("poblacion_ocupada", ocu["fac"].sum(), len(ocu)),
        ("tasa_desocupacion", pea.loc[pea["clase2"] == 2, "fac"].sum() / pea["fac"].sum() * 100, len(pea)),
        ("tasa_informalidad", ocu.loc[ocu["emp_ppal"] == 1, "fac"].sum() / ocu["fac"].sum() * 100, len(ocu)),
        ("ingreso_mensual_mediana", _mediana_ponderada(con_ing["ingocup"], con_ing["fac"]), len(con_ing)),
        ("horas_semana_promedio", np.average(ocu["hrsocup"], weights=ocu["fac"]), len(ocu)),
    ]


def main() -> None:
    archivos = sorted((RAW / "enoe").glob("*trim*_csv.zip"))
    if not archivos:
        raise SystemExit("No hay microdatos en data/raw/enoe. Corre: make enoe")
    ind, sec = [], []
    for ruta in archivos:
        trimestre, d = _lee(ruta)
        for area, sub in [("Durango", d[d["ent"] == 10]), ("Nacional", d)]:
            for nombre, valor, n in _indicadores(sub):
                ind.append(dict(trimestre=trimestre, area=area, indicador=nombre, valor=round(valor, 2),
                                n_muestra=n))
            ocu = sub[sub["clase2"] == 1]
            g = ocu.groupby("rama_est2")
            t = pd.DataFrame({
                "ocupados": g["fac"].sum(),
                "informales": ocu[ocu["emp_ppal"] == 1].groupby("rama_est2")["fac"].sum(),
                "n_muestra": g.size(),
            }).fillna(0)
            t["tasa_informalidad"] = (t["informales"] / t["ocupados"] * 100).round(1)
            t["sector"] = t.index.map(lambda k: SECTORES.get(int(k), "No especificado"))
            sec.append(t.reset_index(drop=True).assign(trimestre=trimestre, area=area))
        print(f"[enoe] {trimestre}: {len(d):,} personas de 15+ años ({(d['ent'] == 10).sum():,} en Durango)")
    ind = pd.DataFrame(ind)
    sec = pd.concat(sec)
    sec = sec.groupby(["trimestre", "area", "sector"], as_index=False)[["ocupados", "informales", "n_muestra"]].sum()
    sec["tasa_informalidad"] = (sec["informales"] / sec["ocupados"] * 100).round(1)
    sec[["ocupados", "informales"]] = sec[["ocupados", "informales"]].round(0).astype(int)
    ind.to_csv(PROCESSED / "enoe_indicadores.csv", index=False)
    sec.to_csv(PROCESSED / "enoe_sectores.csv", index=False)
    print(f"[clean] enoe_indicadores.csv ({len(ind)} filas), enoe_sectores.csv ({len(sec)} filas)")


if __name__ == "__main__":
    main()
