"""Tabla de proyectos de Durango en evaluación de impacto ambiental federal (SEMARNAT).

Entrada: data/raw/semarnat/gaceta_durango.parquet (make semarnat).
Salida: data/processed/semarnat_mia_durango.csv, una fila por clave de proyecto:
  clave, cvegeo, municipio, municipio_inferido, sector, oficina, modalidad, promovente_proyecto,
  fecha_ingreso, fecha_resolucion, gaceta_ingreso, gaceta_resolucion, descripcion.

- sector y oficina se infieren de la clave (10DU2024E0018: E = energía; una D al final
  de las letras = trámite en la oficina de representación de Durango, sin D = DGIRA central).
- fecha_resolucion vacía = no aparece resuelto en las gacetas bajadas.
- La Gaceta no dice si la resolución autoriza o niega; los plazos de construcción y
  operación ("2 AÑOS, 30 AÑOS") solo se publican cuando hay autorización, así que
  `plazos` sirve de indicio, no de prueba.
"""

from __future__ import annotations

import re
import unicodedata

import pandas as pd

from durango.config import PROCESSED, RAW

SECTORES = {
    "E": "energía eléctrica",
    "H": "hidráulica",
    "I": "industria",
    "M": "minería",
    "V": "vías de comunicación",
    "F": "cambio de uso de suelo forestal",
}
MESES = {"ENE": 1, "FEB": 2, "MAR": 3, "ABR": 4, "MAY": 5, "JUN": 6,
         "JUL": 7, "AGO": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DIC": 12}
FECHA = re.compile(r"\b(\d{1,2})\s*[-/]\s*(ENE|FEB|MAR|ABR|MAY|JUN|JUL|AGO|SEP|OCT|NOV|DIC)\s*[-/]\s*(\d{2,4})\b")
MODALIDAD = re.compile(
    r"(MIA\s*\.?\s*-?\s*(?:REGIONAL|PARTICULAR)(?:\s*CON\s*RIESGO)?|INFORME\s*PREVENTIVO|MIA\s*-?\s*R\b)"
)
CORTE_DESC = re.compile(r"(ELEMENTOS\s*QUE\s*INTEGRAN\s*EL\s*PROYECTO\s*:?|CON\s*FECHA)")
PLAZOS = re.compile(r"\d+\s*(?:AÑOS?|MESES)")


def _llave(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Z]", "", s.upper())


def _municipio_en_texto(texto: str, municipios: dict[str, tuple[str, str]]) -> tuple[str, str]:
    """Respaldo cuando el municipio quedó en la página anterior: solo acepta patrones
    explícitos ("MPIO DE X", "MUNICIPIO DE X", "X, DGO", "X, DURANGO"). Un nombre suelto
    no basta: "Hidalgo Oriente" es una veta, no el municipio de Hidalgo."""
    t = _llave(texto)
    for k in sorted(municipios, key=len, reverse=True):
        if any(p in t for p in (f"MPIODE{k}", f"MUNICIPIODE{k}", f"{k}DGO", f"{k}DURANGO")):
            if k == "DURANGO" and "MPIODEDURANGO" not in t and "MUNICIPIODEDURANGO" not in t:
                continue  # "CENTRO SCT DURANGO", "ESTADO DE DURANGO"
            return municipios[k]
    return "", ""


def _fecha(m: re.Match) -> pd.Timestamp:
    d, mes, a = m.groups()
    a = int(a) + (2000 if len(a) == 2 else 0)
    return pd.Timestamp(a, MESES[mes], int(d))


def parsea(fila: pd.Series, municipios: dict[str, tuple[str, str]]) -> dict:
    t = fila["texto"].upper()
    clave = fila["clave"]
    antes, _, despues = t.partition(clave)

    mun = re.search(r"DURANGO\s+(.+?)\s*$", antes)
    cvegeo, municipio = municipios.get(_llave(mun.group(1)), ("", "")) if mun else ("", "")
    inferido = False
    if not cvegeo:
        cvegeo, municipio = _municipio_en_texto(despues, municipios)
        inferido = bool(cvegeo)

    letras = re.match(r"\d{2}[A-Z]{2}\d{4}([A-Z]+)", clave).group(1)
    mod = MODALIDAD.search(despues)
    cabeza = despues[: mod.start()] if mod else despues
    cola = despues[mod.end():] if mod else ""
    corte = CORTE_DESC.search(cola)
    fechas_txt = cola[: corte.start()] if corte else cola
    fechas = [_fecha(m) for m in FECHA.finditer(fechas_txt)]

    seccion = fila["seccion"].upper()
    if "RESOLUTIV" in seccion:
        tipo = "resolucion"
    elif "INGRESAD" in seccion:
        tipo = "ingreso"
    else:  # sección no detectada: dos fechas = ingreso y resolución
        tipo = "resolucion" if len(fechas) >= 2 else "ingreso"

    return {
        "clave": clave,
        "cvegeo": cvegeo,
        "municipio": municipio,
        "municipio_inferido": inferido,
        "sector": SECTORES.get(letras[0], ""),
        "oficina": "Durango" if letras.endswith("D") and len(letras) > 1 else "DGIRA",
        "modalidad": re.sub(r"\s+", " ", mod.group(1)).replace("MIA.-", "MIA ").strip() if mod else "",
        "promovente_proyecto": re.sub(r"\s+", " ", cabeza).strip(),
        "tipo": tipo,
        "fecha_ingreso": fechas[0] if fechas else pd.NaT,
        "fecha_resolucion": fechas[1] if tipo == "resolucion" and len(fechas) >= 2 else pd.NaT,
        "plazos": ", ".join(PLAZOS.findall(fechas_txt)) if tipo == "resolucion" else "",
        "descripcion": re.sub(r"\s+", " ", cola[corte.end():]).strip()[:500] if corte else "",
        "gaceta": fila["gaceta"],
    }


def main() -> None:
    raw = pd.read_parquet(RAW / "semarnat" / "gaceta_durango.parquet")
    eq = pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype=str)
    municipios = {_llave(m): (c, m) for m, c in zip(eq["municipio"], eq["cvegeo"])}

    e = pd.DataFrame([parsea(f, municipios) for _, f in raw.iterrows()])

    ing = e[e["tipo"] == "ingreso"].sort_values("gaceta").drop_duplicates("clave")
    res = e[e["tipo"] == "resolucion"].sort_values("gaceta").drop_duplicates("clave", keep="last")
    base = (pd.concat([ing, res]).sort_values(["clave", "tipo"])  # "ingreso" antes que "resolucion"
            .groupby("clave").agg(lambda s: next((v for v in s if pd.notna(v) and v != ""), "")))
    base["fecha_ingreso"] = pd.concat([ing, res]).groupby("clave")["fecha_ingreso"].min()
    base["fecha_resolucion"] = res.set_index("clave")["fecha_resolucion"]
    base["gaceta_ingreso"] = ing.set_index("clave")["gaceta"]
    base["gaceta_resolucion"] = res.set_index("clave")["gaceta"]
    base["plazos"] = res.set_index("clave")["plazos"]

    cols = ["cvegeo", "municipio", "municipio_inferido", "sector", "oficina", "modalidad", "promovente_proyecto",
            "fecha_ingreso", "fecha_resolucion", "plazos", "gaceta_ingreso", "gaceta_resolucion",
            "descripcion"]
    out = base.reset_index()[["clave"] + cols].sort_values(["fecha_ingreso", "clave"])
    out.to_csv(PROCESSED / "semarnat_mia_durango.csv", index=False, date_format="%Y-%m-%d")

    print(f"[clean] semarnat_mia_durango.csv: {len(out)} proyectos")
    for c in ["cvegeo", "sector", "modalidad", "fecha_ingreso"]:
        vacio = out[c].isna() | (out[c] == "")
        print(f"  sin {c}: {vacio.sum()}")
    print(out["sector"].value_counts().to_string())


if __name__ == "__main__":
    main()
