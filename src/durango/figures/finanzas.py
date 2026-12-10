"""Gráficas de finanzas públicas (Eje 5).

- finanzas_inversion_intereses: inversión pública e intereses de la deuda del gobierno
  estatal, como porcentaje del gasto total, 2010 al último año.
- finanzas_municipios_propios: ingresos propios de cada municipio como porcentaje de sus
  ingresos sin financiamiento (último año con cifras definitivas).

Entrada: data/processed/finanzas_indicadores.csv (make efipem && make clean).
"""

from __future__ import annotations

import pandas as pd

from durango.config import CVE_ENT_INEGI, PROCESSED
from durango.figures import estilo as e

FUENTE = "INEGI, Estadística de finanzas públicas estatales y municipales (EFIPEM)."
ORDINAL = {1: "primero", 2: "segundo", 3: "tercero", 4: "cuarto", 5: "quinto", 6: "sexto",
           7: "séptimo", 8: "octavo", 9: "noveno", 10: "décimo"}
UMBRAL_PROPIOS = 5  # % de ingresos propios bajo el cual se destaca un municipio


def _ind() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "finanzas_indicadores.csv", dtype={"cvegeo": str})


def inversion_intereses() -> None:
    i = _ind()
    d = i[(i["ambito"] == "estatal") & (i["cvegeo"] == CVE_ENT_INEGI)].set_index("anio").sort_index()
    u = d.index.max()
    cruce = d.index[(d["intereses"] > d["inversion_publica"])].min()
    est = i[(i["ambito"] == "estatal") & (i["anio"] == u)].sort_values("pct_inversion")
    estatus = pd.read_csv(PROCESSED / "finanzas_estatal.csv", usecols=["cvegeo", "anio", "estatus"],
                          dtype={"cvegeo": str})
    prelim = sorted(estatus.loc[(estatus["cvegeo"] == CVE_ENT_INEGI)
                                & (estatus["estatus"] != "Cifras Definitivas"), "anio"].unique())
    cifras = (f"Cifras definitivas hasta {prelim[0] - 1}; {', '.join(map(str, prelim))} preliminar."
              if prelim else f"Cifras definitivas, {d.index.min()}–{u}.")
    lugar = list(est["cvegeo"]).index(CVE_ENT_INEGI) + 1

    fig, ax = e.lienzo(
        titulo=f"Desde {cruce}, el gobierno de Durango paga más en intereses de su deuda\n"
               "que lo que invierte en obra pública",
        unidad="Porcentaje del gasto total del gobierno estatal",
        fuente=f"{FUENTE} {cifras}",
        nota=f"Inversión pública: capítulo 6000 (obra y proyectos productivos). No incluye obra que se paga mediante\n"
             f"transferencias a organismos o municipios. En {u}, Durango fue el {ORDINAL[lugar]} de 31 estados con menor inversión.",
        der_in=1.45,
    )
    ax.plot(d.index, d["pct_intereses"], color=e.COMPARACION, linewidth=2, zorder=3)
    ax.plot(d.index, d["pct_inversion"], color=e.PRINCIPAL, linewidth=2.4, zorder=4)
    ax.scatter([u, u], [d.loc[u, "pct_inversion"], d.loc[u, "pct_intereses"]],
               color=[e.PRINCIPAL, e.COMPARACION], s=22, zorder=5)
    desp = 7 if d.loc[u, "pct_intereses"] > d.loc[u, "pct_inversion"] else -7
    ax.annotate(f"Intereses de la deuda\n{d.loc[u, 'pct_intereses']:.1f}% ({d.loc[u, 'intereses'] / 1e6:,.0f} mdp)",
                xy=(u, d.loc[u, "pct_intereses"]), xytext=(8, desp), textcoords="offset points",
                va="center", fontsize=8.5, color=e.COMPARACION, annotation_clip=False)
    ax.annotate(f"Inversión pública\n{d.loc[u, 'pct_inversion']:.1f}% ({d.loc[u, 'inversion_publica'] / 1e6:,.0f} mdp)",
                xy=(u, d.loc[u, "pct_inversion"]), xytext=(8, -desp), textcoords="offset points",
                va="center", fontsize=8.5, fontweight="semibold", color=e.PRINCIPAL, annotation_clip=False)
    a0 = d.index.min()
    ax.annotate(f"{d.loc[a0, 'pct_inversion']:.1f}%", xy=(a0, d.loc[a0, "pct_inversion"]), xytext=(7, 2),
                textcoords="offset points", ha="left", va="bottom", fontsize=8.5, color=e.TEXTO)
    e.rejilla_y(ax, cero=0)
    ax.set_ylim(0, d["pct_inversion"].max() * 1.15)
    ax.set_xlim(a0 - 0.4, u + 0.4)
    ax.set_xticks([a for a in d.index if a % 3 == a0 % 3] + ([u] if (u - a0) % 3 else []))
    e.guardar(fig, "finanzas_inversion_intereses")
    print(f"[fig] finanzas_inversion_intereses: {u} inversión {d.loc[u, 'pct_inversion']:.1f}%, "
          f"intereses {d.loc[u, 'pct_intereses']:.1f}%; cruce en {cruce}; lugar {lugar}/31")


