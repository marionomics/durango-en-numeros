"""Fichas municipales: una lámina por municipio (39) en figures/fichas/, SVG y PNG.

Cada ficha trae diez indicadores con su referencia estatal, la serie mensual de puestos de trabajo afiliados al
IMSS desde 2015 y las alertas de `fichas_municipales.csv`. Mismo estilo que el resto de las gráficas.
"""

from __future__ import annotations

import textwrap
import unicodedata

import matplotlib.pyplot as plt
import pandas as pd

from durango.config import FIGURES, PROCESSED
from durango.figures import estilo as e

MIN_SERIE = 50
MESES = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sep.", "oct.", "nov.", "dic."]


def _slug(t: str) -> str:
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return "".join(c if c.isalnum() else "_" for c in t).strip("_")


def _pct(v: float, dec: int = 1, signo: bool = True) -> str:
    if pd.isna(v):
        return "sin dato"
    s = f"{abs(v):,.{dec}f}%"
    return (("−" if v < 0 else "+") if signo else ("−" if v < 0 else "")) + s


def _num(v: float, dec: int = 0) -> str:
    return "sin dato" if pd.isna(v) else f"{v:,.{dec}f}"


def _estatales(f: pd.DataFrame) -> dict:
    return {
        "pob": f["poblacion_2025"].sum(),
        "crec_pob": (f["poblacion_2025"].sum() / (f["poblacion_2025"] / (1 + f["crec_pob_2020_2025_pct"] / 100)).sum()
                     - 1) * 100,
        "pct65": (f["pct_65_mas_2025"] * f["poblacion_2025"]).sum() / f["poblacion_2025"].sum(),
        "imss100": f["puestos_imss"].sum() / f["pob_15_64_2025"].sum() * 100,
        "remesas_hab": f["remesas_mdd_4t"].sum() * 1e6 / f["poblacion_2025"].sum(),
        "va_por_ocupado": None,
    }


def _serie_imss() -> pd.DataFrame:
    d = pd.read_parquet(PROCESSED / "imss_durango_mensual.parquet")
    return d.groupby(["cvegeo", "fecha"])["ta"].sum().unstack(0)


