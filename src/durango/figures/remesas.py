"""Gráficas de remesas (Eje 3) para el brief y el reporte.

Entradas: data/processed/remesas_entidad.csv, remesas_municipio.csv y
poblacion_municipal_durango.csv (CONAPO, población a mitad de 2025).
Salidas en figures/ (SVG y PNG):
- remesas_indice_entidades: suma móvil de 4 trimestres, índice 4T-2023 = 100.
- remesas_per_capita_municipios: dólares por habitante en 2025, 15 municipios más altos.
- remesas_variacion_municipios: ene–sep 2026 contra ene–sep 2025.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

FUENTE_ENT = "Banxico, SIE, cuadro CE100 (ingresos por remesas por entidad). Corte: 3T-2026."
FUENTE_MUN = "Banxico, SIE, cuadro CE166 (ingresos por remesas por municipio). Corte: 3T-2026."

BASE = "2023Q4"
VECINOS = ["Zacatecas", "Chihuahua", "Coahuila", "Sinaloa"]
ANIO_PC = 2025  # año de las remesas y de la población por habitante
UMBRAL_MDD = 5.0  # mínimo ene–sep 2025 para entrar a la gráfica de variación


def _trimestres(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["anio"] = df["trimestre"].str[:4].astype(int)
    df["q"] = df["trimestre"].str[-1].astype(int)
    df["fecha"] = pd.PeriodIndex(df["trimestre"], freq="Q").to_timestamp(how="end")
    return df


def _separa_etiquetas(valores: dict[str, float], minimo: float) -> dict[str, float]:
    """Mueve verticalmente las etiquetas de final de línea para que no se encimen."""
    orden = sorted(valores.items(), key=lambda kv: kv[1])
    pos: dict[str, float] = {}
    previo = None
    for nombre, v in orden:
        y = v if previo is None else max(v, previo + minimo)
        pos[nombre] = y
        previo = y
    return pos


def indice_entidades() -> None:
    ent = _trimestres(pd.read_csv(PROCESSED / "remesas_entidad.csv"))
    ent = ent.sort_values(["entidad", "trimestre"])
    ent["anual"] = ent.groupby("entidad")["mdd"].transform(lambda s: s.rolling(4).sum())
    tabla = ent.pivot(index="fecha", columns="entidad", values="anual")
    base = tabla.loc[pd.Period(BASE, freq="Q").to_timestamp(how="end")]
    indice = (tabla / base * 100).loc["2019-01-01":]

    ultimo = indice.index[-1]
    dgo = indice.loc[ultimo, "Durango"]
    nac = indice.loc[ultimo, "Nacional"]

    fig, ax = e.lienzo(
        titulo=f"Durango recibe {100 - dgo:.0f}% menos remesas que a fines de 2023;\n"
               "el país ya recuperó ese nivel",
        unidad="Índice, remesas de los últimos 12 meses; 4T-2023 = 100",
        fuente=FUENTE_ENT,
        nota="Cada punto suma los cuatro trimestres previos, en dólares corrientes.",
        der_in=1.05,
    )
    for nombre in VECINOS:
        ax.plot(indice.index, indice[nombre], color=e.CONTEXTO, linewidth=1.2, zorder=2)
    ax.plot(indice.index, indice["Nacional"], color=e.COMPARACION, linewidth=2, zorder=3)
    ax.plot(indice.index, indice["Durango"], color=e.PRINCIPAL, linewidth=2.6, zorder=4)
    ax.scatter([ultimo], [dgo], color=e.PRINCIPAL, s=22, zorder=5)

    e.rejilla_y(ax, cero=100)
    ax.set_ylim(40, 120)
    ax.set_xlim(indice.index[0], ultimo)
    anios = range(2019, 2026)
    ax.set_xticks([pd.Timestamp(f"{a}-12-31") for a in anios] + [ultimo])
    ax.set_xticklabels([str(a) for a in anios] + ["3T-26"])

    finales = {n: indice.loc[ultimo, n] for n in ["Durango", "Nacional", *VECINOS]}
    pos = _separa_etiquetas(finales, minimo=4.2)
    estilo_etq = {
        "Durango": dict(color=e.PRINCIPAL, fontweight="semibold"),
        "Nacional": dict(color=e.COMPARACION, fontweight="medium"),
    }
    for nombre, y in pos.items():
        kw = estilo_etq.get(nombre, dict(color=e.TEXTO_SECUNDARIO))
        ax.annotate(f"{nombre} {finales[nombre]:.0f}", xy=(ultimo, y), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=9, annotation_clip=False,
                    **kw)
    e.guardar(fig, "remesas_indice_entidades")
    print(f"[fig] remesas_indice_entidades: Durango {dgo:.1f}, Nacional {nac:.1f}")


def _municipios(con_no_identificado: bool = False) -> pd.DataFrame:
    mun = _trimestres(pd.read_csv(PROCESSED / "remesas_municipio.csv", dtype={"cvegeo": str}))
    if con_no_identificado:
        return mun
    return mun[mun["municipio"] != "No identificado"]


def per_capita_municipios(n: int = 15) -> None:
    mun = _municipios()
    pob = pd.read_csv(PROCESSED / "poblacion_municipal_durango.csv", dtype={"cvegeo": str})
    pob = pob[(pob["anio"] == ANIO_PC) & (pob["sexo"] == "Total")][["cvegeo", "pob_total"]]
    anual = (mun[mun["anio"] == ANIO_PC].groupby(["cvegeo", "municipio"])["mdd"].sum()
             .reset_index().merge(pob, on="cvegeo", validate="1:1"))
    if len(anual) != 39:
        raise ValueError(f"Remesas y población cruzan {len(anual)} de 39 municipios")
    anual["usd_hab"] = anual["mdd"] * 1e6 / anual["pob_total"]
    estatal = anual["mdd"].sum() * 1e6 / anual["pob_total"].sum()
    top = anual.nlargest(n, "usd_hab").sort_values("usd_hab")

    primero = top.iloc[-1]
    fig, ax = e.lienzo(
        titulo=f"En {primero['municipio']} las remesas equivalen a {primero['usd_hab']:,.0f} dólares\n"
               f"por habitante, {primero['usd_hab'] / estatal:.0f} veces el promedio del estado",
        unidad=f"Dólares por habitante, {ANIO_PC}; {n} municipios con el valor más alto",
        fuente=FUENTE_MUN + f" CONAPO, población a mitad de {ANIO_PC} (proyecciones 2020–2040).",
        nota="Banxico asigna las remesas al municipio donde se cobran, no al de residencia de quien las recibe.",
        alto_in=5.0, izq_in=1.45, der_in=0.55,
    )
    ax.barh(top["municipio"], top["usd_hab"], color=e.PRINCIPAL, height=0.62, zorder=2)
    for y, v in enumerate(top["usd_hab"]):
        ax.text(v + 50, y, f"{v:,.0f}", va="center", fontsize=8.5, color=e.TEXTO)
    ax.axvline(estatal, color=e.COMPARACION, linewidth=1.2, linestyle=(0, (3, 2)), zorder=3)
    ax.text(estatal + 50, -0.9, f"Promedio estatal: {estatal:,.0f}", fontsize=8.5,
            color=e.COMPARACION, va="center")
    e.rejilla_x(ax, cero=0)
    ax.set_ylim(-1.4, len(top) - 0.5)
    ax.set_xlim(0, top["usd_hab"].max() * 1.1)
    ax.xaxis.set_major_formatter(e.miles())
    ax.tick_params(axis="y", labelsize=9, labelcolor=e.TEXTO)
    e.guardar(fig, "remesas_per_capita_municipios")
    print(f"[fig] remesas_per_capita_municipios: promedio estatal {estatal:,.0f} USD")


def variacion_municipios() -> None:
    mun = _municipios(con_no_identificado=True)
    ytd = mun[mun["q"] <= 3].groupby(["municipio", "anio"])["mdd"].sum().unstack()
    estado = ytd.sum()  # incluye "No identificado": cuadra con el total estatal
    ytd = ytd.drop(index="No identificado")
    ytd = ytd.rename(index={"Durango": "Durango (capital)"})
    var_estado = (estado[2026] / estado[2025] - 1) * 100
    sel = ytd[ytd[2025] >= UMBRAL_MDD].copy()
    sel["var"] = (sel[2026] / sel[2025] - 1) * 100
    sel = sel.sort_values("var")
    cobertura = sel[2025].sum() / estado[2025] * 100

    fig, ax = e.lienzo(
        titulo="Las remesas caen en la capital y Gómez Palacio,\n"
               "y suben en varios municipios de los Valles",
        unidad="Variación porcentual, enero–septiembre 2026 contra el mismo periodo de 2025",
        fuente=FUENTE_MUN,
        nota=f"Municipios que recibieron al menos {UMBRAL_MDD:.0f} millones de dólares en ene–sep 2025 "
             f"({len(sel)} de 39; {cobertura:.0f}% del total estatal).",
        alto_in=5.6, izq_in=1.45, der_in=0.3,
    )
    colores = [e.PRINCIPAL if v < 0 else e.CONTEXTO for v in sel["var"]]
    ax.barh(sel.index, sel["var"], color=colores, height=0.62, zorder=2)
    for y, v in enumerate(sel["var"]):
        signo = "−" if v < 0 else "+"
        ax.text(v + (-0.25 if v < 0 else 0.25), y, f"{signo}{abs(v):.1f}",
                ha="right" if v < 0 else "left", va="center", fontsize=8.5, color=e.TEXTO)
    ax.axvline(var_estado, color=e.COMPARACION, linewidth=1.2, linestyle=(0, (3, 2)), zorder=3)
    ax.text(var_estado - 0.3, len(sel) - 0.1, f"Estado: −{abs(var_estado):.1f}",
            ha="right", va="bottom", fontsize=8.5, color=e.COMPARACION)
    e.rejilla_x(ax, cero=0)
    lim = max(abs(sel["var"]).max(), 5) * 1.25
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-0.6, len(sel) + 0.4)
    ax.xaxis.set_major_formatter(e.con_signo())
    ax.tick_params(axis="y", labelsize=9, labelcolor=e.TEXTO)
    e.guardar(fig, "remesas_variacion_municipios")
    print(f"[fig] remesas_variacion_municipios: {len(sel)} municipios, estado {var_estado:.1f}%")


def main() -> None:
    e.aplicar()
    indice_entidades()
    per_capita_municipios()
    variacion_municipios()


if __name__ == "__main__":
    main()
