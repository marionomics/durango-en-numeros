"""Gráficas de actividad económica por sector, Durango contra el país (PIB por entidad, INEGI).

- actividad_pib_indice: PIB a precios constantes, índice 2019 = 100, Durango y nacional.
- actividad_sectores: crecimiento del último año por actividad, Durango contra nacional.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

FUENTE = "INEGI, PIB por entidad federativa, base 2018, precios constantes (2025 preliminar)."
BASE = 2019
DESDE = 2024

# id -> nombre corto, en el orden de la gráfica
ACTIVIDADES = {
    "756262": "Agropecuario y forestal",
    "756269": "Minería",
    "756273": "Construcción",
    "756275": "Industria alimentaria",
    "756284": "Maquinaria y equipo de transporte",
    "756279": "Industria de la madera",
    "756278": "Ropa, cuero y calzado",
    "756285": "Muebles",
    "756289": "Comercio al por menor",
    "756288": "Comercio al por mayor",
    "756290": "Transportes",
    "756298": "Salud",
    "756302": "Gobierno",
    "756287": "Servicios (total)",
}


def _pib() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "pib_actividad.csv", dtype={"id": str})


def pib_indice() -> None:
    p = _pib()
    t = p[p["id"] == "756261"].pivot(index="anio", columns="area", values="mdp_2018")
    idx = (t / t.loc[BASE] * 100).loc[2015:]
    u = idx.index[-1]
    d24 = (t.loc[2024, "Durango"] / t.loc[2023, "Durango"] - 1) * 100
    d25 = (t.loc[u, "Durango"] / t.loc[u - 1, "Durango"] - 1) * 100
    n25 = (t.loc[u, "Nacional"] / t.loc[u - 1, "Nacional"] - 1) * 100
    cons = p[(p["id"] == "756273") & (p["area"] == "Durango")].set_index("anio")["mdp_2018"]
    aporte24 = (cons[2024] - cons[2023]) / t.loc[2023, "Durango"] * 100
    est = pd.read_csv(PROCESSED / "pib_estimacion_2026.csv").set_index(["area", "escenario"])["crec_2026"]
    ue = u + 1
    rango = {a: {k: idx.loc[u, a] * (1 + est[(a, k)] / 100) for k in ("baja", "plano", "tendencia")}
             for a in ("Durango", "Nacional")}

    fig, ax = e.lienzo(
        titulo=f"Desde {BASE}, la economía de Durango creció la mitad que la del país;\n"
               f"el salto de 2024 fue obra pública de agua y se revirtió en {u}",
        unidad=f"PIB a precios constantes, índice {BASE} = 100",
        fuente=FUENTE,
        nota=(f"Durango: {d24:+.1f}% en 2024 ({aporte24:+.1f} puntos por construcción) y {d25:+.1f}% en {u}; "
              f"país: {n25:+.1f}% en {u}.\n{ue} es estimación propia con el ITAEE y el PIB trimestral (línea punteada: "
              f"escenario central; barra: rango de escenarios).").replace("-", "−"),
        der_in=1.0,
    )
    ax.plot(idx.index, idx["Nacional"], color=e.COMPARACION, linewidth=2, zorder=2)
    ax.plot(idx.index, idx["Durango"], color=e.PRINCIPAL, linewidth=2.6, zorder=3)
    for col, color, lw in [("Nacional", e.COMPARACION, 2), ("Durango", e.PRINCIPAL, 2.6)]:
        r = rango[col]
        ax.plot([u, ue], [idx.loc[u, col], r["plano"]], color=color, linewidth=lw, linestyle=(0, (2, 1.5)), zorder=3)
        ax.plot([ue, ue], [r["baja"], r["tendencia"]], color=color, linewidth=9, alpha=0.35,
                solid_capstyle="butt", zorder=2)
    for col, kw in [("Durango", dict(color=e.PRINCIPAL, fontweight="semibold")),
                    ("Nacional", dict(color=e.COMPARACION))]:
        ax.annotate(f"{'País' if col == 'Nacional' else col} {rango[col]['plano']:.1f}",
                    xy=(ue, rango[col]["plano"]),
                    xytext=(12, 0), textcoords="offset points", va="center", fontsize=9,
                    annotation_clip=False, **kw)
    e.rejilla_y(ax, cero=100)
    ax.set_xlim(2015, ue + 0.3)
    ax.set_xticks(list(range(2015, u + 1, 2)) + [ue])
    ax.set_xticklabels([str(a) for a in range(2015, u + 1, 2)] + [f"{ue}e"])
    ax.set_ylim(90, 110)
    e.guardar(fig, "actividad_pib_indice")
    print(f"[fig] actividad_pib_indice: Durango {idx.loc[u, 'Durango']:.1f}, país {idx.loc[u, 'Nacional']:.1f}; "
          f"{ue}e Durango {rango['Durango']['plano']:.1f}, país {rango['Nacional']['plano']:.1f}")


def sectores() -> None:
    p = _pib()
    p = p[p["id"].isin(ACTIVIDADES)]
    t = p.pivot_table(index="id", columns=["area", "anio"], values="mdp_2018")
    u = int(p["anio"].max())
    var = pd.DataFrame({a: (t[(a, u)] / t[(a, DESDE)] - 1) * 100 for a in ["Durango", "Nacional"]})
    peso = t[("Durango", u)] / _pib().query("id == '756261' and area == 'Durango'").set_index("anio")["mdp_2018"][u] * 100
    var["nombre"] = [f"{ACTIVIDADES[i]} ({peso[i]:.0f}%)" if peso[i] >= 1 else f"{ACTIVIDADES[i]} (<1%)"
                     for i in var.index]
    var = var.loc[list(ACTIVIDADES)[::-1]]

    fig, ax = e.lienzo(
        titulo=f"En {u}, Durango cayó por la construcción y la minería, que se\n"
               "desplomaron mucho más que en el país; la madera cae en todo México",
        unidad=f"Crecimiento real del PIB por actividad, {u} contra {DESDE}, por ciento",
        fuente=FUENTE,
        nota=f"Entre paréntesis, el peso de cada actividad en el PIB de Durango en {u}. Maquinaria y equipo de "
             "transporte incluye autopartes (SCIAN 333–336).",
        alto_in=5.4, izq_in=2.45, der_in=0.3,
    )
    y = range(len(var))
    for i, (_, r) in enumerate(var.iterrows()):
        ax.plot([r["Nacional"], r["Durango"]], [i, i], color=e.REJILLA, linewidth=2.2, zorder=1)
    ax.scatter(var["Nacional"], y, color="white", edgecolor=e.COMPARACION, linewidth=1.4, s=42, zorder=2,
               label="País")
    ax.scatter(var["Durango"], y, color=e.PRINCIPAL, s=46, zorder=3, label="Durango")
    for i, (_, r) in enumerate(var.iterrows()):
        lado = 1 if r["Durango"] >= r["Nacional"] else -1
        ax.text(r["Durango"] + lado * 1.6, i, f"{r['Durango']:+.0f}".replace("-", "−"), va="center",
                ha="left" if lado > 0 else "right", fontsize=8, color=e.TEXTO)
    ax.set_yticks(list(y))
    ax.set_yticklabels(var["nombre"])
    ax.tick_params(axis="y", labelsize=8.5, labelcolor=e.TEXTO)
    e.rejilla_x(ax, cero=0)
    ax.xaxis.set_major_formatter(e.con_signo())
    lim_izq = min(var[["Durango", "Nacional"]].min().min() - 6, -30)
    ax.set_xlim(lim_izq, var[["Durango", "Nacional"]].max().max() + 6)
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    e.guardar(fig, "actividad_sectores")
    print(f"[fig] actividad_sectores: {DESDE}–{u}")


def main() -> None:
    e.aplicar()
    pib_indice()
    sectores()


if __name__ == "__main__":
    main()
