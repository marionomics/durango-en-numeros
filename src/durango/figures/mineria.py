"""Gráfica de producción minera (INEGI): oro y plata de Durango contra el país."""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
BASE = 2019


def _anual(t: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    t = t.assign(anio=t["mes"].str[:4].astype(int), m=t["mes"].str[5:7].astype(int))
    ultimo = t.loc[t["anio"] == t["anio"].max(), "m"].max()
    t = t[(t["m"] <= ultimo) & (t["anio"] >= BASE)]
    return t.pivot_table(index="anio", columns=["metal", "area"], values="volumen", aggfunc="sum"), ultimo


def oro_plata() -> None:
    t = pd.read_csv(PROCESSED / "mineria_mensual.csv", dtype={"cvegeo": str})
    a, ultimo = _anual(t)
    u = a.index[-1]
    per = f"ene–{MESES[ultimo - 1]}"
    pico = {m: a[(m, "Durango")].idxmax() for m in ("oro", "plata")}
    caida = {m: (a.loc[u, (m, "Durango")] / a.loc[pico[m], (m, "Durango")] - 1) * 100 for m in ("oro", "plata")}
    caida_n = {m: (a.loc[u, (m, "Nacional")] / a.loc[pico[m], (m, "Nacional")] - 1) * 100 for m in ("oro", "plata")}

    # Municipios publicados con la mayor pérdida de plata desde el pico estatal.
    mun = a["plata"].drop(columns=["Durango", "Nacional"])
    perd = (mun.loc[u] - mun.loc[pico["plata"]]).sort_values()
    top = [f"{k} ({v / 1000:+.0f} t)".replace("-", "−") for k, v in perd.head(3).items()]

    fig, ax0 = e.lienzo(
        titulo=f"Durango extrae {abs(caida['oro']):.0f}% menos oro y {abs(caida['plata']):.0f}% menos plata que en "
               f"{min(pico.values())};\nel país también cae, pero menos",
        unidad=f"Volumen de producción minera, {per} de cada año, índice {BASE} = 100",
        fuente=f"INEGI, Estadística de la industria minerometalúrgica (BIE). Cálculo propio. Corte: {u}-{ultimo:02d}.",
        nota=f"Desde el pico de Durango, el país cae {abs(caida_n['oro']):.0f}% en oro y {abs(caida_n['plata']):.0f}% en "
             f"plata. Municipios publicados con más plata perdida: {', '.join(top)}.\nINEGI solo publica a los "
             "principales municipios productores; buena parte de la caída del oro está en municipios no publicados.",
        alto_in=4.0,
        der_in=0.75,
    )
    pos = ax0.get_position()
    fig.delaxes(ax0)
    ancho = (pos.width - 0.16) / 2
    for k, metal in enumerate(("oro", "plata")):
        ax = fig.add_axes([pos.x0 + k * (ancho + 0.16), pos.y0, ancho, pos.height])
        anios = list(a.index)
        for area, color, lw in [("Nacional", e.COMPARACION, 2), ("Durango", e.PRINCIPAL, 2.6)]:
            s = a[(metal, area)] / a.loc[BASE, (metal, area)] * 100
            ax.plot(anios, s.values, color=color, linewidth=lw, marker="o", markersize=3)
            ax.annotate(f"{'País' if area == 'Nacional' else area} {s[u]:.0f}", xy=(u, s[u]), xytext=(5, 0),
                        textcoords="offset points", va="center", fontsize=8.5, color=color,
                        fontweight="semibold" if area == "Durango" else "normal", annotation_clip=False)
        ax.axhline(100, color=e.CERO, linewidth=0.8, zorder=1)
        e.rejilla_y(ax)
        ax.set_ylim(40, 180)
        ax.set_xticks([an for an in anios if an % 2 == 1])
        ax.set_title(metal.capitalize(), loc="left", fontsize=10.5, fontweight="semibold", color=e.TEXTO)
        if k == 1:
            ax.set_yticklabels([])
    e.guardar(fig, "mineria_oro_plata")
    print(f"[fig] mineria_oro_plata: oro {caida['oro']:+.0f}% (país {caida_n['oro']:+.0f}) desde {pico['oro']}; "
          f"plata {caida['plata']:+.0f}% (país {caida_n['plata']:+.0f}) desde {pico['plata']}; {top}")


def main() -> None:
    e.aplicar()
    oro_plata()


if __name__ == "__main__":
    main()
