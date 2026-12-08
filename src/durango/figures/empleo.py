"""Gráficas de empleo y actividad (Eje 1).

- empleo_itaee: variación anual del ITAEE (INEGI) y de los puestos de trabajo
  afiliados al IMSS en Durango, por trimestre. Mismo eje y misma unidad (%),
  sin doble eje.

Entradas: data/raw/inegi/bie.parquet (make inegi) y
data/processed/imss_durango_mensual.parquet (make imss && make clean).
"""

from __future__ import annotations

import pandas as pd
from matplotlib.ticker import MultipleLocator

from durango.config import PROCESSED, RAW
from durango.figures import estilo as e

DESDE = "2022-01-01"


def _itaee() -> pd.Series:
    b = pd.read_parquet(RAW / "inegi" / "bie.parquet")
    s = b[b["indicador"] == "itaee_var_anual_desest"].copy()
    # periodo "2026/02" = año 2026, trimestre 2
    trimestres = s["periodo"].str[:4] + "Q" + s["periodo"].str[-2:].astype(int).astype(str)
    s["fecha"] = pd.PeriodIndex(trimestres, freq="Q").to_timestamp(how="end").normalize()
    return s.set_index("fecha")["valor"].sort_index()


def _imss() -> pd.Series:
    """Variación anual del promedio trimestral de puestos (ta); solo trimestres completos."""
    d = pd.read_parquet(PROCESSED / "imss_durango_mensual.parquet")
    m = d.groupby("fecha")["ta"].sum()
    q = m.resample("QE").mean()
    completos = m.resample("QE").size() == 3
    q = q.where(completos)
    var = q.pct_change(4, fill_method=None) * 100
    var.index = var.index.normalize()
    return var


def _racha_negativa(s: pd.Series) -> tuple[int, pd.Timestamp | None]:
    """Trimestres seguidos con caída anual, contando hacia atrás desde la última caída."""
    neg = s.dropna() < 0
    if not neg.any():
        return 0, None
    fin = neg[neg].index[-1]
    n = 0
    for v in neg.loc[:fin][::-1]:
        if not v:
            break
        n += 1
    return n, fin


def empleo_itaee() -> None:
    itaee = _itaee().loc[DESDE:]
    imss = _imss().loc[DESDE:]
    n, _ = _racha_negativa(itaee)
    ultimo = itaee.index[-1]

    fig, ax = e.lienzo(
        titulo=f"La actividad económica de Durango cayó {n} trimestres seguidos;\n"
               "el empleo formal casi no se movió",
        unidad="Variación porcentual anual, por trimestre",
        fuente="INEGI, ITAEE base 2018 (serie desestacionalizada); IMSS, datos abiertos de "
               f"asegurados. Corte: {ultimo.year}-T{ultimo.quarter}.",
        nota="Empleo: promedio trimestral de puestos de trabajo afiliados, serie original.",
        der_in=1.25,
    )
    ax.plot(imss.index, imss.values, color=e.COMPARACION, linewidth=2, zorder=3)
    ax.plot(itaee.index, itaee.values, color=e.PRINCIPAL, linewidth=2.6, zorder=4)
    for s in (itaee, imss):
        u = s.dropna()
        ax.scatter([u.index[-1]], [u.iloc[-1]], color=e.PRINCIPAL if s is itaee else e.COMPARACION,
                   s=20, zorder=5)

    e.rejilla_y(ax, cero=0)
    ax.yaxis.set_major_formatter(e.con_signo())
    lim = max(abs(itaee).max(), abs(imss.dropna()).max()) * 1.2
    ax.set_ylim(-lim, lim)
    ax.yaxis.set_major_locator(MultipleLocator(2))
    ax.set_xlim(pd.Timestamp(DESDE), ultimo + pd.Timedelta(days=20))
    anios = range(pd.Timestamp(DESDE).year, ultimo.year + 1)
    ax.set_xticks([pd.Timestamp(f"{a}-06-30") for a in anios])
    ax.set_xticklabels([str(a) for a in anios])

    u_it, u_im = itaee.dropna(), imss.dropna()
    ax.annotate(f"Actividad económica\n(ITAEE) {u_it.iloc[-1]:+.1f}".replace("-", "−"),
                xy=(u_it.index[-1], u_it.iloc[-1]), xytext=(8, 0), textcoords="offset points",
                va="center", fontsize=9, fontweight="semibold", color=e.PRINCIPAL,
                annotation_clip=False)
    ax.annotate(f"Empleo formal\n(IMSS) {u_im.iloc[-1]:+.1f}".replace("-", "−"),
                xy=(u_im.index[-1], u_im.iloc[-1]), xytext=(0, -10), textcoords="offset points",
                ha="center", va="top", fontsize=9, color=e.COMPARACION, annotation_clip=False)
    e.guardar(fig, "empleo_itaee")
    print(f"[fig] empleo_itaee: racha de {n} trimestres; IMSS hasta {u_im.index[-1]:%Y-%m}")


def main() -> None:
    e.aplicar()
    empleo_itaee()


if __name__ == "__main__":
    main()
