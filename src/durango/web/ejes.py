"""Datos de las páginas de eje de la web (desempeño, choques externos y factores internos).

Cada función devuelve un diccionario listo para JSON con las series de la gráfica protagonista y las cifras que el
texto cita, para que la web no calcule nada. Las series salen de las mismas tablas de `data/processed/` que las
gráficas del reporte (`src/durango/figures/`), con los mismos cortes.
"""

from __future__ import annotations

import pandas as pd

from durango.config import CVE_ENT_INEGI, PROCESSED
from durango.figures.actividad import aportaciones_tabla

RAMAS_CHOQUE = {"38": "Autopartes", "24": "Confección", "26": "Madera"}
VECINOS = ["Chihuahua", "Coahuila", "Sinaloa", "Zacatecas"]
BASE_REMESAS = "2023Q4"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
INICIO = 2018  # primer año de las series de choques (la confección se compara contra 2018)


def _r(v: float, d: int = 1) -> float:
    return round(float(v), d) + 0.0  # sin −0.0


def desempeno() -> dict:
    t = aportaciones_tabla()
    u, tot = t.attrs["anio"], t.attrs["total"]
    e = pd.read_csv(PROCESSED / "pib_estimacion_2026.csv").set_index(["area", "escenario"])["crec_2026"]
    grupos = [{"grupo": g, "durango": _r(r["Durango"]), "pais": _r(r["Nacional"])}
              for g, r in t.sort_values("Durango").iterrows()]
    return {
        "corte": f"PIB por entidad federativa, {u} (preliminar); estimación 2026 con el ITAEE",
        "anio": u,
        "total": {"durango": _r(tot["Durango"]), "pais": _r(tot["Nacional"])},
        "estimacion_2026": {"durango": _r(e[("Durango", "plano")]), "pais": _r(e[("Nacional", "plano")]),
                            "baja": _r(e[("Durango", "baja")]), "alta": _r(e[("Durango", "tendencia")])},
        "grupos": grupos,
    }


def _mensual(s: pd.Series) -> list[dict]:
    return [{"x": f.strftime("%Y-%m"), "v": _r(v, 1)} for f, v in s.items()]


def choques() -> dict:
    r = pd.read_parquet(PROCESSED / "imss_ramas_mensual.parquet")
    r = r[r["rama"].isin(RAMAS_CHOQUE) & (r["fecha"].dt.year >= INICIO)]
    ramas = r.groupby(["rama", "fecha"])["ta"].sum().unstack(0)
    ramas.index = ramas.index.to_period("M").to_timestamp()
    auto = ramas["38"]
    pico = auto["2023":"2024"].idxmax()
    piso = auto[pico:].idxmin()

    ent = pd.read_csv(PROCESSED / "remesas_entidad.csv").sort_values(["entidad", "trimestre"])
    ent["anual"] = ent.groupby("entidad")["mdd"].transform(lambda s: s.rolling(4).sum())
    tab = ent.pivot(index="trimestre", columns="entidad", values="anual")
    idx = (tab / tab.loc[BASE_REMESAS] * 100).loc["2021Q1":]
    ult_t = idx.index[-1]

    b = pd.read_csv(PROCESSED / "becerros_cruces_mensual.csv", parse_dates=["mes"])
    corte_b = pd.Timestamp(b["ultimo_dia"].iloc[0])
    bec = b[b["puerto"] == "Total"].set_index("mes")["cabezas"]
    anual_b = bec.groupby(bec.index.year).sum()

    return {
        "corte": (f"IMSS, {ramas.index[-1]:%Y-%m}; remesas, {ult_t}; cruces de ganado, "
                  f"{corte_b:%Y-%m-%d}"),
        "autopartes": {
            "serie": _mensual(auto / 1000), "unidad": "miles de puestos",
            "pico": {"x": f"{pico:%Y-%m}", "v": _r(auto[pico] / 1000)},
            "piso": {"x": f"{piso:%Y-%m}", "v": _r(auto[piso] / 1000)},
            "ultimo": {"x": f"{auto.index[-1]:%Y-%m}", "v": _r(auto.iloc[-1] / 1000)},
            "fuente": "IMSS, puestos de trabajo afiliados, rama 38 (equipo de transporte)",
        },
        "ropa_madera": {
            "series": {RAMAS_CHOQUE[k]: _mensual(ramas[k] / 1000) for k in ["24", "26"]},
            "unidad": "miles de puestos",
            "fuente": "IMSS, puestos de trabajo afiliados, ramas 24 (confección) y 26 (madera)",
        },
        "remesas": {
            "series": {n: [{"x": q, "v": _r(v)} for q, v in idx[n].dropna().items()]
                       for n in ["Durango", "Nacional", *VECINOS]},
            "unidad": f"índice, últimos cuatro trimestres; {BASE_REMESAS[:4]}T{BASE_REMESAS[-1]} = 100",
            "ultimo": {n: _r(idx.loc[ult_t, n], 0) for n in ["Durango", "Nacional", *VECINOS]},
            "trimestre": ult_t,
            "fuente": "Banxico, ingresos por remesas por entidad federativa",
        },
        "becerros": {
            # El mes del corte va incompleto: no entra a la gráfica, sí al total anual.
            "serie": [{"x": f"{f:%Y-%m}", "v": _r(v / 1000)} for f, v in bec.items()
                      if not (f.to_period("M") == corte_b.to_period("M") and not corte_b.is_month_end)],
            "unidad": "miles de cabezas al mes",
            "anual": {str(a): int(v) for a, v in anual_b.items()},
            "corte": f"{corte_b:%Y-%m-%d}",
            "fuente": "USDA AMS, Mexico to United States Feeder Cattle Import Summary, todos los puertos",
        },
    }