def ficha(r: pd.Series, serie: pd.Series | None, est: dict, cortes: dict) -> None:
    fig = plt.figure(figsize=(e.ANCHO_IN, 4.9))
    fig.text(0, 1, r["municipio"], ha="left", va="top", fontsize=16, fontweight="semibold", color=e.TEXTO)
    fig.text(0, 0.925, f"Ficha municipal · {r['poblacion_2025']:,.0f} habitantes en 2025 (CONAPO) · clave {r['cvegeo']}",
             ha="left", va="top", fontsize=9, color=e.TEXTO_SECUNDARIO)
    sin_agro = (f"; sin agricultura {_pct(r['crec_imss_anual_sin_agro_pct'])}"
                if pd.notna(r.get("crec_imss_anual_sin_agro_pct")) else "")
    sector = r["censo_sector_principal"] if isinstance(r["censo_sector_principal"], str) else "sin dato"
    if pd.notna(r["censo_peso_sector_pct"]):
        sector += f" ({r['censo_peso_sector_pct']:.0f}% del valor)"
    filas = [
        ("Población, cambio 2020–2025", _pct(r["crec_pob_2020_2025_pct"]), f"estado {_pct(est['crec_pob'])}"),
        ("Población de 65 años y más", _pct(r["pct_65_mas_2025"], signo=False), f"estado {est['pct65']:.1f}%"),
        (f"Puestos formales IMSS, {cortes['imss']}", _num(r["puestos_imss"]),
         (f"cambio anual {_pct(r['crec_imss_anual_pct'])}{sin_agro}" if r["puestos_imss"] >= MIN_SERIE
          else "base muy pequeña para un cambio anual")),
        ("Puestos IMSS por cada 100 de 15 a 64 años", _num(r["puestos_imss_por_100_15a64"], 1),
         f"estado {est['imss100']:.1f}"),
        ("Salario diario IMSS", "sin dato" if pd.isna(r["salario_diario_imss"]) else f"${r['salario_diario_imss']:,.0f}",
         "" if pd.isna(r["salario_pct_estatal"]) else f"{r['salario_pct_estatal']:.0f}% del promedio estatal"),
        ("Ocupados en el Censo Económico 2024", _num(r["censo_ocupados_2023"]),
         f"cambio 2018–2023 {_pct(r['censo_cambio_ocupados_pct'])}"),
        ("Valor agregado real, 2018–2023", _pct(r["censo_cambio_va_real_pct"], 0), "estado +13%"),
        ("Sector con más valor agregado", "", sector),
        (f"Remesas, 4 trimestres a {cortes['remesas']}", "sin dato" if pd.isna(r["remesas_mdd_4t"])
         else (f"{r['remesas_mdd_4t']:,.1f} mdd" if r["remesas_mdd_4t"] >= 1
               else f"{r['remesas_mdd_4t'] * 1000:,.0f} mil dólares"), "" if pd.isna(r["remesas_usd_por_habitante"])
         else f"{r['remesas_usd_por_habitante']:,.0f} dólares por habitante (estado {est['remesas_hab']:,.0f})"),
        (f"Ingresos propios del municipio, {int(r['finanzas_anio']) if pd.notna(r['finanzas_anio']) else ''}",
         _pct(r["ingresos_propios_pct"], signo=False), "del ingreso total"),
    ]
    y0, paso = 0.84, 0.062
    for i, (et, val, ref) in enumerate(filas):
        y = y0 - i * paso
        fig.text(0, y, et, ha="left", va="top", fontsize=8, color=e.TEXTO_SECUNDARIO)
        fig.text(0.40, y, val, ha="right", va="top", fontsize=9.5, fontweight="semibold", color=e.TEXTO)
        fig.text(0, y - 0.026, ref, ha="left", va="top", fontsize=7.2, color=e.TEXTO_SECUNDARIO)
        fig.add_artist(plt.Line2D([0, 0.40], [y - 0.052, y - 0.052], color=e.REJILLA, linewidth=0.5,
                                  transform=fig.transFigure))
    ax = fig.add_axes([0.50, 0.50, 0.48, 0.33])
    fig.text(0.50, 0.875, "Puestos de trabajo afiliados al IMSS, mensual", ha="left", va="top", fontsize=8.5,
             fontweight="semibold", color=e.TEXTO)
    if serie is not None and serie.max() >= MIN_SERIE:
        ax.plot(serie.index, serie.values, color=e.PRINCIPAL, linewidth=1.4)
        ax.yaxis.set_major_formatter(e.miles())
        e.rejilla_y(ax)
        ax.tick_params(labelsize=7.5)
        ax.set_ylim(0, serie.max() * 1.12)
        u = serie.dropna().index.max()
        ax.annotate(f"{serie[u]:,.0f}", xy=(u, serie[u]), xytext=(4, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=7.5, color=e.TEXTO)
        ax.set_xlim(serie.index.min(), u + pd.DateOffset(months=20))
        ax.set_xticks([pd.Timestamp(f"{a}-01-01") for a in range(2016, u.year + 1, 2)])
        ax.set_xticklabels([str(a) for a in range(2016, u.year + 1, 2)])
    else:
        ax.axis("off")
        ax.text(0.5, 0.5, f"Menos de {MIN_SERIE} puestos afiliados al IMSS:\nla serie mensual no es informativa", ha="center", va="center",
                fontsize=8, color=e.TEXTO_SECUNDARIO, transform=ax.transAxes)
    fig.text(0.50, 0.40, "Para vigilar", ha="left", va="top", fontsize=8.5, fontweight="semibold", color=e.TEXTO)
    alertas = r["alertas"].split("; ") if isinstance(r["alertas"], str) and r["alertas"] else []
    texto = "\n".join("• " + textwrap.fill(a[0].upper() + a[1:], 52, subsequent_indent="   ") for a in alertas) \
        or "Ninguna de las alertas del reporte."
    fig.text(0.50, 0.355, texto, ha="left", va="top", fontsize=7.6, color=e.TEXTO, linespacing=1.4)
    nota = ("Fuentes: CONAPO; IMSS; INEGI, Censos Económicos 2019 y 2024; Banxico; INEGI, Finanzas Públicas "
            "Estatales y Municipales. Cálculo propio.\nValores monetarios del censo en pesos de 2023. Las alertas "
            "siguen las reglas del reporte (ver data/README.md).")
    if r["cvegeo"] == "10007":
        nota += "\nIMSS: en nov. 2026 se afiliaron 13.8 mil puestos agrícolas en un mes; el cambio sin agricultura va aparte."
    fig.text(0, 0.0, nota, ha="left", va="bottom", fontsize=6.6, color=e.TEXTO_SECUNDARIO, linespacing=1.4)
    (FIGURES / "fichas").mkdir(parents=True, exist_ok=True)
    e.guardar(fig, f"fichas/ficha_{r['cvegeo']}_{_slug(r['municipio'])}")


def main() -> None:
    e.aplicar()
    f = pd.read_csv(PROCESSED / "fichas_municipales.csv", dtype={"cvegeo": str})
    s = _serie_imss()
    est = _estatales(f)
    c = f["corte_imss"].iloc[0]
    cortes = {"imss": f"{MESES[int(c[5:7]) - 1]} {c[:4]}", "remesas": f["corte_remesas"].iloc[0].replace("Q", "T")}
    for _, r in f.iterrows():
        ficha(r, s[r["cvegeo"]] if r["cvegeo"] in s.columns else None, est, cortes)
    print(f"[fig] fichas: {len(f)} municipios en figures/fichas/")


if __name__ == "__main__":
    main()
