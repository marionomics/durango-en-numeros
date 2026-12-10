"""Gráficas de agua (Eje 4).

- agua_sequia_municipios: mapa de calor de la categoría de sequía de cada municipio, por
  quincena, desde DESDE. Cuatro tonos (sin sequía, anormalmente seco, moderada–severa,
  extrema–excepcional) para que la escala de grises se distinga.

Entrada: data/processed/sequia_municipal.csv (make conagua && make clean).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

from durango.config import PROCESSED
from durango.figures import estilo as e

DESDE = "2015-01-01"
# nivel original (0 sin sequía, 1 D0, 2 D1 … 5 D4) -> grupo de color
GRUPO = {0: 0, 1: 1, 2: 2, 3: 2, 4: 3, 5: 3}
TONOS = ["#F4F4F4", "#CFCFCF", "#7A7A7A", "#1A1A1A"]
ETIQUETAS = ["Sin sequía", "Anormalmente seco (D0)", "Moderada a severa (D1–D2)",
             "Extrema a excepcional (D3–D4)"]


def sequia_municipios() -> None:
    s = pd.read_csv(PROCESSED / "sequia_municipal.csv", dtype={"cvegeo": str}, parse_dates=["fecha"])
    s = s[s["fecha"] >= DESDE]
    m = s.pivot(index="municipio", columns="fecha", values="nivel")
    # Orden: los municipios con más sequía acumulada arriba.
    m = m.loc[m.sum(axis=1).sort_values(ascending=False).index]
    g = m.replace(GRUPO)
    ult = m.columns.max()

    con_sequia = (m >= 2).sum()  # D1 o peor
    por_anio = con_sequia.groupby(con_sequia.index.year).mean()
    peores = por_anio.loc[2019:2025].sort_values(ascending=False).index[:2].sort_values()
    ceros = con_sequia[(con_sequia == 0) & (con_sequia.index >= "2025-01-01")]
    salida = ceros.index.min()
    MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
           "octubre", "noviembre", "diciembre"]
    despues = m.loc[:, m.columns > salida]
    recaidas = list(despues.index[(despues >= 2).any(axis=1)])
    d0_ult = int((m[ult] == 1).sum())
    sequia_ult = int((m[ult] >= 2).sum())

    fig, ax = e.lienzo(
        titulo=f"En {peores[0]} y {peores[1]} casi todo Durango estuvo en sequía; desde {MES[salida.month - 1]}\n"
               f"de {salida.year} casi desapareció, pero {d0_ult} municipios ya están anormalmente secos",
        unidad="Categoría del Monitor de Sequía por municipio, cada quincena",
        fuente=f"Conagua, Servicio Meteorológico Nacional, Monitor de Sequía de México. Corte: {ult:%Y-%m-%d}.",
        nota=f"Municipios ordenados por sequía acumulada desde {DESDE[:4]}, de más a menos. "
             f"Al corte, {sequia_ult} con sequía (D1 o más).\n"
             + (f"Desde {MES[salida.month - 1]} de {salida.year} {'volvió' if len(recaidas) == 1 else 'volvieron'} a tener sequía: {', '.join(recaidas)}. "
                if recaidas else "")
             + 
             "Las etiquetas marcan el inicio de cada año.",
        alto_in=7.2, izq_in=1.75, der_in=0.25,
    )
    cmap = ListedColormap(TONOS)
    norm = BoundaryNorm(np.arange(-0.5, 4.5, 1), cmap.N)
    x0, x1 = m.columns.min(), ult
    ax.imshow(g.to_numpy(dtype=float), aspect="auto", cmap=cmap, norm=norm, interpolation="nearest",
              extent=(0, len(m.columns), len(m), 0))
    anios = sorted(set(m.columns.year))
    pos = [list(m.columns.year).index(a) for a in anios]
    ax.set_xticks(pos)
    ax.set_xticklabels([str(a) if a % 2 == 1 else "" for a in anios], fontsize=8.5, ha="left")
    for p in pos[1:]:
        ax.axvline(p, color=e.FONDO, linewidth=0.6)
    ax.set_yticks(np.arange(len(m)) + 0.5)
    ax.set_yticklabels(m.index, fontsize=7.5)
    ax.tick_params(length=0)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_visible(False)
    ax.legend(handles=[Patch(facecolor=c, edgecolor=e.CERO if i == 0 else c, linewidth=0.5, label=l)
                       for i, (c, l) in enumerate(zip(TONOS, ETIQUETAS))],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, fontsize=7.5, handlelength=1,
              handleheight=1, columnspacing=1, borderaxespad=0.3)
    e.guardar(fig, "agua_sequia_municipios")
    print(f"[fig] agua_sequia_municipios: peores {list(peores)}; al {ult:%Y-%m-%d}: {d0_ult} en D0, "
          f"{sequia_ult} con sequía")


def main() -> None:
    e.aplicar()
    sequia_municipios()


if __name__ == "__main__":
    main()
