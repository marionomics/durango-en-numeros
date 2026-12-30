"""Descarga los datos de precios e inflación: INPC por ciudad y componentes, líneas de pobreza y expectativas.

Fuentes (verificadas el 29 dic. 2026):
- INPC del INEGI (base 2.ª quincena de julio de 2018, con la canasta y los ponderadores actualizados en 2024):
  servicio de datos de los tabulados predefinidos del INEGI (inegi.org.mx/temas/inpc, pestaña Tabulados), que
  devuelve JSON. Cada tabulado trae el último periodo publicado con sus variaciones mensual (o quincenal),
  acumulada y anual. No requiere token.
  Por qué no Banxico ni la API del BIE: las series por ciudad del SIE de Banxico (cuadros CP74 y CP20) terminan con
  la canasta anterior y la API ya no las sirve; la API del BIE no publica las series del INPC actualizado.
- Líneas de pobreza por ingresos del INEGI: boletines mensuales en PDF (no hay archivo de datos).
- Encuesta sobre las Expectativas de los Especialistas en Economía del Sector Privado de Banxico, diciembre de 2026.

Limitación: los tabulados no desglosan por componente para cada ciudad. El desglose (alimentos, energéticos,
vivienda, servicios) es nacional; el de la ciudad de Durango queda pendiente (ver data/README.md).

Salida en data/raw/precios/: un JSON por tabulado y los PDF.
"""

from __future__ import annotations

import json

import requests

from durango.config import RAW

SERVICIO = "https://www.inegi.org.mx/app/tabulados/inp2/serviciocuadros/wsDataService.svc/obtienetabuladoinp/{nc}/4/1"

# Clave del tabulado -> descripción.
TABULADOS = {
    "CA55_2018A": "INPC y sus componentes, mensual",
    "CA57_2018A": "INPC por objeto del gasto, mensual",
    "CA59_2018A": "INPC por ciudad, mensual",
    "CA60_2018A": "INPC por ciudad, quincenal",
    "CA63_2018A": "Subyacente mercancías: genéricos de mayor incidencia, mensual",
    "CA65_2018A": "Subyacente servicios: genéricos de mayor incidencia, mensual",
    "CA67_2018A": "Frutas y verduras: genéricos de mayor incidencia, mensual",
    "CA69_2018A": "Pecuarios: genéricos de mayor incidencia, mensual",
}

PDFS = {
    # Líneas de pobreza, noviembre de 2026 (publicado el 11 dic. 2026) y noviembre de 2025.
    "lp_2026_11.pdf": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/lp/lp2026_12.pdf",
    "lp_2025_11.pdf": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/lp/lp2025_12.pdf",
    # Encuesta de expectativas de Banxico levantada en diciembre de 2026 (publicada el 15 dic. 2026).
    "expectativas_2026_12.pdf": (
        "https://www.banxico.org.mx/publicaciones-y-prensa/encuestas-sobre-las-expectativas-de-los-especialis/"
        "%7B73AEE819-ADD0-ADD5-6102-83EBC6A66290%7D.pdf"
    ),
}


def tabulado(nc: str) -> dict:
    resp = requests.get(SERVICIO.format(nc=nc), timeout=120)
    resp.raise_for_status()
    d = json.loads(resp.content.decode("utf-8-sig"))
    if not d.get("Datos"):
        raise RuntimeError(f"[precios] el tabulado {nc} vino vacío")
    return d


def main() -> None:
    destino = RAW / "precios"
    destino.mkdir(parents=True, exist_ok=True)
    for nc, desc in TABULADOS.items():
        d = tabulado(nc)
        (destino / f"{nc}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
        print(f"[precios] {nc} ({desc}): {len(d['Datos'])} filas, {d['Encab'][0]['periodo_actual'].strip()}")
    for nombre, url in PDFS.items():
        resp = requests.get(url, timeout=120)
        resp.raise_for_status()
        if not resp.content.startswith(b"%PDF"):
            raise RuntimeError(f"[precios] {url} no devolvió un PDF")
        (destino / nombre).write_bytes(resp.content)
    print(f"[precios] {len(PDFS)} PDF en {destino}")


if __name__ == "__main__":
    main()
