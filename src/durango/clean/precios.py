"""Tablas de precios e inflación a partir de data/raw/precios/ (ver `durango.extract.precios`).

Salidas en data/processed/:
- precios_inflacion_ciudades.csv: inflación anual de las 55 ciudades del INPC y del país, último mes y última
  quincena, con el lugar de cada ciudad (1 = la mayor inflación anual).
- precios_componentes_nacional.csv: componentes del INPC nacional (subyacente, servicios, energéticos, frutas y
  verduras...) y grupos por objeto del gasto, con su variación anual e incidencia mensual.
- precios_genericos_nacional.csv: genéricos de mayor incidencia mensual dentro de cuatro componentes, con su
  variación anual (el INEGI publica los diez de mayor incidencia de cada uno).
- precios_canasta.csv: líneas de pobreza del INEGI (canasta alimentaria y línea de pobreza por ingresos).
- precios_expectativas.csv: expectativas de inflación de la encuesta de Banxico.

Todas las variaciones son anuales: contra el mismo mes (o quincena) del año anterior.
"""

from __future__ import annotations

import json
import re

import pandas as pd
from pypdf import PdfReader

from durango.config import PROCESSED, RAW

ORIGEN = RAW / "precios"
NACIONAL = "Nacional"
CIUDADES = {"CA59_2018A": "mensual", "CA60_2018A": "quincenal"}
COMPONENTES = {"CA55_2018A": "componentes", "CA57_2018A": "objeto del gasto"}
GENERICOS = {"CA63_2018A": "Mercancías", "CA65_2018A": "Servicios", "CA67_2018A": "Frutas y verduras",
             "CA69_2018A": "Pecuarios"}
MESES = {"Ene": 1, "Feb": 2, "Mar": 3, "Abr": 4, "May": 5, "Jun": 6, "Jul": 7, "Ago": 8, "Sep": 9, "Oct": 10,
         "Nov": 11, "Dic": 12}


def _leer(nc: str) -> dict:
    return json.loads((ORIGEN / f"{nc}.json").read_text())


def periodo(texto: str) -> str:
    """' Nov 2026' -> '2026-11'; '1Q Dic 2026' -> '2026-12-1Q'."""
    m = re.match(r"\s*(?:([12])Q\s+)?(\w{3})\s+(\d{4})", texto)
    if not m:
        raise ValueError(f"Periodo no reconocido: {texto!r}")
    q, mes, anio = m.groups()
    return f"{anio}-{MESES[mes]:02d}" + (f"-{q}Q" if q else "")


def _num(v: str) -> float:
    return float(v.replace(",", ""))


def inflacion_ciudades() -> pd.DataFrame:
    filas = []
    for nc, periodicidad in CIUDADES.items():
        d = _leer(nc)
        p = periodo(d["Encab"][0]["periodo_actual"])
        for x in d["Datos"]:
            ciudad = NACIONAL if x["identacion"] == "0" else x["descripcion"].strip()
            filas.append({"periodicidad": periodicidad, "periodo": p, "ciudad": ciudad, "serie_inegi": x["serie"],
                          "var_anual_pct": _num(x["valor_anual"]),
                          "var_periodo_pct": _num(x["valor_mensual"]),
                          "var_acumulada_pct": _num(x["valor_acumulada"])})
    df = pd.DataFrame(filas)
    if (df["ciudad"] == NACIONAL).groupby(df["periodicidad"]).sum().ne(1).any():
        raise RuntimeError("[precios] se esperaba una sola fila nacional por tabulado")
    ciudades = df["ciudad"] != NACIONAL
    df.loc[ciudades, "lugar"] = (df[ciudades].groupby("periodicidad")["var_anual_pct"]
                                 .rank(ascending=False, method="min"))
    df["lugar"] = df["lugar"].astype("Int64")
    df["n_ciudades"] = df[ciudades].groupby("periodicidad")["ciudad"].transform("count").max()
    return df.sort_values(["periodicidad", "lugar"], na_position="first").reset_index(drop=True)


