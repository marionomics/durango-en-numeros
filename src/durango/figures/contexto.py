"""Gráficas de contexto y de empleo por rama.

- contexto_autopartes: empleo IMSS en autopartes de Durango contra la producción de autos de EE. UU.,
  con los eventos de cronologia_externa.csv.
- ramas_cambio: cambio en puestos IMSS por rama, promedio ene–(último mes) de 2023 contra el año en curso,
  sin el salto de Gómez Palacio (ta_ajustada).
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED
from durango.figures import estilo as e

FUENTE_IMSS = "IMSS, datos abiertos de asegurados"
AUTOPARTES = "38"
BASE_ANIO = 2019
ANIO_COMPARA = 2023
N_BARRAS = 8
MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _m(f: pd.Timestamp) -> str:
    return f"{MES[f.month - 1]}. {f.year}"

CORTOS = {
    "38": "Autopartes y equipo de transporte", "24": "Confección de ropa",
    "26": "Madera (aserraderos y productos)", "27": "Muebles de madera", "03": "Silvicultura",
    "66": "Comercio de materias primas", "34": "Metálicas básicas", "33": "Minerales no metálicos",
    "61": "Comercio de alimentos", "20": "Elaboración de alimentos", "35": "Productos metálicos",
    "41": "Construcción", "84": "Servicios profesionales", "13": "Minería metálica",
    "68": "Comercio de vehículos y refacciones", "02": "Ganadería", "94": "Administración pública",
    "11": "Minería no metálica", "71": "Transporte terrestre", "89": "Servicios personales",
    "64": "Autoservicios y departamentales", "62": "Comercio de ropa", "01": "Agricultura",
    "36": "Maquinaria y equipo", "28": "Papel", "86": "Restaurantes y hoteles",
    "87": "Servicios de esparcimiento", "82": "Servicios financieros", "92": "Servicios médicos",
    "91": "Servicios de enseñanza", "72": "Transporte por agua", "73": "Transporte aéreo",
    "75": "Servicios de transporte", "76": "Comunicaciones", "37": "Equipo eléctrico y electrónico",
    "39": "Otras manufacturas", "31": "Química", "32": "Hule y plástico", "30": "Petróleo y carbón",
    "21": "Bebidas", "22": "Tabaco", "23": "Textil", "25": "Cuero y calzado", "29": "Imprenta y editorial",
    "42": "Trabajos de construcción especializados", "51": "Electricidad", "52": "Agua",
    "63": "Comercio de artículos para el hogar", "65": "Comercio de combustibles",
    "67": "Comercio de maquinaria y equipo", "69": "Comercio de inmuebles y diversos",
    "74": "Transporte ferroviario", "81": "Servicios inmobiliarios y de alquiler",
    "83": "Servicios relacionados con inmuebles", "85": "Alquiler de bienes muebles",
    "88": "Servicios de reparación", "93": "Servicios de asistencia social",
    "12": "Petróleo y gas", "14": "Sal",
}


def _ramas() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "imss_ramas_mensual.parquet")


def contexto_autopartes() -> None:
    r = _ramas()
    dgo = r[r["rama"] == AUTOPARTES].groupby("fecha")["ta"].sum()
    dgo.index = dgo.index.to_period("M").to_timestamp()
    ctx = pd.read_csv(PROCESSED / "contexto_mensual.csv", parse_dates=["mes"])
    eu = ctx[ctx["serie"] == "eeuu_produccion_autos"].set_index("mes")["valor"]
    idx_dgo = dgo / dgo[str(BASE_ANIO)].mean() * 100
    idx_eu = eu / eu[str(BASE_ANIO)].mean() * 100
    ini = pd.Timestamp("2021-01-01")
    idx_dgo, idx_eu = idx_dgo[ini:], idx_eu[ini:]

    pico = dgo["2023":"2024"].idxmax()
    piso = dgo[pico:].idxmin()
    caida = dgo[piso] - dgo[pico]
    ult = dgo.index[-1]
    eu_pico = eu["2023"].max()
    eu_piso = eu[eu["2023"].idxmax():].min()

    fig, ax = e.lienzo(
        titulo="El empleo en autopartes de Durango cayó al ritmo de la producción\n"
               "de autos en EE. UU., y empezó a caer un año antes de los aranceles",
        unidad=f"Índice, promedio de {BASE_ANIO} = 100",
        fuente=f"{FUENTE_IMSS} (rama 38, construcción y ensamble de equipo de transporte y sus partes); "
               "Reserva Federal,\nproducción industrial de vehículos y autopartes (IPG3361T3S, vía FRED). "
               f"Corte: IMSS {ult:%Y-%m}; EE. UU. {idx_eu.index[-1]:%Y-%m}.",
        nota=f"Durango: de {dgo[pico]:,.0f} puestos ({_m(pico)}) a {dgo[piso]:,.0f} ({_m(piso)}), "
             f"{caida:+,.0f}; {dgo[ult]:,.0f} en {_m(ult)}. EE. UU.: −{(1 - eu_piso / eu_pico) * 100:.0f}% "
             "del máximo de 2023 al mínimo.".replace("-", "−"),
        der_in=1.0,
    )
    ax.plot(idx_eu.index, idx_eu.values, color=e.COMPARACION, linewidth=1.8, zorder=2)
    ax.plot(idx_dgo.index, idx_dgo.values, color=e.PRINCIPAL, linewidth=2.4, zorder=3)
    ax.annotate("Durango,\nautopartes", xy=(idx_dgo.index[-1], idx_dgo.iloc[-1]), xytext=(6, 0),
                textcoords="offset points", va="center", fontsize=9, fontweight="semibold",
                color=e.PRINCIPAL, annotation_clip=False)
    ax.annotate("EE. UU.,\nproducción\nde autos", xy=(idx_eu.index[-1], idx_eu.iloc[-1]), xytext=(6, -6),
                textcoords="offset points", va="top", fontsize=9, color=e.COMPARACION,
                annotation_clip=False)

    crono = pd.read_csv(PROCESSED / "cronologia_externa.csv", parse_dates=["fecha"], dtype={"ramas_imss": str})
    eventos = crono[crono["etiqueta"].isin(["Huelga UAW", "Arancel a autopartes", "Corte anula aranceles IEEPA"])]
    textos = {"Huelga UAW": ("Huelga\nen EE. UU.", "left"),
              "Arancel a autopartes": ("Aranceles a autos\ny autopartes", "right"),
              "Corte anula aranceles IEEPA": ("La Corte anula\naranceles de\nemergencia", "left")}
    for _, ev in eventos.iterrows():
        texto, lado = textos[ev["etiqueta"]]
        ax.axvline(ev["fecha"], color=e.CERO, linewidth=0.8, linestyle=(0, (2, 2)), zorder=1)
        pad = " " if lado == "left" else ""
        fin = "" if lado == "left" else " "
        lineas = f"{texto}\n{_m(ev['fecha'])}".split("\n")
        ax.text(ev["fecha"], 71.5, "\n".join(pad + l + fin for l in lineas), fontsize=7.5,
                color=e.TEXTO_SECUNDARIO, va="bottom", ha=lado, linespacing=1.15)

    e.rejilla_y(ax, cero=100)
    ax.set_ylim(70, 135)
    ax.set_xlim(ini, idx_dgo.index[-1])
    anios = range(2021, ult.year + 1)
    ax.set_xticks([pd.Timestamp(f"{a}-01-01") for a in anios])
    ax.set_xticklabels([str(a) for a in anios])
    e.guardar(fig, "contexto_autopartes")
    print(f"[fig] contexto_autopartes: pico {pico:%Y-%m} {dgo[pico]:,.0f}, piso {piso:%Y-%m} "
          f"{dgo[piso]:,.0f}, último {dgo[ult]:,.0f}")


def ramas_cambio() -> None:
    r = _ramas()
    ult = r["fecha"].max()
    m = ult.month
    r = r[(r["fecha"].dt.month <= m) & r["fecha"].dt.year.isin([ANIO_COMPARA, ult.year])]
    prom = (r.groupby(["rama", r["fecha"].dt.year])["ta_ajustada"].sum().unstack(fill_value=0) / m)
    prom["cambio"] = prom[ult.year] - prom[ANIO_COMPARA]
    total = prom["cambio"].sum()
    sel = pd.concat([prom.nsmallest(N_BARRAS, "cambio"), prom.nlargest(N_BARRAS, "cambio")])
    sel = sel.sort_values("cambio")
    sel["nombre"] = sel.index.map(lambda k: CORTOS.get(k, k))
    perdida = prom.loc[["38", "24", "26", "27", "03"], "cambio"].sum()

    fig, ax = e.lienzo(
        titulo=f"Desde {ANIO_COMPARA}, Durango perdió {abs(perdida) / 1e3:.1f} mil empleos formales en autopartes,\n"
               "ropa y madera, y los repuso con alimentos, construcción y servicios",
        unidad=f"Cambio en puestos de trabajo afiliados al IMSS, promedio ene–{MES[m - 1]} {ult.year} contra "
               f"el mismo periodo de {ANIO_COMPARA}",
        fuente=f"{FUENTE_IMSS}, ramas de actividad (2 dígitos). Corte: {ult:%Y-%m}.",
        nota=f"Las {N_BARRAS} ramas que más perdieron y las {N_BARRAS} que más ganaron. Total del estado: "
             f"{total:+,.0f}. Sin los 13,750 puestos agrícolas que aparecieron en\nnov. 2026 en Gómez Palacio. "
             "Madera incluye silvicultura, aserraderos y muebles. Carhartt (confección) cerró en oct. 2023."
             .replace("-", "−"),
        alto_in=5.6, izq_in=2.3, der_in=0.4,
    )
    colores = [e.PRINCIPAL if v < 0 else e.CONTEXTO for v in sel["cambio"]]
    ax.barh(sel["nombre"], sel["cambio"], color=colores, height=0.62, zorder=2)
    lim = sel["cambio"].abs().max() * 1.22
    izq = -sel["cambio"].min() * 1.35
    for y, v in enumerate(sel["cambio"]):
        ax.text(v + (-lim * 0.015 if v < 0 else lim * 0.015), y, f"{v:+,.0f}".replace("-", "−"),
                ha="right" if v < 0 else "left", va="center", fontsize=8.5, color=e.TEXTO)
    e.rejilla_x(ax, cero=0)
    ax.set_xlim(-izq, lim)
    ax.xaxis.set_major_formatter(e.con_signo())
    ax.tick_params(axis="y", labelsize=8.5, labelcolor=e.TEXTO)
    e.guardar(fig, "ramas_cambio")
    print(f"[fig] ramas_cambio: total {total:+,.0f}; autopartes+ropa+madera {perdida:+,.0f}")


def main() -> None:
    e.aplicar()
    contexto_autopartes()
    ramas_cambio()


if __name__ == "__main__":
    main()
