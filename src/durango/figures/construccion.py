"""Gráficas de construcción (ENEC, INEGI): quién contrató la obra en Durango.

- construccion_contratante: valor real de la producción de ene–sep de cada año, obra pública contra privada,
  con la parte de obras de agua, riego y saneamiento.
- construccion_privada: obra privada, índice 2018 = 100, Durango contra el país.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _anual() -> tuple[pd.DataFrame, int]:
    t = pd.read_csv(PROCESSED / "construccion_enec_mensual.csv")
    t["anio"] = t["mes"].str[:4].astype(int)
    t["m"] = t["mes"].str[5:7].astype(int)
    ultimo = t.loc[t["anio"] == t["anio"].max(), "m"].max()
    t = t[t["m"] <= ultimo]
    a = t.pivot_table(index=["area", "anio"], columns="variable", values="valor_mdp_real", aggfunc="sum")
    return a, ultimo


def contratante() -> None:
    a, ultimo = _anual()
    d = a.loc["Durango"] / 1000  # miles de millones de pesos de 2018
    anios = list(d.index)
    u = anios[-1]
    per = f"ene–{MESES[ultimo - 1]}"
    sube_24 = d.loc[2024, "total"] - d.loc[2023, "total"]
    agua_24 = d.loc[2024, "agua_riego_saneamiento"] - d.loc[2023, "agua_riego_saneamiento"]
    pub_cae = (d.loc[u, "publico"] / d.loc[2024, "publico"] - 1) * 100
    priv_cae = (d.loc[u, "privado"] / d.loc[2018, "privado"] - 1) * 100

    fig, ax = e.lienzo(
        titulo="El auge de 2024 fue obra pública de agua; en 2026 la construcción\n"
               "de Durango está en su nivel más bajo desde 2018",
        unidad=f"Valor de la producción de las empresas constructoras en Durango, {per} de cada año, "
               "miles de millones de pesos de 2018",
        fuente="INEGI, Encuesta Nacional de Empresas Constructoras (serie 2018), datos abiertos; INPC de Banxico. "
               f"Cálculo propio. {u}: cifras revisadas y preliminares.",
        nota=f"De {2023} a {2024} el valor subió {sube_24:.1f} mil millones; {agua_24:.1f} fueron obras de agua, riego y "
             f"saneamiento. De {2024} a {u}, la obra pública cayó {abs(pub_cae):.0f}%.\nLa obra privada de {u} está "
             f"{abs(priv_cae):.0f}% debajo de {2018}. La ENEC mide a las empresas constructoras formales y asigna la obra "
             "a la entidad donde se ejecuta.",
    )
    x = range(len(anios))
    ax.bar(x, d["privado"], color=e.CONTEXTO, width=0.7, label="Privada", zorder=2)
    ax.bar(x, d["publico"], bottom=d["privado"], color=e.PRINCIPAL, width=0.7, label="Pública", zorder=2)
    for i, an in enumerate(anios):
        ax.annotate(f"{d.loc[an, 'total']:.1f}", xy=(i, d.loc[an, "total"]), xytext=(0, 3),
                    textcoords="offset points", ha="center", va="bottom", fontsize=8.5, color=e.TEXTO)
    i24 = anios.index(2024)
    ax.annotate(f"Obra pública: {d.loc[2024, 'publico']:.1f}\n(agua, riego y\nsaneamiento: "
                f"{d.loc[2024, 'agua_riego_saneamiento']:.1f})",
                xy=(i24 + 0.36, d.loc[2024, "privado"] + d.loc[2024, "publico"] / 2), xytext=(18, 0),
                textcoords="offset points", va="center", fontsize=8, color=e.TEXTO,
                arrowprops=dict(arrowstyle="-", color=e.CERO, linewidth=0.8))
    e.rejilla_y(ax)
    ax.set_xticks(list(x))
    ax.set_xticklabels([str(an) for an in anios])
    ax.set_ylim(0, d["total"].max() * 1.15)
    ax.legend(loc="upper left", frameon=False, ncol=2, fontsize=9)
    e.guardar(fig, "construccion_contratante")
    print(f"[fig] construccion_contratante: 2024 +{sube_24:.2f} (agua +{agua_24:.2f}); pública {u} {pub_cae:+.0f}% "
          f"vs 2024; privada {u} {priv_cae:+.0f}% vs 2018")


def privada() -> None:
    a, ultimo = _anual()
    idx = {ar: a.loc[ar, "privado"] / a.loc[ar, "privado"].iloc[0] * 100 for ar in ["Durango", "Nacional"]}
    anios = list(idx["Durango"].index)
    u = anios[-1]
    per = f"ene–{MESES[ultimo - 1]}"
    fig, ax = e.lienzo(
        titulo=f"La obra privada en Durango vale {100 - idx['Durango'][u]:.0f}% menos que en 2018;\n"
               f"en el país, {100 - idx['Nacional'][u]:.0f}% menos",
        unidad=f"Valor real de la obra contratada por el sector privado, {per} de cada año, índice 2018 = 100",
        fuente="INEGI, Encuesta Nacional de Empresas Constructoras (serie 2018), datos abiertos; INPC de Banxico. "
               "Cálculo propio.",
        nota="Obra privada: la que encargan particulares y empresas privadas a una empresa constructora. No incluye "
             "la autoconstrucción de vivienda.",
        der_in=0.9,
    )
    for ar, color, lw in [("Nacional", e.COMPARACION, 2), ("Durango", e.PRINCIPAL, 2.6)]:
        s = idx[ar]
        ax.plot(anios, s.values, color=color, linewidth=lw, marker="o", markersize=4)
        ax.annotate(f"{'País' if ar == 'Nacional' else ar} {s[u]:.0f}", xy=(u, s[u]), xytext=(8, 0),
                    textcoords="offset points", va="center", fontsize=9, color=color,
                    fontweight="semibold" if ar == "Durango" else "normal", annotation_clip=False)
    ax.axhline(100, color=e.CERO, linewidth=0.8, zorder=1)
    e.rejilla_y(ax)
    ax.set_xticks(anios)
    ax.set_ylim(40, 110)
    e.guardar(fig, "construccion_privada")
    print(f"[fig] construccion_privada: Durango {idx['Durango'][u]:.0f}, país {idx['Nacional'][u]:.0f}")


def main() -> None:
    e.aplicar()
    contratante()
    privada()


if __name__ == "__main__":
    main()
