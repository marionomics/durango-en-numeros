"""Empleo con la ENOE: el último año con datos contra el anterior, ingreso real y cambio por sector.

Entradas: data/processed/enoe_indicadores.csv y enoe_sectores.csv (`make enoe` y la limpieza) e INPC de Banxico
(serie `inpc` de contexto_mensual.csv).

El reporte usa el dato más reciente: los últimos cuatro trimestres publicados (p. ej. "4T2025–3T2026") contra los
cuatro anteriores ("4T2024–3T2025"), para comparar años completos sin efectos de temporada. También van los años
calendario completos desde 2023 (ENOE^N) como contexto; 2019 no se usa aquí (solo donde se cruza con los Censos o el
PIB). Los ingresos se pasan a pesos de 2025 con el INPC promedio de cada trimestre.

Salidas:
- data/processed/enoe_anual.csv: periodo, area, indicador, valor, n_trimestres. Los indicadores de ingreso llevan
  el sufijo `_real` (pesos de 2025). Incluye la tasa de ocupación (ocupados entre población de 15+).
- data/processed/enoe_cambio_sector.csv: sector, area, ocupados, formales e informales del año previo y del último
  año (sufijos `_previo` y `_ultimo`; los periodos van en `periodo_previo` y `periodo_ultimo`), su cambio y la
  aportación de cada sector al cambio de la ocupación total (puntos porcentuales).
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED

INGRESOS = ["ingreso_mensual_mediana", "ingreso_hora_mediana", "ingreso_mensual_mediana_formales",
            "ingreso_mensual_mediana_informales"]


def _inpc_trimestral() -> pd.Series:
    c = pd.read_csv(PROCESSED / "contexto_mensual.csv", parse_dates=["mes"])
    c = c[c["serie"] == "inpc"]
    t = c.groupby(c["mes"].dt.year.astype(str) + "T" + c["mes"].dt.quarter.astype(str))["valor"].mean()
    base = c.loc[c["mes"].dt.year == 2025, "valor"].mean()
    return t / base


def _etiqueta(trims: list[str]) -> str:
    return f"{trims[0][5]}T{trims[0][:4]}–{trims[-1][5]}T{trims[-1][:4]}"


def ventanas(trimestres) -> tuple[list[str], list[str]]:
    """Últimos cuatro trimestres publicados y los cuatro anteriores."""
    q = sorted(trimestres)
    return q[-8:-4], q[-4:]


def _periodos(trimestres: pd.Index) -> dict[str, list[str]]:
    q = [t for t in sorted(trimestres) if t[:4] >= "2023"]
    p = {a: [t for t in q if t.startswith(a)] for a in sorted({t[:4] for t in q})}
    p = {a: ts for a, ts in p.items() if len(ts) == 4}
    previo, ultimo = ventanas(q)
    p[_etiqueta(previo)] = previo
    p[_etiqueta(ultimo)] = ultimo
    return p


def anual() -> pd.DataFrame:
    i = pd.read_csv(PROCESSED / "enoe_indicadores.csv")
    deflactor = _inpc_trimestral()
    falta = set(i["trimestre"]) - set(deflactor.index)
    if falta:
        raise SystemExit(f"Falta el INPC de {sorted(falta)}. Corre: make contexto")
    real = i[i["indicador"].isin(INGRESOS)].copy()
    real["valor"] = real["valor"] / real["trimestre"].map(deflactor)
    real["indicador"] += "_real"
    i = pd.concat([i, real])
    filas = []
    for periodo, trims in _periodos(pd.Index(sorted(i["trimestre"].unique()))).items():
        g = i[i["trimestre"].isin(trims)].groupby(["area", "indicador"])["valor"]
        filas.append(pd.DataFrame({"valor": g.mean(), "n_trimestres": g.count()}).reset_index().assign(periodo=periodo))
    t = pd.concat(filas)[["periodo", "area", "indicador", "valor", "n_trimestres"]]
    # Tasa de ocupación (% de la población de 15+): no depende del nivel de población de los factores de expansión.
    w = t.pivot_table(index=["periodo", "area"], columns="indicador", values="valor")
    tasa = (w["poblacion_ocupada"] / w["poblacion_15_mas"] * 100).rename("valor").reset_index()
    n = t[t["indicador"] == "poblacion_ocupada"].set_index(["periodo", "area"])["n_trimestres"]
    tasa = tasa.assign(indicador="tasa_ocupacion", n_trimestres=tasa.set_index(["periodo", "area"]).index.map(n))
    t = pd.concat([t, tasa])
    t["valor"] = t["valor"].round(2)
    return t


def cambio_sector() -> pd.DataFrame:
    s = pd.read_csv(PROCESSED / "enoe_sectores.csv")
    s["formales"] = s["ocupados"] - s["informales"]
    previo, ultimo = ventanas(s["trimestre"].unique())
    cols = ["ocupados", "formales", "informales"]
    a = s[s["trimestre"].isin(previo)].groupby(["area", "sector"])[cols].mean().add_suffix("_previo")
    b = s[s["trimestre"].isin(ultimo)].groupby(["area", "sector"])[cols].mean().add_suffix("_ultimo")
    w = a.join(b).reset_index()
    total0 = w.groupby("area")["ocupados_previo"].transform("sum")
    for v in cols:
        w[f"cambio_{v}"] = w[f"{v}_ultimo"] - w[f"{v}_previo"]
        w[f"aportacion_{v}_pp"] = (w[f"cambio_{v}"] / total0 * 100).round(2)
    w["cambio_ocupados_pct"] = ((w["ocupados_ultimo"] / w["ocupados_previo"] - 1) * 100).round(1)
    num = [c for c in w.columns if c.startswith(tuple(cols) + ("cambio_",)) and not c.endswith("_pct")]
    w[num] = w[num].round(0).astype(int)
    w["n_muestra_ultimo"] = w.set_index(["area", "sector"]).index.map(
        s[s["trimestre"].isin(ultimo)].groupby(["area", "sector"])["n_muestra"].mean().round(0))
    w = w.assign(periodo_previo=_etiqueta(previo), periodo_ultimo=_etiqueta(ultimo))
    return w.sort_values(["area", "aportacion_ocupados_pp"], ascending=[True, False])


def main() -> None:
    t = anual()
    t.to_csv(PROCESSED / "enoe_anual.csv", index=False)
    c = cambio_sector()
    c.to_csv(PROCESSED / "enoe_cambio_sector.csv", index=False)
    print(f"[analisis] enoe_anual.csv ({len(t)} filas), enoe_cambio_sector.csv ({len(c)} filas)")


if __name__ == "__main__":
    main()
