"""Gráfica de energía (Eje Agua y energía): proyectos eléctricos de Durango en la Gaceta de SEMARNAT.

- energia_mia_proyectos: una fila por trámite (clave) del sector E. La línea va del
  ingreso a la resolución, o al corte si sigue en evaluación. El remate dice el
  estatus: punto lleno = resolución con plazos (indicio de autorización), punto hueco =
  resolución sin plazos, sin punto y en gris = en evaluación.

Entrada: data/processed/semarnat_mia_durango.csv (make semarnat && make clean).
"""

from __future__ import annotations

import matplotlib.dates as mdates
import pandas as pd
from matplotlib.lines import Line2D

from durango.config import PROCESSED
from durango.figures import estilo as e

FUENTE = ("SEMARNAT, Gaceta Ecológica de la DGIRA, proyectos con clave de Durango "
          "del sector energía eléctrica.")
INICIO = pd.Timestamp("2024-01-01")
PALABRAS = {2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve"}

# El texto de la Gaceta pierde espacios; los nombres cortos se fijan a mano por clave.
NOMBRES = {
    "10DU2020E0048": "Renerjal (P. S. F. Durango)",
    "10DU2024E0006": "Garzas I",
    "10DU2026E0018": "Garzas I (Freeman Energy)",
    "10DU2024E0017": "Pedriceña (DRG Solar I)",
    "10DU2024E0018": "San José de Arriba (DRG III)",
    "10DU2026E0013": "San José de Arriba, reingreso",
    "10DU2024E0024": "El Pilar",
    "10DU2025E0025": "Parque Solar Durango",
    "10DU2026E0005": "PV Ceballos (Atlantica)",
    "10DU2025E0017": "CFE, 3 líneas (Plan de Justicia)",
    "10DU2025E0023": "CFE, 4 líneas (Plan de Justicia)",
    "10DU2024ED033": "Línea de mina La Ciénega",
    "10DU2024ED020": "Línea San José de la Laguna–Banome",
}


def _proyectos() -> tuple[pd.DataFrame, pd.Timestamp]:
    d = pd.read_csv(PROCESSED / "semarnat_mia_durango.csv",
                    parse_dates=["fecha_ingreso", "fecha_resolucion"])
    corte = max(d["fecha_ingreso"].max(), d["fecha_resolucion"].max())
    p = d[d["sector"] == "energía eléctrica"].copy()
    faltan = set(p["clave"]) - set(NOMBRES)
    if faltan:
        raise ValueError(f"Claves de energía sin nombre corto: {sorted(faltan)}")
    texto = p["promovente_proyecto"].fillna("") + " " + p["descripcion"].fillna("")
    p["tipo"] = texto.str.contains("FOTOVOLT|SOLAR", case=False).map(
        {True: "solar", False: "linea"})
    p["estatus"] = "evaluacion"
    p.loc[p["fecha_resolucion"].notna(), "estatus"] = "sin_plazos"
    p.loc[p["plazos"].notna(), "estatus"] = "con_plazos"
    p["nombre"] = p["clave"].map(NOMBRES)
    return p, corte


def proyectos() -> None:
    p, corte = _proyectos()
    sol = p[p["tipo"] == "solar"].sort_values("fecha_ingreso")
    lin = p[p["tipo"] == "linea"].sort_values("fecha_ingreso")
    n_sol = sol["nombre"].str.replace(r"\s*\(.*\)|, reingreso", "", regex=True).nunique()
    n_sol_aut = sol.loc[sol["estatus"] == "con_plazos", "nombre"].nunique()

    # Filas de arriba hacia abajo, con un renglón de encabezado por grupo.
    filas: list[tuple[str, pd.Series | None]] = [("Parques solares", None)]
    filas += [("", r) for _, r in sol.iterrows()]
    filas += [("Líneas eléctricas", None)]
    filas += [("", r) for _, r in lin.iterrows()]
    n = len(filas)

    fig, ax = e.lienzo(
        titulo=f"{PALABRAS.get(n_sol, n_sol).capitalize()} parques solares de Durango pasaron por SEMARNAT desde 2024;\n"
               f"{PALABRAS.get(n_sol_aut, n_sol_aut)} ya tienen resolución con plazos, todos en la Laguna y Cuencamé",
        unidad="Trámites de impacto ambiental del sector eléctrico, del ingreso a la resolución",
        fuente=FUENTE + f" Corte: {corte:%d-%m-%Y}.",
        nota="La Gaceta no dice si la resolución autoriza o niega; los plazos de construcción y "
             "operación\nsolo aparecen cuando autoriza. Solo incluye obras de jurisdicción federal.",
        alto_in=5.8, izq_in=2.75, der_in=0.3,
    )
    for i, (encabezado, r) in enumerate(filas):
        y = n - 1 - i
        if r is None:
            ax.text(-0.02, y, encabezado, transform=ax.get_yaxis_transform(), ha="right",
                    va="center", fontsize=9.5, fontweight="semibold", color=e.TEXTO)
            continue
        ax.text(-0.02, y, f"{r['nombre']} · {r['municipio']}", transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontsize=8.5, color=e.TEXTO)
        inicio = max(r["fecha_ingreso"], INICIO)
        evaluacion = r["estatus"] == "evaluacion"
        fin = corte if evaluacion else r["fecha_resolucion"]
        color = e.CONTEXTO if evaluacion else e.PRINCIPAL
        ax.plot([inicio, fin], [y, y], color=color, linewidth=2.2, zorder=2,
                solid_capstyle="butt")
        if r["fecha_ingreso"] < INICIO:
            ax.annotate(f"desde {r['fecha_ingreso']:%m-%Y}", xy=(inicio, y), xytext=(3, 5),
                        textcoords="offset points", fontsize=7.5, color=e.TEXTO_SECUNDARIO)
        else:
            ax.plot([inicio], [y], marker="|", markersize=7, color=color, zorder=3)
        if r["estatus"] == "con_plazos":
            ax.plot([fin], [y], marker="o", markersize=7, color=e.PRINCIPAL, zorder=4)
        elif r["estatus"] == "sin_plazos":
            ax.plot([fin], [y], marker="o", markersize=7, markerfacecolor=e.FONDO,
                    markeredgecolor=e.PRINCIPAL, markeredgewidth=1.6, zorder=4)

    # Leyenda en una fila, entre la unidad y la gráfica.
    llaves = [
        Line2D([], [], marker="o", markersize=6.5, color=e.PRINCIPAL, linestyle="none",
               label="Resolución con plazos"),
        Line2D([], [], marker="o", markersize=6.5, markerfacecolor=e.FONDO, linestyle="none",
               markeredgecolor=e.PRINCIPAL, markeredgewidth=1.5, label="Resolución sin plazos"),
        Line2D([], [], color=e.CONTEXTO, linewidth=2.2, label="En evaluación al corte"),
    ]
    fig.legend(handles=llaves, loc="upper left", bbox_to_anchor=(0, 1 - 0.82 / 5.8), ncol=3,
               fontsize=8.5, handlelength=1.4, handletextpad=0.5, columnspacing=1.6,
               borderaxespad=0, borderpad=0, labelcolor=e.TEXTO_SECUNDARIO)

    ax.axvline(corte, color=e.CERO, linewidth=0.9, linestyle=(0, (3, 2)), zorder=1)
    ax.xaxis.grid(True, color=e.REJILLA, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["bottom"].set_visible(False)
    ax.set_yticks([])
    ax.set_ylim(-0.7, n - 0.4)
    ax.set_xlim(INICIO - pd.DateOffset(days=20), corte + pd.DateOffset(days=25))
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(
        mdates.DateFormatter("%m-%Y"))
    ax.set_xticks(list(ax.get_xticks()))
    etiquetas = {1: "ene", 7: "jul"}
    ax.set_xticklabels([f"{etiquetas[mdates.num2date(t).month]}-{mdates.num2date(t):%y}"
                        for t in ax.get_xticks()])
    e.guardar(fig, "energia_mia_proyectos")
    print(f"[fig] energia_mia_proyectos: {len(sol)} trámites solares ({n_sol} parques, "
          f"{n_sol_aut} con plazos), {len(lin)} de líneas; corte {corte:%Y-%m-%d}")


def main() -> None:
    e.aplicar()
    proyectos()


if __name__ == "__main__":
    main()
