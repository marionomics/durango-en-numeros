"""Gráfica de informalidad laboral (ENOE), Durango contra el país, por trimestre."""

from __future__ import annotations

import pandas as pd
from matplotlib.ticker import MultipleLocator

from durango.config import PROCESSED
from durango.figures import estilo as e


def informalidad() -> None:
    """Informalidad por trimestre (línea punteada) y promedio de los últimos cuatro trimestres (línea continua).

    El texto del reporte compara el promedio del último año con el del año anterior: un trimestre aislado se mueve
    1 a 2 puntos por azar de muestra.
    """
    i = pd.read_csv(PROCESSED / "enoe_indicadores.csv")
    t = i[i["indicador"] == "tasa_informalidad"].pivot(index="trimestre", columns="area", values="valor")
    t = t[~t.index.str.startswith("2019")][["Durango", "Nacional"]]  # 2020–2022 no están en la serie
    m = t.rolling(4).mean()
    c = pd.read_csv(PROCESSED / "enoe_cambio_sector.csv").query("sector == 'Manufacturas' and area == 'Durango'").iloc[0]
    man0, man1 = (c[f"informales_{k}"] / c[f"ocupados_{k}"] * 100 for k in ("previo", "ultimo"))
    u, hace = t.index[-1], t.index[-5]
    x = list(range(len(t)))
    etiq = [k[:4] if k.endswith("T1") else "" for k in t.index]

    fig, ax = e.lienzo(
        titulo=f"En el último año, la informalidad en Durango promedió {m.loc[u, 'Durango']:.1f}%, contra "
               f"{m.loc[hace, 'Durango']:.1f}% un año antes,\ny ya supera a la del país",
        unidad="Tasa de informalidad laboral (TIL1), % de la población ocupada",
        fuente=f"INEGI, ENOE, microdatos trimestrales. Cálculo propio. Corte: {u}.",
        nota=f"Línea continua: promedio de los últimos cuatro trimestres. Línea punteada: cada trimestre. Con una muestra "
             f"estatal de unas 5,800 personas\nocupadas, un trimestre aislado puede moverse 1 a 2 puntos por azar. "
             f"Informalidad en manufacturas de Durango: {man0:.0f}% un año antes y {man1:.0f}% en el último año.",
        der_in=1.1,
    )
    for col, color, ancho in (("Nacional", e.COMPARACION, 2.4), ("Durango", e.PRINCIPAL, 2.8)):
        ax.plot(x, t[col], color=color, linewidth=1.1, alpha=0.6, linestyle=(0, (2, 2)), zorder=2)
        ax.plot(x, m[col], color=color, linewidth=ancho, zorder=3)
    for col, dy, kw in [("Durango", 8, dict(color=e.PRINCIPAL, fontweight="semibold")),
                        ("Nacional", -8, dict(color=e.COMPARACION))]:
        ax.annotate(f"{'País' if col == 'Nacional' else col} {m.loc[u, col]:.1f}", xy=(x[-1], m.loc[u, col]),
                    xytext=(8, dy), textcoords="offset points", va="center", fontsize=9, annotation_clip=False, **kw)
    ih = list(t.index).index(hace)
    ax.annotate(f"{m.loc[hace, 'Durango']:.1f}", xy=(ih, m.loc[hace, "Durango"]), xytext=(0, -13),
                textcoords="offset points", ha="center", fontsize=8.5, color=e.PRINCIPAL)
    ax.scatter([ih, x[-1]], [m.loc[hace, "Durango"], m.loc[u, "Durango"]], color=e.PRINCIPAL, s=22, zorder=4)
    e.rejilla_y(ax)
    ax.set_ylim(46, 58)
    ax.set_xlim(-0.5, x[-1] + 0.3)
    ax.set_xticks(x)
    ax.set_xticklabels(etiq)
    ax.tick_params(axis="x", length=0)
    e.guardar(fig, "enoe_informalidad")
    print(f"[fig] enoe_informalidad: promedio 4T {hace} {m.loc[hace, 'Durango']:.1f} -> {u} {m.loc[u, 'Durango']:.1f}; "
          f"país {m.loc[u, 'Nacional']:.1f}")


CORTOS = {"Servicios sociales": "Servicios sociales (educación, salud)",
          "Servicios profesionales y financieros": "Servicios profesionales y financieros"}


