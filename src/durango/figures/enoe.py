"""Gráfica de informalidad laboral (ENOE), Durango contra el país, tercer trimestre de cada año."""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e


def informalidad() -> None:
    i = pd.read_csv(PROCESSED / "enoe_indicadores.csv")
    t = i[i["indicador"] == "tasa_informalidad"].pivot(index="trimestre", columns="area", values="valor")
    s = pd.read_csv(PROCESSED / "enoe_sectores.csv")
    man = s[(s["area"] == "Durango") & (s["sector"] == "Manufacturas")].set_index("trimestre")["tasa_informalidad"]
    n = i[(i["indicador"] == "tasa_informalidad") & (i["area"] == "Durango")]["n_muestra"].min()
    x = list(range(len(t)))
    p, u = t.index[0], t.index[-1]
    brecha_p = t.loc[p, "Durango"] - t.loc[p, "Nacional"]
    brecha_u = t.loc[u, "Durango"] - t.loc[u, "Nacional"]

    fig, ax = e.lienzo(
        titulo=f"Durango tenía seis puntos menos de informalidad laboral que el país;\n"
               f"desde {t['Durango'].idxmin()[:4]} subió {t.loc[u, 'Durango'] - t['Durango'].min():.0f} puntos y ya está a su nivel",
        unidad="Tasa de informalidad laboral (TIL1), % de la población ocupada, tercer trimestre",
        fuente=f"INEGI, ENOE, microdatos del tercer trimestre de cada año. Cálculo propio. Corte: {u}.",
        nota=f"Diferencia contra el país: {brecha_p:+.1f} puntos en {p[:4]} y {brecha_u:+.1f} en {u[:4]}. Informalidad en "
             f"manufacturas de Durango: {man[p]:.0f}% ({p[:4]}) y {man[u]:.0f}% ({u[:4]}).\nMuestra estatal: al menos "
             f"{n:,} personas ocupadas por trimestre; diferencias de un año de 1 a 2 puntos pueden ser ruido."
             .replace("-", "−"),
        der_in=0.9,
    )
    ax.plot(x, t["Nacional"], color=e.COMPARACION, linewidth=2, marker="o", markersize=4, zorder=2)
    ax.plot(x, t["Durango"], color=e.PRINCIPAL, linewidth=2.6, marker="o", markersize=5, zorder=3)
    for col, kw in [("Durango", dict(color=e.PRINCIPAL, fontweight="semibold")),
                    ("Nacional", dict(color=e.COMPARACION))]:
        ax.annotate(f"{'País' if col == 'Nacional' else col} {t.loc[u, col]:.1f}", xy=(x[-1], t.loc[u, col]),
                    xytext=(8, 7 if col == "Durango" else -7), textcoords="offset points", va="center",
                    fontsize=9, annotation_clip=False, **kw)
    ax.annotate(f"{t.loc[p, 'Durango']:.1f}", xy=(0, t.loc[p, "Durango"]), xytext=(0, -12),
                textcoords="offset points", ha="center", fontsize=8.5, color=e.PRINCIPAL)
    ax.annotate(f"{t.loc[p, 'Nacional']:.1f}", xy=(0, t.loc[p, "Nacional"]), xytext=(0, 8),
                textcoords="offset points", ha="center", fontsize=8.5, color=e.COMPARACION)
    e.rejilla_y(ax)
    ax.set_ylim(45, 60)
    ax.set_xlim(-0.3, x[-1] + 0.2)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{k[:4]}" for k in t.index])
    e.guardar(fig, "enoe_informalidad")
    print(f"[fig] enoe_informalidad: Durango {t.loc[u, 'Durango']:.1f} vs país {t.loc[u, 'Nacional']:.1f}")


def main() -> None:
    e.aplicar()
    informalidad()


if __name__ == "__main__":
    main()
