"""Variación anual de la EMEC por entidad, a partir del Cuadro 2 de los boletines mensuales del INEGI.

Entrada: data/raw/emec/boletines/*.pdf (`make emec`). Se convierte cada PDF a texto con `pdftotext -layout`
(poppler) y se lee el cuadro "Variación de los indicadores de empresas comerciales, según sector de actividad y
entidad federativa".

Salida: data/processed/emec_entidad_variacion.csv: mes (AAAA-MM de los datos), entidad, sector (mayor, menor),
variable (ingresos, personal, mercancias, remuneraciones_medias), variacion_anual (%, real salvo personal), boletin.
"""

from __future__ import annotations

import re
import subprocess

import pandas as pd

from durango.config import PROCESSED, RAW

MESES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
         "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}
VARIABLES = ["ingresos", "personal", "mercancias", "remuneraciones_medias"]
ENTIDADES = ["Aguascalientes", "Baja California", "Baja California Sur", "Campeche", "Coahuila de Zaragoza", "Colima",
             "Chiapas", "Chihuahua", "Ciudad de México", "Durango", "Guanajuato", "Guerrero", "Hidalgo", "Jalisco",
             "México", "Michoacán de Ocampo", "Morelos", "Nayarit", "Nuevo León", "Oaxaca", "Puebla", "Querétaro",
             "Quintana Roo", "San Luis Potosí", "Sinaloa", "Sonora", "Tabasco", "Tamaulipas", "Tlaxcala",
             "Veracruz de Ignacio de la Llave", "Yucatán", "Zacatecas"]
NUM = r"(-?\d+\.\d)"


def _lee(ruta) -> list[dict]:
    texto = subprocess.run(["pdftotext", "-layout", str(ruta), "-"], capture_output=True, text=True, check=True).stdout
    m = re.search(r"(según|por) sector de actividad y entidad federativa", texto)
    if not m:
        raise SystemExit(f"{ruta.name}: no encontré el cuadro por entidad")
    bloque = texto[m.end():m.end() + 7000]
    m = re.search(r"(" + "|".join(MESES) + r") de (\d{4})", bloque)
    mes = f"{m.group(2)}-{MESES[m.group(1)]:02d}"
    filas, pendiente = [], ""
    for linea in bloque.splitlines():
        r = re.match(r"\s*([^\d-].*?)?\s{2,}" + r"\s+".join([NUM] * 8) + r"\s*$", linea)
        if not r:
            # Un nombre largo puede partirse en dos líneas ("Coahuila de" / números / "Zaragoza").
            t = linea.strip()
            if t and not re.search(r"\d", t) and len(t) < 40:
                pendiente = t
            continue
        nombre = (r.group(1) or pendiente).strip()
        pendiente = ""
        if nombre in ("Estados Unidos Mexicanos", "Nacional"):
            entidad = "Nacional"
        else:
            # La más larga que empiece igual (Baja California Sur antes que Baja California).
            opciones = [e for e in ENTIDADES if e.startswith(nombre) or nombre.startswith(e)]
            if not opciones:
                continue
            entidad = max(opciones, key=len) if nombre.startswith(max(opciones, key=len)) else min(opciones, key=len)
        valores = [float(x) for x in r.groups()[1:]]
        for k, sector in enumerate(["mayor", "menor"]):
            for j, v in enumerate(VARIABLES):
                filas.append(dict(mes=mes, entidad=entidad, sector=sector, variable=v,
                                  variacion_anual=valores[4 * k + j], boletin=ruta.stem))
    if len({f["entidad"] for f in filas}) != 33:
        raise SystemExit(f"{ruta.name}: leí {len({f['entidad'] for f in filas})} entidades, se esperaban 33")
    return filas


def main() -> None:
    archivos = sorted((RAW / "emec" / "boletines").glob("emec*.pdf"))
    if not archivos:
        raise SystemExit("No hay boletines en data/raw/emec/boletines. Corre: make emec")
    t = pd.DataFrame([f for ruta in archivos for f in _lee(ruta)])
    t = t.sort_values(["mes", "entidad", "sector", "variable"])
    t.to_csv(PROCESSED / "emec_entidad_variacion.csv", index=False)
    print(f"[clean] emec_entidad_variacion.csv ({len(t)} filas, {t['mes'].min()} a {t['mes'].max()})")


if __name__ == "__main__":
    main()
