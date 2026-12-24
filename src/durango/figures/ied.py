"""Gráfica de IED (Eje 2, inversiones prometidas vs. realizadas).

- ied_durango_anual: flujo anual de IED a Durango desde 2006 (cifras actualizadas de la SE).
  El último año completo va en negro, la historia en gris y el año en curso (acumulado
  parcial) en gris claro con etiqueta. Se anota cuánto fue inversión nueva en los años
  recientes, que es la parte que corresponde a plantas o proyectos nuevos.

- ied_durango_tipo: el mismo flujo desde 2015, apilado por tipo (nuevas, reinversión de
  utilidades, cuentas entre compañías, que puede ser negativa) con el total como punto.

Entrada: data/processed/ied_entidad_tipo.csv (make se_ied && make clean).
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

FUENTE = "Secretaría de Economía, Registro Nacional de Inversiones Extranjeras, cifras actualizadas."
MESES = {1: "marzo", 2: "junio", 3: "septiembre"}


def _serie() -> tuple[pd.DataFrame, int, int]:
    t = pd.read_csv(PROCESSED / "ied_entidad_tipo.csv")
    d = t[(t["serie"] == "actualizada") & (t["entidad"] == "Durango")]
    anio_ult, trim_ult = max(zip(d["anio"], d["trimestre"]))
    ult = d.groupby("anio")["trimestre"].transform("max")
    d = d[d["trimestre"] == ult].pivot(index="anio", columns="tipo", values="acumulado_mdd")
    return d, anio_ult, trim_ult


def anual() -> None:
    d, anio_ult, trim_ult = _serie()
    parcial = trim_ult < 4
    completo = anio_ult - 1 if parcial else anio_ult
    total = d["total"]
    previos = total.loc[: completo - 1]
    minimo_desde = previos[previos <= total[completo]].index.max()
    desde = f"su nivel más bajo desde {minimo_desde}" if pd.notna(minimo_desde) else "su nivel más bajo de la serie"
    pico = total.loc[completo - 4: completo - 1].idxmax()

    nota = (f"{anio_ult}, enero a {MESES[trim_ult]} (barra gris claro). Nuevas inversiones es la parte que "
            "no viene de\nreinversión de utilidades ni de cuentas entre compañías.") if parcial else None
    fig, ax = e.lienzo(
        titulo=f"La inversión extranjera registrada en Durango cayó a {total[completo]:,.0f} mdd\n"
               f"en {completo}, {desde}",
        unidad="Flujo anual de inversión extranjera directa, millones de dólares corrientes",
        fuente=FUENTE,
        nota=nota,
        alto_in=4.3,
    )
    colores = [e.PRINCIPAL if a == completo else e.CONTEXTO if a > completo else e.COMPARACION
               for a in total.index]
    ax.bar(total.index, total.values, width=0.72, color=colores, zorder=2)
    e.rejilla_y(ax, cero=0)
    ax.yaxis.set_major_formatter(e.miles())

    for a in [pico, completo] + ([anio_ult] if parcial else []):
        v = total[a]
        ax.annotate(f"{v:,.0f}", xy=(a, max(v, 0)), xytext=(0, 3), textcoords="offset points",
                    ha="center", va="bottom", fontsize=8.5, linespacing=1.1,
                    color=e.TEXTO if a == completo else e.TEXTO_SECUNDARIO,
                    fontweight="semibold" if a == completo else "normal")

    # Nuevas inversiones en los años recientes (arriba a la izquierda, sobre barras bajas).
    def mdd(v: float) -> str:
        return "confidencial" if pd.isna(v) else f"{v:,.0f} mdd"

    nuevas = d["nuevas"]
    texto = (f"De ese total, nuevas inversiones: {mdd(nuevas[completo - 1])} en {completo - 1}\n"
             f"y {mdd(nuevas[completo])} en {completo}")
    if parcial:
        texto += f"; {mdd(nuevas[anio_ult])} en ene–{MESES[trim_ult][:3]} de {anio_ult}"
    ax.text(0.01, 0.99, texto, transform=ax.transAxes, ha="left", va="top", fontsize=8.5,
            color=e.TEXTO_SECUNDARIO, linespacing=1.35)

    ax.set_xlim(total.index.min() - 0.6, total.index.max() + 0.6)
    ax.set_ylim(min(0, total.min() * 1.1), total.max() * 1.18)
    ax.set_xticks([a for a in total.index if a % 2 == 0 or a == total.index.max()])
    ax.set_xticklabels([str(a) for a in ax.get_xticks()])
    e.guardar(fig, "ied_durango_anual")
    print(f"[fig] ied_durango_anual: {completo} = {total[completo]:.1f} mdd ({desde}); "
          f"{anio_ult}-{trim_ult}T = {total[anio_ult]:.1f}")


TIPOS = [  # (columna, etiqueta, color)
    ("nuevas", "Nuevas inversiones", e.PRINCIPAL),
    ("reinversion", "Reinversión de utilidades", e.COMPARACION),
    ("cuentas_entre_companias", "Cuentas entre compañías", e.CONTEXTO),
]
DESDE_TIPO = 2015


def por_tipo() -> None:
    d, anio_ult, trim_ult = _serie()
    d = d.loc[DESDE_TIPO:]
    parcial = trim_ult < 4
    completo = anio_ult - 1 if parcial else anio_ult
    x = d.index.to_numpy()

    fig, ax = e.lienzo(
        # Sin año base arbitrario: el título describe lo último (nuevas en cero desde 2024, reinversión en 2026).
        titulo=f"Desde {completo - 1} casi no llega inversión extranjera nueva a Durango; la reinversión\n"
               f"de las empresas ya instaladas repunta en {anio_ult}",
        unidad="Flujo anual de inversión extranjera directa por tipo, millones de dólares corrientes",
        fuente=FUENTE,
        nota=(f"{anio_ult}: enero a {MESES[trim_ult]}. " if parcial else "")
             + "Cuentas entre compañías: préstamos netos de la matriz; es negativa cuando la filial le paga.\n"
               "Montos confidenciales cuentan como cero. El punto es el total.",
        alto_in=4.9,
    )
    caja = ax.get_position()  # espacio arriba para la leyenda y la fila de totales
    ax.set_position([caja.x0, caja.y0, caja.width, caja.height - 0.07])
    arriba = pd.Series(0.0, index=d.index)
    abajo = pd.Series(0.0, index=d.index)
    for col, _, color in TIPOS:
        v = d[col].fillna(0)
        pos, neg = v.clip(lower=0), v.clip(upper=0)
        ax.bar(x, pos, bottom=arriba, width=0.7, color=color, edgecolor=e.FONDO, linewidth=0.8, zorder=2)
        ax.bar(x, neg, bottom=abajo, width=0.7, color=color, edgecolor=e.FONDO, linewidth=0.8, zorder=2)
        arriba += pos
        abajo += neg
    tot = d["total"]
    ax.scatter(x, tot, s=26, color=e.FONDO, edgecolor=e.PRINCIPAL, linewidth=1.4, zorder=4)
    # Fila de totales arriba de la gráfica, en lugar de etiquetas sobre barras que no los representan.
    ax.text(x.min() - 0.6, 1.0, "Total", transform=ax.get_xaxis_transform(), ha="right",
            va="top", fontsize=8.5, fontweight="semibold", color=e.TEXTO)
    for a in x:
        ax.text(a, 1.0, f"{tot[a]:,.0f}", transform=ax.get_xaxis_transform(), ha="center",
                va="top", fontsize=8.5, fontweight="semibold" if a == completo else "normal",
                color=e.TEXTO if a == completo else e.TEXTO_SECUNDARIO)

    e.rejilla_y(ax, cero=0)
    ax.yaxis.set_major_formatter(e.con_signo())
    ax.set_xlim(x.min() - 0.6, x.max() + 0.6)
    ax.set_ylim(abajo.min() * 1.25, arriba.max() * 1.12)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{a}\nene–{MESES[trim_ult][:3]}" if parcial and a == anio_ult else str(a)
                        for a in x], fontsize=8.5)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=l) for _, l, c in TIPOS], loc="upper left",
              ncol=3, fontsize=8.5, handlelength=1, handleheight=1, borderaxespad=0,
              bbox_to_anchor=(0, 1.13))
    e.guardar(fig, "ied_durango_tipo")
    print(f"[fig] ied_durango_tipo: {completo} nuevas={d.loc[completo, 'nuevas']}, "
          f"reinv={d.loc[completo, 'reinversion']:.0f}, cuentas={d.loc[completo, 'cuentas_entre_companias']:.0f}")


def main() -> None:
    e.aplicar()
    anual()
    por_tipo()


if __name__ == "__main__":
    main()