def municipios_propios() -> None:
    i = _ind()
    fin = pd.read_csv(PROCESSED / "finanzas_municipal_durango.csv", usecols=["anio", "estatus"])
    anio = fin.loc[fin["estatus"] == "Cifras Definitivas", "anio"].max()
    m = i[(i["ambito"] == "municipal") & (i["anio"] == anio)]
    eq = pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype=str)[["cvegeo", "municipio"]]
    m = m.merge(eq, on="cvegeo").sort_values("pct_propios", ascending=False, ignore_index=True)
    bajo = m["pct_propios"].round(1) < UMBRAL_PROPIOS  # como se ve en la etiqueta
    estado = i[(i["ambito"] == "estatal") & (i["cvegeo"] == CVE_ENT_INEGI) & (i["anio"] == anio)].iloc[0]

    fig, ax = e.lienzo(
        titulo=f"En {bajo.sum()} de los 39 municipios de Durango, menos de 5 de cada 100 pesos\n"
               "de ingreso son recaudación propia",
        unidad=f"Ingresos propios como porcentaje de los ingresos sin financiamiento, {anio}",
        fuente=FUENTE + f" Cifras definitivas, {anio}.",
        nota="Ingresos propios: impuestos (como el predial), contribuciones de mejoras, derechos, productos y\n"
             "aprovechamientos. El resto son participaciones y aportaciones federales.",
        alto_in=7.6, izq_in=1.75, der_in=0.45,
    )
    y = range(len(m))
    ax.barh(list(y), m["pct_propios"], height=0.68,
            color=[e.PRINCIPAL if b else e.CONTEXTO for b in bajo], zorder=2)
    for yi, (v, b) in enumerate(zip(m["pct_propios"], bajo)):
        ax.annotate(f"{v:.1f}", xy=(v, yi), xytext=(3, 0), textcoords="offset points", va="center",
                    fontsize=7.5, color=e.TEXTO if b else e.TEXTO_SECUNDARIO,
                    fontweight="semibold" if b else "normal")
    ax.axvline(estado["pct_propios"], color=e.COMPARACION, linewidth=0.9, linestyle=(0, (2, 2)), zorder=3)
    ax.annotate(f"Gobierno estatal: {estado['pct_propios']:.1f}%", xy=(estado["pct_propios"], len(m) - 0.5),
                xytext=(4, 0), textcoords="offset points", va="bottom", fontsize=8, color=e.TEXTO_SECUNDARIO)
    ax.set_yticks(list(y))
    ax.set_yticklabels(m["municipio"], fontsize=8)
    for lab, b in zip(ax.get_yticklabels(), bajo):
        lab.set_color(e.TEXTO if b else e.TEXTO_SECUNDARIO)
        lab.set_fontweight("semibold" if b else "normal")
    ax.invert_yaxis()
    ax.set_ylim(len(m) - 0.4, -0.6)
    e.rejilla_x(ax, cero=0)
    ax.xaxis.tick_top()
    ax.set_xlim(0, m["pct_propios"].max() * 1.12)
    e.guardar(fig, "finanzas_municipios_propios")
    print(f"[fig] finanzas_municipios_propios: {anio}, {bajo.sum()} municipios bajo {UMBRAL_PROPIOS}%")


def main() -> None:
    e.aplicar()
    inversion_intereses()
    municipios_propios()


if __name__ == "__main__":
    main()
