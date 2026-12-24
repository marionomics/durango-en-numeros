"""Gráficas de los Censos Económicos 2019 y 2024 (años de referencia 2018 y 2023).

- censos_sectores: cambio real del valor agregado por sector, Durango contra el país.
- censos_municipios: cambio real del valor agregado en los municipios con 1,000 ocupados o más.
"""

from __future__ import annotations

import textwrap

import numpy as np
import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

FUENTE = ("INEGI, Censos Económicos 2019 y 2024, datos abiertos homologados a SCIAN 2023; INPC de Banxico. "
          "Cálculo propio.")
CORTOS = {"31-33": "Manufactura", "46": "Comercio al por menor", "43": "Comercio al por mayor", "21": "Minería",
          "72": "Hoteles y restaurantes", "48-49": "Transporte y almacenamiento", "23": "Construcción",
          "81": "Otros servicios", "52": "Servicios financieros", "61": "Servicios educativos",
          "22": "Electricidad y agua", "56": "Apoyo a negocios*", "62": "Salud"}
TOPE = 160
SIERRA = {"Otáez", "San Dimas", "Santiago Papasquiaro", "Tepehuanes", "Guanaceví", "Topia", "Tamazula",
          "Canelas", "Pueblo Nuevo", "Mezquital"}


def sectores() -> None:
    s = pd.read_csv(PROCESSED / "censos_sectores.csv", dtype={"codigo": str})
    r = pd.read_csv(PROCESSED / "censos_resumen.csv").set_index(["area", "indicador"])["cambio_pct"]
    s = s[s["codigo"].isin(CORTOS)].sort_values("peso_va_dgo").tail(12)
    vd, vn = r[("Durango", "valor_agregado_mdp")], r[("Nacional sin petróleo", "valor_agregado_mdp")]
    m = s.set_index("codigo")
    fig, ax = e.lienzo(
        titulo=f"De 2018 a 2023 el valor agregado de Durango creció {vd:.0f}%, la mitad que el del país;\n"
               f"la manufactura subió {m.loc['31-33', 'cambio_va_dgo']:.0f}%, pero la minería perdió "
               f"{abs(m.loc['21', 'cambio_va_dgo']):.0f}%",
        unidad="Cambio real del valor agregado censal bruto de 2018 a 2023, %; sectores ordenados por su peso en Durango",
        fuente=FUENTE,
        nota=f"Total del país sin extracción de petróleo y gas: {vn:+.0f}%. La minería del país incluye petróleo.\n"
             "*La reforma de subcontratación de 2021 movió personal y valor de este sector a los que contratan. "
             "Peso de cada sector en el valor agregado de Durango en 2023 entre paréntesis.",
        alto_in=5.4, izq_in=1.75, der_in=0.45,
    )
    y = np.arange(len(s))
    ax.barh(y + 0.2, s["cambio_va_dgo"], height=0.38, color=e.PRINCIPAL, label="Durango", zorder=2)
    ax.barh(y - 0.2, s["cambio_va_nac"], height=0.38, color=e.CONTEXTO, label="País", zorder=2)
    for i, (_, f) in enumerate(s.iterrows()):
        v = f["cambio_va_dgo"]
        ax.annotate(f"{'−' if v < 0 else '+'}{abs(v):.0f}", xy=(v, i + 0.2), xytext=(3 if v >= 0 else -3, 0),
                    textcoords="offset points", ha="left" if v >= 0 else "right", va="center", fontsize=7.5,
                    color=e.TEXTO)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{CORTOS[c]} ({p:.0f}%)" for c, p in zip(s["codigo"], s["peso_va_dgo"])], fontsize=8.5)
    e.rejilla_x(ax)
    ax.xaxis.set_major_formatter(e.con_signo())
    ax.set_xlim(-90, 95)
    ax.legend(loc="center right", frameon=False, fontsize=9)
    e.guardar(fig, "censos_sectores")
    print(f"[fig] censos_sectores: Durango {vd:+.1f}%, país sin petróleo {vn:+.1f}%")


def municipios() -> None:
    m = pd.read_csv(PROCESSED / "censos_municipios.csv")
    m = m[m["po_2023"] >= 1000].sort_values("cambio_va_pct")
    caen = m[m["cambio_va_pct"] < -20]
    fig, ax = e.lienzo(
        titulo=f"{len(caen)} municipios perdieron más de una quinta parte de su valor agregado;\n"
               f"{sum(caen['municipio'].isin(SIERRA))} están en la sierra: "
               + ", ".join(f"{r.municipio} {r.cambio_va_pct:.0f}%".replace("-", "−")
                           for r in caen[caen["municipio"].isin(SIERRA)].head(2).itertuples()),
        unidad="Cambio real del valor agregado censal bruto de 2018 a 2023, %; municipios con 1,000 ocupados o más",
        fuente=FUENTE,
        nota="En negro, los municipios a vigilar (perdieron más de 2% del personal ocupado, más de 20% del valor agregado o "
             "un sector pesa más de 60%).\nGuanaceví, Tlahualilo y Poanas crecen, pero dependen de un sector. En Otáez, San Dimas, Tepehuanes y Santiago Papasquiaro INEGI no publica el "
             f"sector más grande\npor confidencialidad. Barras cortadas en +{TOPE}%.",
        alto_in=6.2, izq_in=1.55, der_in=0.45,
    )
    y = np.arange(len(m))
    color = [e.PRINCIPAL if v else e.CONTEXTO for v in m["vigilar"]]
    ax.barh(y, m["cambio_va_pct"].clip(upper=TOPE), height=0.68, color=color, zorder=2)
    for i, v in enumerate(m["cambio_va_pct"]):
        ax.annotate(f"{'−' if v < 0 else '+'}{abs(v):.0f}", xy=(min(v, TOPE), i), xytext=(3 if v >= 0 else -3, 0),
                    textcoords="offset points", ha="left" if v >= 0 else "right", va="center", fontsize=7.5,
                    color=e.TEXTO)
    ax.set_yticks(y)
    ax.set_yticklabels(m["municipio"], fontsize=8.5)
    e.rejilla_x(ax)
    ax.xaxis.set_major_formatter(e.con_signo())
    ax.set_xlim(-100, TOPE + 30)
    e.guardar(fig, "censos_municipios")
    print(f"[fig] censos_municipios: {len(m)} municipios, {len(caen)} con caída de más de 20%")


def main() -> None:
    e.aplicar()
    sectores()
    municipios()


if __name__ == "__main__":
    main()
