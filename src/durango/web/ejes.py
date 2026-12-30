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



CIUDADES_WEB = {"Durango, Dgo.": "durango", "Nacional": "pais", "Torreón, Coah.": "torreon"}
QUINCENA = {"1Q": "primera", "2Q": "segunda"}


def _periodo_texto(p: str) -> str:
    """'2026-11' -> 'noviembre de 2026'; '2026-12-1Q' -> 'primera quincena de diciembre de 2026'."""
    partes = p.split("-")
    mes = f"{MESES[int(partes[1]) - 1]} de {partes[0]}"
    return f"{QUINCENA[partes[2]]} quincena de {mes}" if len(partes) == 3 else mes


def precios() -> dict:
    """Precios e inflación: ciudades, componentes, canasta, salarios, municipios y expectativas."""
    inf = pd.read_csv(PROCESSED / "precios_inflacion_ciudades.csv")

    def area(periodicidad: str) -> dict:
        d = inf[inf["periodicidad"] == periodicidad]
        sel = d[d["ciudad"].isin(CIUDADES_WEB)].set_index("ciudad")
        dgo = sel.loc["Durango, Dgo."]
        return {"periodo": _periodo_texto(d["periodo"].iloc[0]),
                **{CIUDADES_WEB[c]: _r(r["var_anual_pct"], 2) for c, r in sel.iterrows()},
                "lugar_durango": int(dgo["lugar"]), "n_ciudades": int(d["n_ciudades"].iloc[0])}

    men = inf[(inf["periodicidad"] == "mensual") & (inf["ciudad"] != "Nacional")].sort_values("var_anual_pct")
    ciudades = [{"ciudad": r.ciudad, "v": _r(r.var_anual_pct, 2)} for r in men.itertuples()]

    comp = pd.read_csv(PROCESSED / "precios_componentes_nacional.csv")
    c = comp[comp["clasificacion"] == "componentes"].set_index("concepto")["var_anual_pct"]
    componentes = [{"nombre": nombre, "v": _r(c[clave], 1)} for nombre, clave in [
        ("Frutas y verduras", "Frutas y verduras"),
        ("Tarifas autorizadas por el gobierno", "Tarifas autorizadas por el gobierno"),
        ("Alimentos procesados, bebidas y tabaco", "Alimentos, bebidas y tabaco"),
        ("Servicios", "Servicios"),
        ("Vivienda", "Vivienda"),
        ("Energéticos", "Energéticos"),
        ("Mercancías no alimenticias", "Mercancías no alimenticias"),
        ("Carnes, huevo y leche (pecuarios)", "Pecuarios"),
    ]]
    ge = pd.read_csv(PROCESSED / "precios_genericos_nacional.csv")
    gen = ge.set_index("generico")["var_anual_pct"]
    destacados = {k: _r(gen[k], 1) for k in ["Jitomate", "Tomate verde", "Chile poblano", "Huevo", "Pollo",
                                             "Carne de res", "Loncherías, fondas, torterías y taquerías",
                                             "Seguro de automóvil"]}

    can = pd.read_csv(PROCESSED / "precios_canasta.csv")
    sal = pd.read_csv(PROCESSED / "precios_salarios.csv").set_index("concepto")
    imss = sal.loc["Salario diario promedio IMSS (estado)"]
    smin = sal.loc["Salario mínimo general diario"]
    mun = pd.read_csv(PROCESSED / "precios_salarios_municipio.csv", dtype={"cvegeo": str})
    mun = mun[mun["puestos_con_salario"] >= 1000].sort_values("var_real_pct")
    exp = pd.read_csv(PROCESSED / "precios_expectativas.csv").set_index("horizonte")
    exp_2027 = exp.loc["cierre de 2027", "general_pct"]
    canasta_urbana = can.set_index(["linea", "ambito"]).loc[("Canasta alimentaria", "Urbano"), "pesos_2026_11"]
    minimo_mensual = sal.loc["Salario mínimo general mensual", "valor_fin"]

    return {
        "corte": f"INPC, {area('mensual')['periodo']} y {area('quincenal')['periodo']}",
        "mensual": area("mensual"),
        "quincenal": area("quincenal"),
        "ciudades": ciudades,
        "pais": {"subyacente": _r(c["Subyacente"], 2), "no_subyacente": _r(c["No subyacente"], 2)},
        "componentes": componentes,
        "destacados": destacados,
        "canasta": [{"linea": r.linea, "ambito": r.ambito, "pesos": _r(r.pesos_2026_11, 2),
                     "pesos_hace_un_anio": _r(r.pesos_2025_11, 2), "var": _r(r.var_anual_pct, 1)}
                    for r in can.itertuples()],
        "salarios": {
            "mes": _periodo_texto(str(imss["fecha_fin"])[:7]),
            "imss": {"ini": _r(imss["valor_ini"], 0), "fin": _r(imss["valor_fin"], 0),
                     "nominal": _r(imss["var_nominal_pct"], 1), "real": _r(imss["var_real_pct"], 1),
                     "inflacion": _r(imss["inflacion_ref_pct"], 2)},
            "minimo": {"anterior": _r(smin["valor_ini"], 2), "nuevo": _r(smin["valor_fin"], 2),
                       "var": _r(smin["var_nominal_pct"], 1), "mensual": _r(minimo_mensual, 2),
                       # Ganancia real si la inflación de 2027 fuera la que esperan los analistas.
                       "real_esperado": _r(((1 + smin["var_nominal_pct"] / 100) / (1 + exp_2027 / 100) - 1) * 100, 1)},
        },
        # Ilustración: canasta alimentaria urbana de cuatro personas contra el salario mínimo mensual de 2027.
        "familia": {"personas": 4, "canasta": _r(canasta_urbana * 4, 2),
                    "pct_minimo": _r(canasta_urbana * 4 / minimo_mensual * 100, 0)},
        "municipios": [{"municipio": r.municipio, "puestos": int(r.puestos_con_salario),
                        "salario": _r(r.salario_diario_fin, 0), "nominal": _r(r.var_nominal_pct, 1),
                        "real": _r(r.var_real_pct, 1), "vigilar": bool(r.vigilar)} for r in mun.itertuples()],
        "expectativas": {"general_2027": _r(exp.loc["cierre de 2027", "general_pct"], 2),
                         "subyacente_2027": _r(exp.loc["cierre de 2027", "subyacente_pct"], 2),
                         "general_2026": _r(exp.loc["cierre de 2026", "general_pct"], 2),
                         "encuesta": "diciembre de 2026"},
    }
