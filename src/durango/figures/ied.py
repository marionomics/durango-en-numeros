"""Gráfica de IED (Eje 2, inversiones prometidas vs. realizadas).

- ied_durango_anual: flujo anual de IED a Durango desde 2006 (cifras actualizadas de la SE).
  El último año completo va en negro, la historia en gris y el año en curso (acumulado
  parcial) en gris claro con etiqueta. Se anota cuánto fue inversión nueva en los años
  recientes, que es la parte que corresponde a plantas o proyectos nuevos.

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


def main() -> None:
    e.aplicar()
    anual()


if __name__ == "__main__":
    main()
