"""Gráficas de la matriz de oportunidades (Censos Económicos 2019 y 2024).

- oportunidades_matriz: subsectores con 1,000 ocupados o más; eje x especialización (coeficiente de localización,
  escala logarítmica), eje y ventaja contra el país (crecimiento del personal ocupado 2018–2023 en Durango menos el del país
  en el mismo subsector). Los comerciables en negro, con nombre.
- oportunidades_productividad: los subsectores comerciables, valor agregado por ocupado como % del nacional.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

FUENTE = "INEGI, Censos Económicos 2019 y 2024, datos abiertos homologados a SCIAN 2023. Cálculo propio."
CORTOS = {"336": "Equipo de transporte", "311": "Alimentos", "212": "Minería", "321": "Madera",
          "315": "Ropa", "484": "Autotransporte de carga", "332": "Productos metálicos", "337": "Muebles",
          "327": "Minerales no metálicos", "333": "Maquinaria", "326": "Plástico y hule", "312": "Bebidas",
          "721": "Hoteles", "213": "Servicios a la minería", "335": "Equipo eléctrico", "331": "Metálicas básicas",
          "325": "Química", "322": "Papel", "323": "Impresión"}
TOPE = 60


def _datos() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "oportunidades_subsector.csv", dtype={"codigo": str})


def matriz() -> None:
    m = _datos()
    c = m[m["comerciable"]]
    ss = pd.read_csv(PROCESSED / "censos_shift_share.csv").set_index("sector").loc["total"]
    fig, ax = e.lienzo(
        titulo="Durango gana personal ocupado en lo que ya sabe hacer: equipo de transporte creció\n"
               f"{c.set_index('codigo').loc['336', 'crec_po_dgo']:.0f}% contra "
               f"{c.set_index('codigo').loc['336', 'crec_po_nac']:.0f}% en el país; ropa y madera se quedan atrás",
        unidad="Especialización (eje horizontal) contra crecimiento del personal ocupado de 2018 a 2023 frente al mismo "
               "subsector del país",
        fuente=FUENTE,
        nota="Especialización: peso del subsector en el personal ocupado de Durango entre su peso en el país (2 = el doble). "
             "Tamaño del punto: ocupados en 2023.\nEn negro, lo que se vende fuera del estado (minería, "
             "manufactura, carga y hoteles); en gris, comercio y servicios locales. Puntos cortados en ±"
             f"{TOPE} pp.\nDe {ss['cambio']:+,.0f} ocupados, {ss['efecto_competitivo']:+,.0f} se explican porque "
             "Durango creció más que el país en los mismos subsectores. Carga: el IMSS no muestra la misma caída.",
        alto_in=5.6, izq_in=0.55, der_in=0.3,
    )
    for d, color, z in [(m[~m["comerciable"]], e.CONTEXTO, 2), (c, e.PRINCIPAL, 3)]:
        ax.scatter(d["cl"], d["ventaja_pp"].clip(-TOPE, TOPE), s=d["po_2023"] / 90, color=color,
                   edgecolor="white", linewidth=0.6, zorder=z, alpha=0.9)
    ax.set_xscale("log")
    ax.axvline(1, color=e.CERO, linewidth=0.9, zorder=1)
    ax.axhline(0, color=e.CERO, linewidth=0.9, zorder=1)
    desp = {"212": (6, 6), "213": (-6, -8), "336": (8, 4), "331": (6, -2), "327": (6, 4), "311": (8, 2),
            "321": (6, -6), "315": (6, -2), "484": (6, -4), "337": (6, 2), "312": (-4, 8), "721": (6, 2),
            "326": (6, -6), "325": (-6, 6), "332": (6, -2), "333": (6, -6), "322": (-6, -8), "335": (-6, -8),
            "323": (-6, 6)}
    for r in c.itertuples():
        dx, dy = desp.get(r.codigo, (6, 2))
        ax.annotate(CORTOS.get(r.codigo, r.codigo), xy=(r.cl, np.clip(r.ventaja_pp, -TOPE, TOPE)),
                    xytext=(dx, dy), textcoords="offset points", fontsize=7.5, color=e.TEXTO,
                    ha="left" if dx > 0 else "right", va="center")
    kw = dict(fontsize=8, color=e.TEXTO_SECUNDARIO, style="italic")
    ax.text(0.98, 0.98, "Motores", transform=ax.transAxes, ha="right", va="top", **kw)
    ax.text(0.98, 0.02, "En riesgo", transform=ax.transAxes, ha="right", va="bottom", **kw)
    ax.text(0.02, 0.98, "Emergentes", transform=ax.transAxes, ha="left", va="top", **kw)
    ax.text(0.02, 0.02, "Rezagados", transform=ax.transAxes, ha="left", va="bottom", **kw)
    ax.set_xlim(0.25, 14)
    ax.set_ylim(-TOPE - 8, TOPE + 8)
    ax.set_xticks([0.25, 0.5, 1, 2, 4, 8])
    ax.set_xticklabels(["0.25", "0.5", "1", "2", "4", "8"])
    ax.yaxis.set_major_formatter(e.con_signo())
    ax.set_ylabel("Puntos porcentuales", fontsize=8.5, color=e.TEXTO_SECUNDARIO)
    ax.grid(True, color=e.REJILLA, linewidth=0.6)
    ax.set_axisbelow(True)
    e.guardar(fig, "oportunidades_matriz")
    print(f"[fig] oportunidades_matriz: {len(m)} subsectores, {len(c)} comerciables")


def productividad() -> None:
    c = _datos()
    c = c[c["comerciable"]].sort_values("po_2023").tail(14)
    c["productividad_rel"] = c["productividad_rel_rama"]
    t = c.set_index("codigo")
    fig, ax = e.lienzo(
        titulo=f"El mayor empleador industrial produce poco por persona: en equipo de transporte,\n"
               f"cada ocupado genera {t.loc['336', 'productividad_rel']:.0f}% de lo que uno del país "
               f"y gana {t.loc['336', 'remuneracion_rel_rama']:.0f}% de su remuneración",
        unidad="Valor agregado por persona ocupada en Durango como % del nacional, comparando cada rama con la misma "
               "rama del país, 2023",
        fuente=FUENTE,
        nota="100 = igual que el país. Subsectores que venden fuera del estado, ordenados por personal ocupado en "
             "Durango (entre paréntesis, miles).\nEn equipo de transporte, casi todo es fabricación de autopartes. "
             "Un valor bajo indica procesos de ensamble o de menor "
             "valor dentro de la rama,\nno necesariamente empresas menos eficientes. Minería: 2023 trae la caída de volumen de oro y plata.",
        alto_in=5.2, izq_in=1.75, der_in=0.4,
    )
    y = np.arange(len(c))
    color = [e.PRINCIPAL if v < 100 else e.CONTEXTO for v in c["productividad_rel"]]
    ax.barh(y, c["productividad_rel"], height=0.66, color=color, zorder=2)
    for i, v in enumerate(c["productividad_rel"]):
        ax.annotate(f"{v:.0f}", xy=(v, i), xytext=(3, 0), textcoords="offset points", va="center",
                    fontsize=7.5, color=e.TEXTO)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{CORTOS.get(k, k)} ({p / 1000:.1f})" for k, p in zip(c["codigo"], c["po_2023"])],
                       fontsize=8.5)
    e.rejilla_x(ax, cero=None)
    ax.axvline(100, color=e.CERO, linewidth=0.9, zorder=3)
    ax.set_xlim(0, max(210, c["productividad_rel"].max() * 1.1))
    e.guardar(fig, "oportunidades_productividad")
    print(f"[fig] oportunidades_productividad: {len(c)} subsectores")


def main() -> None:
    e.aplicar()
    matriz()
    productividad()


if __name__ == "__main__":
    main()