def componentes_nacional() -> pd.DataFrame:
    filas = []
    for nc, clasificacion in COMPONENTES.items():
        d = _leer(nc)
        p = periodo(d["Encab"][0]["periodo_actual"])
        for orden, x in enumerate(d["Datos"]):
            filas.append({"periodo": p, "clasificacion": clasificacion, "orden": orden,
                          "nivel": int(x["identacion"]), "concepto": x["descripcion"].strip(),
                          "var_anual_pct": _num(x["valor_anual"]),
                          "incidencia_mensual_pp": _num(x["valor_incidencia"])})
    return pd.DataFrame(filas)


def genericos_nacional() -> pd.DataFrame:
    filas = []
    for nc, componente in GENERICOS.items():
        d = _leer(nc)
        p = periodo(d["Encab"][0]["periodo_actual"])
        for orden, x in enumerate(d["Datos"][1:], start=1):  # la primera fila es el componente completo
            m = re.match(r"(\d+)\s+(.+)", x["descripcion"].strip())
            filas.append({"periodo": p, "componente": componente, "orden_incidencia": orden,
                          "clave": int(m.group(1)), "generico": m.group(2),
                          "var_anual_pct": _num(x["valor_anual"])})
    return pd.DataFrame(filas)


def _texto_pdf(nombre: str) -> str:
    texto = "\n".join(p.extract_text() for p in PdfReader(ORIGEN / nombre).pages)
    return re.sub(r"[ \u00a0\u2009\u202f]+", " ", texto)


def canasta() -> pd.DataFrame:
    """Valores mensuales por persona de las líneas de pobreza (portada de cada boletín)."""
    filas = []
    for nombre, mes in [("lp_2025_11.pdf", "2025-11"), ("lp_2026_11.pdf", "2026-11")]:
        t = _texto_pdf(nombre)
        # La portada trae, en orden: canasta alimentaria rural y urbana; línea de pobreza rural y urbana.
        nums = re.findall(r"\b(\d \d{3}\.\d{2})\b", t)[:4]
        if len(nums) != 4:
            raise RuntimeError(f"[precios] no se leyeron los cuatro valores de {nombre}")
        claves = [("Canasta alimentaria", "Rural"), ("Canasta alimentaria", "Urbano"),
                  ("Línea de pobreza por ingresos", "Rural"), ("Línea de pobreza por ingresos", "Urbano")]
        for (linea, ambito), v in zip(claves, nums):
            filas.append({"mes": mes, "linea": linea, "ambito": ambito, "pesos": _num(v.replace(" ", ""))})
    df = pd.DataFrame(filas).pivot_table(index=["linea", "ambito"], columns="mes", values="pesos")
    df.columns = [f"pesos_{c.replace('-', '_')}" for c in df.columns]
    df = df.reset_index()
    df["var_anual_pct"] = ((df["pesos_2026_11"] / df["pesos_2025_11"] - 1) * 100).round(1)
    return df


def expectativas() -> pd.DataFrame:
    """Medianas de la encuesta de diciembre de 2026 (Cuadro 2: inflación general y subyacente, dic.-dic.)."""
    t = _texto_pdf("expectativas_2026_12.pdf")
    bloque = t[t.find("Cuadro 2. Expectativas de inflación anual"):][:1500]
    filas = []
    for horizonte in ["2026", "2027", "2028"]:
        j = bloque.find(f"Para {horizonte} (dic.-dic.)")
        med = re.search(r"Mediana\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", bloque[j:])
        if j < 0 or not med:
            raise RuntimeError(f"[precios] no se leyó la expectativa para {horizonte}")
        nov_g, dic_g, nov_s, dic_s = (float(x) for x in med.groups())
        filas.append({"encuesta": "2026-12", "horizonte": f"cierre de {horizonte}", "estadistico": "mediana",
                      "general_pct": dic_g, "subyacente_pct": dic_s, "general_encuesta_previa_pct": nov_g,
                      "subyacente_encuesta_previa_pct": nov_s})
    return pd.DataFrame(filas)


def main() -> None:
    salidas = {
        "precios_inflacion_ciudades.csv": inflacion_ciudades(),
        "precios_componentes_nacional.csv": componentes_nacional(),
        "precios_genericos_nacional.csv": genericos_nacional(),
        "precios_canasta.csv": canasta(),
        "precios_expectativas.csv": expectativas(),
    }
    for nombre, df in salidas.items():
        df.to_csv(PROCESSED / nombre, index=False)
        print(f"[precios] {nombre}: {len(df)} filas")


if __name__ == "__main__":
    main()
