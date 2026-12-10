"""Gráficas de empleo y actividad (Eje 1).

- empleo_itaee: variación anual del ITAEE (INEGI) y de los puestos de trabajo
  afiliados al IMSS en Durango, por trimestre. Mismo eje y misma unidad (%),
  sin doble eje.
- empleo_gomez_agro: cambio acumulado de puestos desde el cierre del año anterior,
  total y sin la agricultura de Gómez Palacio, con el año previo como contexto.

Entradas: data/processed/inegi_durango.csv (make inegi && make clean) y
data/processed/imss_durango_mensual.parquet (make imss && make clean).
"""

from __future__ import annotations

import pandas as pd
from matplotlib.ticker import MultipleLocator

from durango.config import PROCESSED
from durango.figures import estilo as e

DESDE = "2022-01-01"


def _itaee() -> pd.Series:
    b = pd.read_csv(PROCESSED / "inegi_durango.csv", parse_dates=["fecha"])
    s = b[b["indicador"] == "itaee_var_anual_desest"]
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


GOMEZ, AGRO = "10007", "0"
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def _acumulado(serie: pd.Series, anio: int) -> pd.Series:
    """Cambio acumulado desde el cierre del año anterior; índice 0 (dic. previo) a 12."""
    base = serie[pd.Timestamp(anio - 1, 12, 31)]
    s = serie[serie.index.year == anio] - base
    s.index = s.index.month
    return pd.concat([pd.Series({0: 0.0}), s])


def empleo_gomez_agro() -> None:
    d = pd.read_parquet(PROCESSED / "imss_durango_mensual.parquet",
                        columns=["fecha", "cvegeo", "sector_economico_1", "ta"])
    agro = (d["cvegeo"] == GOMEZ) & (d["sector_economico_1"] == AGRO)
    total_m = d.groupby("fecha")["ta"].sum()
    resto_m = d[~agro].groupby("fecha")["ta"].sum()
    u = total_m.index[-1]
    total = _acumulado(total_m, u.year)
    resto = _acumulado(resto_m, u.year)
    previo = _acumulado(total_m, u.year - 1)
    m = u.month
    gan_total, gan_resto = int(total[m]), int(resto[m])
    gan_agro = gan_total - gan_resto

    fig, ax = e.lienzo(
        titulo=f"Casi la mitad del empleo formal que ganó Durango en {u.year} es\n"
               "agricultura en Gómez Palacio, y llegó en un solo mes",
        unidad=f"Puestos de trabajo afiliados al IMSS, cambio acumulado desde diciembre del año anterior, miles",
        fuente=f"IMSS, datos abiertos de asegurados. Corte: {u:%Y-%m}.",
        nota=f"Dic. {u.year - 1} a {MESES[m - 1].lower()}. {u.year}: +{gan_total:,} puestos; +{gan_agro:,} en "
             f"agricultura de Gómez Palacio y +{gan_resto:,} en el resto del estado.\n"
             "Serie original (sin desestacionalizar); diciembre suele restar entre 4 y 5 mil puestos.",
        der_in=1.75,
    )
    ax.plot(previo.index, previo.values / 1e3, color=e.CONTEXTO, linewidth=1.8, zorder=2)
    ax.plot(resto.index, resto.values / 1e3, color=e.COMPARACION, linewidth=2, zorder=3)
    ax.plot(total.index, total.values / 1e3, color=e.PRINCIPAL, linewidth=2.4, zorder=4)
    ax.scatter([m, m], [total[m] / 1e3, resto[m] / 1e3], color=[e.PRINCIPAL, e.COMPARACION],
               s=22, zorder=5)

    ax.annotate(f"{u.year}, total\n+{gan_total:,}", xy=(m, total[m] / 1e3), xytext=(8, 0),
                textcoords="offset points", va="center", fontsize=9, fontweight="semibold",
                color=e.PRINCIPAL, annotation_clip=False)
    ax.annotate(f"{u.year}, sin agricultura\nde Gómez Palacio\n+{gan_resto:,}",
                xy=(m, resto[m] / 1e3), xytext=(8, 0), textcoords="offset points", va="center",
                fontsize=9, color=e.COMPARACION, annotation_clip=False)
    ax.annotate(f"{u.year - 1}, total\n{previo[12]:+,.0f}".replace("+", "+").replace("-", "−"),
                xy=(12, previo[12] / 1e3), xytext=(8, 0), textcoords="offset points",
                va="center", fontsize=8.5, color=e.TEXTO_SECUNDARIO, annotation_clip=False)

    ax.annotate("", xy=(m, total[m] / 1e3 - 0.5), xytext=(m, resto[m] / 1e3 + 0.5),
                arrowprops=dict(arrowstyle="<->", color=e.TEXTO_SECUNDARIO, lw=0.9,
                                shrinkA=0, shrinkB=0))
    ax.annotate(f"+{gan_agro / 1e3:.1f} mil en\nagricultura de\nGómez Palacio",
                xy=(m - 1.3, (total[m] + resto[m]) / 2e3 + 1.5), ha="right", va="center",
                fontsize=8.5, color=e.TEXTO_SECUNDARIO)

    e.rejilla_y(ax, cero=0)
    ax.yaxis.set_major_formatter(e.con_signo())
    ax.set_ylim(-3, 32)
    ax.set_xlim(-0.3, 12.3)
    ax.set_xticks(range(0, 13))
    ax.set_xticklabels(["Dic"] + MESES)
    e.guardar(fig, "empleo_gomez_agro")
    print(f"[fig] empleo_gomez_agro: +{gan_total:,} = {gan_agro:,} agro Gómez + {gan_resto:,} resto")


def main() -> None:
    e.aplicar()
    empleo_itaee()
    empleo_gomez_agro()


if __name__ == "__main__":
    main()
