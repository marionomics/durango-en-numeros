"""Gráfica de informalidad laboral (ENOE), Durango contra el país, por trimestre."""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e


def informalidad() -> None:
    i = pd.read_csv(PROCESSED / "enoe_indicadores.csv")
    t = i[i["indicador"] == "tasa_informalidad"].pivot(index="trimestre", columns="area", values="valor")
    base = t[t.index.str.startswith("2019")].mean()
    t = t[~t.index.str.startswith("2019")]
    s = pd.read_csv(PROCESSED / "enoe_sectores.csv")
    man = s[(s["area"] == "Durango") & (s["sector"] == "Manufacturas")].set_index("trimestre")
    man = man["informales"] / man["ocupados"] * 100
    u = t.index[-1]
    piso = t["Durango"].idxmin()
    seguidos = 0
    for a, b in zip(t["Durango"][::-1][1:], t["Durango"][::-1]):
        if b > a:
            seguidos += 1
        else:
            break
    x = list(range(len(t)))
    etiq = [k[:4] if k.endswith("T1") else "" for k in t.index]

    fig, ax = e.lienzo(
        titulo=f"La informalidad en Durango sube desde {piso[:4]} y ya supera a la del país;\n"
               f"subió {seguidos} trimestres seguidos",
        unidad="Tasa de informalidad laboral (TIL1), % de la población ocupada, por trimestre",
        fuente=f"INEGI, ENOE, microdatos trimestrales. Cálculo propio. Corte: {u}.",
        nota=f"Promedio de 2019: Durango {base['Durango']:.1f}, país {base['Nacional']:.1f}. Informalidad en manufacturas "
             f"de Durango: {man[piso]:.0f}% en {piso} y {man[u]:.0f}% en {u}.\nMuestra estatal de unas 5,800 personas "
             "ocupadas por trimestre; un trimestre aislado puede moverse 1 a 2 puntos por azar.",
        der_in=0.9,
    )
    ax.plot(x, t["Nacional"], color=e.COMPARACION, linewidth=2, zorder=2)
    ax.plot(x, t["Durango"], color=e.PRINCIPAL, linewidth=2.6, marker="o", markersize=3.5, zorder=3)
    for col, dy, kw in [("Durango", 7, dict(color=e.PRINCIPAL, fontweight="semibold")),
                        ("Nacional", -7, dict(color=e.COMPARACION))]:
        ax.annotate(f"{'País' if col == 'Nacional' else col} {t.loc[u, col]:.1f}", xy=(x[-1], t.loc[u, col]),
                    xytext=(8, dy), textcoords="offset points", va="center", fontsize=9, annotation_clip=False, **kw)
    ip = list(t.index).index(piso)
    ax.annotate(f"{t.loc[piso, 'Durango']:.1f}", xy=(ip, t.loc[piso, "Durango"]), xytext=(0, -12),
                textcoords="offset points", ha="center", fontsize=8.5, color=e.PRINCIPAL)
    e.rejilla_y(ax)
    ax.set_ylim(46, 58)
    ax.set_xlim(-0.5, x[-1] + 0.3)
    ax.set_xticks(x)
    ax.set_xticklabels(etiq)
    ax.tick_params(axis="x", length=0)
    e.guardar(fig, "enoe_informalidad")
    print(f"[fig] enoe_informalidad: piso {piso} {t.loc[piso, 'Durango']:.1f}; {u} Durango {t.loc[u, 'Durango']:.1f} "
          f"vs país {t.loc[u, 'Nacional']:.1f}; {seguidos} trimestres al alza")


def main() -> None:
    e.aplicar()
    informalidad()


if __name__ == "__main__":
    main()
