"""Gráfica del crecimiento anual del PIB, Durango contra el país, con la estimación de 2026."""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

DESDE = 2018


def crecimiento() -> None:
    p = pd.read_csv(PROCESSED / "pib_actividad.csv")
    p = p[p["nivel"] == "total"].pivot(index="anio", columns="area", values="mdp_2018")
    h = (p.pct_change() * 100).loc[DESDE:]
    est = pd.read_csv(PROCESSED / "pib_estimacion_2026.csv").set_index(["area", "escenario"])["crec_2026"]
    ult = pd.read_csv(PROCESSED / "pib_estimacion_2026.csv").groupby("area")["ultimo_trimestre"].first()
    anios = list(h.index)
    x = list(range(len(anios)))
    xe = len(anios) + 0.4
    w = 0.38
    d, n = est["Durango"], est["Nacional"]

    fig, ax = e.lienzo(
        titulo=f"Con datos a medio año, Durango crecería alrededor de {d['plano']:.0f}% en 2026 contra "
               f"{n['plano']:.0f}% del país;\nno alcanza a recuperar la caída de 2025",
        unidad="Crecimiento real anual del PIB, por ciento; 2026 es estimación",
        fuente="INEGI: PIB por entidad federativa (2018–2025), ITAEE de Durango y PIB trimestral nacional "
               "(series desestacionalizadas). Estimación propia.",
        nota=f"2026: barra rayada = estimación si los trimestres que faltan se quedan en el último dato; bigote = rango "
             f"entre caer 1% por trimestre o seguir la tendencia de 2026.\nDatos: Durango hasta {ult['Durango']}, país hasta "
             f"{ult['Nacional']}. El ITAEE todavía no incorpora la revisión del PIB estatal del 7 dic. 2026.",
        der_in=0.3,
    )
    ax.bar([i - w / 2 for i in x], h["Durango"], width=w, color=e.PRINCIPAL, label="Durango", zorder=2)
    ax.bar([i + w / 2 for i in x], h["Nacional"], width=w, color=e.CONTEXTO, label="País", zorder=2)
    # 2026e: mismas barras y colores que los años observados; rayado = estimación, bigote = rango.
    for area, dx, color in [("Durango", -w / 2, e.PRINCIPAL), ("Nacional", w / 2, e.CONTEXTO)]:
        g = est[area]
        ax.bar(xe + dx, g["plano"], width=w, facecolor=e.FONDO, edgecolor=color, hatch="////", linewidth=1,
               zorder=2)
        ax.errorbar(xe + dx, g["plano"], yerr=[[g["plano"] - g["baja"]], [g["tendencia"] - g["plano"]]],
                    fmt="none", ecolor=e.TEXTO_SECUNDARIO, elinewidth=1, capsize=3, capthick=1, zorder=3)
    g = est["Durango"]
    ax.annotate(f"{g['plano']:+.1f}".replace("-", "−"), xy=(xe - w / 2, g["tendencia"]), xytext=(0, 6),
                textcoords="offset points", ha="center", va="bottom", fontsize=7.5, color=e.TEXTO)
    for i, an in enumerate(anios):
        v = h.loc[an, "Durango"]
        ax.annotate(f"{v:+.1f}".replace("-", "−"), xy=(i - w / 2, v), xytext=(0, 3 if v >= 0 else -3),
                    textcoords="offset points", ha="center", va="bottom" if v >= 0 else "top", fontsize=7.5,
                    color=e.TEXTO)
    ax.axhline(0, color=e.CERO, linewidth=0.8, zorder=1)
    ax.axvline(len(anios) - 0.2, color=e.REJILLA, linewidth=1, zorder=1)
    e.rejilla_y(ax)
    ax.set_xticks(x + [xe])
    ax.set_xticklabels([str(a) for a in anios] + ["2026e"])
    ax.tick_params(axis="x", length=0)
    ax.legend(loc="upper left", frameon=False, fontsize=9, ncol=2)
    ax.set_ylim(-9, 9)
    ax.set_yticks(range(-8, 9, 2))
    e.guardar(fig, "pib_crecimiento_2026")
    print(f"[fig] pib_crecimiento_2026: Durango {d['baja']:+.1f} a {d['tendencia']:+.1f} (central {d['plano']:+.1f}); "
          f"país {n['baja']:+.1f} a {n['tendencia']:+.1f} (central {n['plano']:+.1f})")


def main() -> None:
    e.aplicar()
    crecimiento()


if __name__ == "__main__":
    main()