def aportaciones_sector() -> None:
    """Cambio de ocupados formales e informales por sector en el último año con datos (dos paneles, miles)."""
    c = pd.read_csv(PROCESSED / "enoe_cambio_sector.csv")
    p0, p1 = c["periodo_previo"].iloc[0], c["periodo_ultimo"].iloc[0]
    d = c[c["area"] == "Durango"].set_index("sector")
    n = c[c["area"] == "Nacional"].set_index("sector")
    cf, ci = d["cambio_formales"].sum(), d["cambio_informales"].sum()
    pf, pi = (n[f"cambio_{v}"].sum() / n[f"{v}_previo"].sum() * 100 for v in ("formales", "informales"))
    ne = d.loc["No especificado", "cambio_ocupados"]
    d = d.drop("No especificado").select_dtypes("number").sort_values("cambio_formales", ascending=False) / 1e3
    fig, ax = e.lienzo(
        titulo=f"En el último año, Durango sumó {ci / 1e3:,.0f} mil personas ocupadas en la informalidad\n"
               f"y tuvo {abs(cf) / 1e3:,.0f} mil {'menos' if cf < 0 else 'más'} en empleos formales",
        unidad=f"Cambio de la población ocupada por sector, {p1} contra {p0}, miles de personas",
        fuente="INEGI, ENOE, microdatos trimestrales (promedio de cuatro trimestres). Cálculo propio.",
        nota=(f"Total: formales {cf / 1e3:+,.1f} mil ({cf / c.loc[c['area'] == 'Durango', 'formales_previo'].sum() * 100:+.1f}%), informales "
              f"{ci / 1e3:+,.1f} mil; en el país, formales {pf:+.1f}% e informales {pi:+.1f}%. "
              f"Sin sector especificado: {ne / 1e3:+,.1f} mil.\n"
              "Informal: tasa de informalidad laboral TIL1 del INEGI. Muestra estatal de unas 6,000 personas ocupadas "
              "por trimestre: un cambio de\npocos miles de personas en un sector puede ser azar.").replace("-", "−"),
        alto_in=5.2, izq_in=2.55, der_in=0.3,
    )
    pos = ax.get_position()
    ax.remove()
    gap = 0.04
    ancho = (pos.width - gap) / 2
    ejes = [fig.add_axes([pos.x0, pos.y0, ancho, pos.height]),
            fig.add_axes([pos.x0 + ancho + gap, pos.y0, ancho, pos.height])]
    lim = max(d[["cambio_formales", "cambio_informales"]].abs().max()) + 2.5
    y = list(range(len(d)))[::-1]
    for k, (eje, col, color, nombre) in enumerate(zip(
            ejes, ["cambio_formales", "cambio_informales"], [e.COMPARACION, e.PRINCIPAL], ["Formales", "Informales"])):
        eje.barh(y, d[col], height=0.62, color=color, zorder=2)
        for yi, v in zip(y, d[col]):
            txt = f"{v:+.1f}".replace("-", "−") if round(v, 1) != 0 else "0.0"
            eje.text(v + (0.35 if v >= 0 else -0.35), yi, txt, va="center", ha="left" if v >= 0 else "right",
                     fontsize=8, color=e.TEXTO)
        e.rejilla_x(eje, cero=0)
        eje.set_xlim(-lim - 2, lim)
        eje.xaxis.set_major_locator(MultipleLocator(5))
        eje.xaxis.set_major_formatter(e.con_signo(0))
        eje.set_ylim(-0.6, len(d) - 0.4)
        eje.set_title(nombre, loc="center", fontsize=10, fontweight="semibold", color=color, pad=6)
        eje.set_yticks(y)
        eje.tick_params(axis="y", length=0, labelsize=8.5, labelcolor=e.TEXTO)
        eje.set_yticklabels([CORTOS.get(x, x) for x in d.index] if k == 0 else [])
    e.guardar(fig, "enoe_aportaciones_sector")
    print(f"[fig] enoe_aportaciones_sector: {p1} contra {p0}; formales {cf:+,.0f}, informales {ci:+,.0f}")


def main() -> None:
    e.aplicar()
    informalidad()
    aportaciones_sector()


if __name__ == "__main__":
    main()
