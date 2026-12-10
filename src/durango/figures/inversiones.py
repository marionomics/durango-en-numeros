"""Gráfica del tracker de inversiones (Eje 2).

- inversiones_vs_imss: empleos anunciados contra el cambio de puestos del IMSS en
  manufactura desde agosto de 2025, para el estado y los municipios donde aterrizan los
  proyectos con cifra de empleo.

Entrada: data/processed/inversiones_vs_imss.csv (make analisis).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

MESES = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sep.", "oct.", "nov.", "dic."]


def _mes(aaaamm: str) -> str:
    a, m = aaaamm.split("-")
    return f"{MESES[int(m) - 1]} de {a}"


def inversiones_vs_imss() -> None:
    t = pd.read_csv(PROCESSED / "inversiones_vs_imss.csv")
    t = t[t["cambio_manufactura"].notna()].reset_index(drop=True)
    base, corte = t.loc[0, "base"], t.loc[0, "corte"]
    est = t.iloc[0]
    etiquetas = ["Estado\n(28 proyectos)"] + list(t["municipio"].iloc[1:])
    y = np.arange(len(t)) * 1.0
    alto = 0.36

    fig, ax = e.lienzo(
        titulo=f"Con los 28 proyectos se anunciaron {est['empleos_prometidos'] / 1e3:,.1f} mil empleos; la manufactura\n"
               f"de Durango suma {est['cambio_manufactura'] / 1e3:,.1f} mil puestos desde entonces",
        unidad=f"Empleos anunciados y cambio en puestos de manufactura afiliados al IMSS, {_mes(base)} a {_mes(corte)}",
        fuente="Gobierno de Durango (anuncio del 10 sep. 2025) y notas de prensa, tracker propio; IMSS, datos abiertos.",
        nota="Municipios: suma de los proyectos que dieron cifra de empleo. Los empleos anunciados son proyecciones a\n"
             "varios años; el IMSS registra altas y bajas de todas las empresas. MLS (3,500, La Laguna sin precisar) no se incluye.",
        alto_in=4.4, izq_in=1.35, der_in=0.5,
    )
    ax.barh(y - alto / 2, t["empleos_prometidos"], height=alto, color=e.CONTEXTO, zorder=2)
    ax.barh(y + alto / 2, t["cambio_manufactura"], height=alto, color=e.PRINCIPAL, zorder=2)
    for yi, (p, c) in zip(y, zip(t["empleos_prometidos"], t["cambio_manufactura"])):
        ax.annotate(f"{p:,.0f}", xy=(p, yi - alto / 2), xytext=(4, 0), textcoords="offset points",
                    va="center", fontsize=8.5, color=e.TEXTO_SECUNDARIO)
        ax.annotate(f"{c:+,.0f}".replace("-", "−"), xy=(max(c, 0), yi + alto / 2), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=8.5, fontweight="semibold",
                    color=e.TEXTO)
    ax.set_yticks(y)
    ax.set_yticklabels(etiquetas, fontsize=9)
    ax.get_yticklabels()[0].set_fontweight("semibold")
    ax.invert_yaxis()
    e.rejilla_x(ax, cero=0)
    ax.xaxis.set_major_formatter(e.miles())
    ax.set_xlim(-600, est["empleos_prometidos"] * 1.12)

    # Leyenda directa en la primera fila.
    ax.annotate("Empleos anunciados", xy=(est["empleos_prometidos"], y[0] - alto / 2), xytext=(-6, 0),
                textcoords="offset points", ha="right", va="center", fontsize=8.5, color=e.TEXTO)
    ax.annotate("Puestos nuevos en manufactura (IMSS)", xy=(est["cambio_manufactura"], y[0] + alto / 2),
                xytext=(48, 0), textcoords="offset points", ha="left", va="center", fontsize=8.5,
                color=e.TEXTO_SECUNDARIO)
    e.guardar(fig, "inversiones_vs_imss")
    print(f"[fig] inversiones_vs_imss: {est['empleos_prometidos']:,.0f} anunciados vs "
          f"{est['cambio_manufactura']:+,.0f} en manufactura")


def main() -> None:
    e.aplicar()
    inversiones_vs_imss()


if __name__ == "__main__":
    main()