def internos() -> dict:
    t = pd.read_csv(PROCESSED / "construccion_enec_mensual.csv")
    t["anio"] = t["mes"].str[:4].astype(int)
    t["m"] = t["mes"].str[5:7].astype(int)
    ultimo = int(t.loc[t["anio"] == t["anio"].max(), "m"].max())
    t = t[t["m"] <= ultimo]
    a = t.pivot_table(index=["area", "anio"], columns="variable", values="valor_mdp_real", aggfunc="sum")
    d = a.loc["Durango"] / 1000
    n = a.loc["Nacional"]
    u = int(d.index.max())
    cons = {v: [{"x": str(an), "v": _r(d.loc[an, v], 2)} for an in d.index]
            for v in ["publico", "privado", "agua_riego_saneamiento"]}

    f = pd.read_csv(PROCESSED / "finanzas_indicadores.csv", dtype={"cvegeo": str})
    e = f[(f["ambito"] == "estatal") & (f["cvegeo"] == CVE_ENT_INEGI)].set_index("anio").sort_index()
    uf = int(e.index.max())
    cruce = int(e.index[e["intereses"] > e["inversion_publica"]].min())

    return {
        "corte": f"ENEC, enero a {MESES[ultimo - 1]} de {u}; finanzas públicas estatales, {uf}",
        "construccion": {
            "series": cons, "meses": ultimo, "anio": u,
            "unidad": f"miles de millones de pesos de 2018, enero a {MESES[ultimo - 1]} de cada año",
            "privado_vs_2018": {"durango": _r((d.loc[u, "privado"] / d.loc[2018, "privado"] - 1) * 100, 0),
                                "pais": _r((n.loc[u, "privado"] / n.loc[2018, "privado"] - 1) * 100, 0)},
            "total_anual": {"durango": _r((d.loc[u, "total"] / d.loc[u - 1, "total"] - 1) * 100, 0),
                            "pais": _r((n.loc[u, "total"] / n.loc[u - 1, "total"] - 1) * 100, 1)},
            "fuente": "INEGI, Encuesta Nacional de Empresas Constructoras (ENEC), valor por sector contratante",
        },
        "finanzas": {
            "series": {k: [{"x": str(an), "v": _r(v, 2)} for an, v in e[c].items()]
                       for k, c in [("inversion", "pct_inversion"), ("intereses", "pct_intereses")]},
            "unidad": "porcentaje del gasto total del gobierno estatal",
            "cruce": cruce, "anio": uf,
            "ultimo": {"inversion_mdp": int(round(e.loc[uf, "inversion_publica"] / 1e6)),
                       "intereses_mdp": int(round(e.loc[uf, "intereses"] / 1e6)),
                       "pct_inversion": _r(e.loc[uf, "pct_inversion"]),
                       "pct_inversion_2010": _r(e.loc[2010, "pct_inversion"])},
            "fuente": "INEGI, Estadística de Finanzas Públicas Estatales y Municipales",
        },
    }
