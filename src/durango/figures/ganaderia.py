"""Ganadería: cruces mensuales de becerro mexicano a EE. UU. y el cierre por gusano barrenador."""

from __future__ import annotations

import matplotlib.dates as mdates
import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

# SENASICA, citado por el gobierno de Nuevo León (ExportacionBovinos.pdf, 2026): becerros y
# vaquillas exportados desde Durango en 2023. Referencia, no se recalcula.
DURANGO_2023 = 161_363
MES = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sep.", "oct.", "nov.", "dic."]


def cruces() -> None:
    d = pd.read_csv(PROCESSED / "becerros_cruces_mensual.csv", parse_dates=["mes"])
    corte = pd.Timestamp(d["ultimo_dia"].iloc[0])
    t = d[d["puerto"] == "Total"].set_index("mes")["cabezas"]
    anual = t.groupby(t.index.year).sum()
    a = corte.year
    cerrados = t[t == 0].index
    ini_largo = cerrados[cerrados >= "2025-06-01"].min()
    fin_largo = cerrados[cerrados >= "2025-06-01"].max()

    fig, ax = e.lienzo(
        titulo=f"Desde que llegó el gusano barrenador casi no cruza becerro mexicano a EE. UU.:\n"
               f"en {a} van {anual[a] / 1e3:,.0f} mil cabezas, contra {anual[a - 2] / 1e6:,.2f} millones en {a - 2}",
        unidad="Cabezas de ganado de engorda que cruzan de México a EE. UU. cada mes, todos los puertos",
        fuente=f"USDA AMS, Mexico to United States Feeder Cattle Import Summary (reporte 3486). "
               f"Corte: {corte:%Y-%m-%d}.",
        nota=f"El reporte no distingue el estado de origen. Durango exportó {DURANGO_2023:,} becerros y vaquillas "
             f"en 2023 (SENASICA).\nLa reapertura de {a} es para Sonora y Chihuahua; hasta octubre la prensa local "
             f"reportaba que Durango seguía sin poder exportar.\n{MES[corte.month - 1].capitalize()} de {a} va al "
             f"{corte.day} del mes. Las franjas marcan los meses completos sin cruces.",
        alto_in=4.4,
    )
    ax.bar(t.index, t.values / 1e3, width=24, color=e.PRINCIPAL, align="edge", zorder=3)
    e.rejilla_y(ax, cero=0)
    ax.set_ylim(0, 170)
    ax.yaxis.set_major_formatter(e.miles())
    ax.text(0, 1.0, "miles", transform=ax.transAxes, fontsize=8, color=e.TEXTO_SECUNDARIO, va="bottom")
    ax.set_xlim(t.index.min() - pd.Timedelta(days=10), pd.Timestamp(f"{a}-12-31"))
    # Marcas en el cambio de año; la etiqueta del año va a mitad de cada año.
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter(""))
    ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=7, bymonthday=1))
    ax.xaxis.set_minor_formatter(mdates.DateFormatter("%Y"))
    ax.tick_params(axis="x", which="minor", length=0)
    # Franjas: rachas de meses completos sin cruces; se rotula la más larga.
    rachas, ini = [], None
    for mes, v in t.items():
        if v == 0 and ini is None:
            ini = mes
        if v != 0 and ini is not None:
            rachas.append((ini, mes))
            ini = None
    larga = max(rachas, key=lambda r: r[1] - r[0])
    for xa, xb in rachas:
        ax.axvspan(xa, xb, color=e.CONTEXTO, alpha=0.35, linewidth=0)
        if (xa, xb) == larga or xa.year == 2024:
            ax.text(xa + (xb - xa) / 2, 150, "Frontera\ncerrada", ha="center", va="top", fontsize=8,
                    color=e.TEXTO_SECUNDARIO)
    e.guardar(fig, "ganaderia_cruces_becerros")
    print(f"[fig] ganaderia_cruces_becerros: {dict(anual)}; cierre largo {ini_largo:%Y-%m} a {fin_largo:%Y-%m}")


def main() -> None:
    e.aplicar()
    cruces()


if __name__ == "__main__":
    main()
