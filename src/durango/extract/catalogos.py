"""Descarga los catálogos de municipios del IMSS y de INEGI.

- IMSS: diccionario de datos de asegurados (xlsx), hoja "entidad-municipio",
  con la clave IMSS alfanumérica de cada municipio (p. ej. "B26" = Durango).
- INEGI: Catálogo Único de Claves Geoestadísticas (servicio wscatgeo, sin token),
  con la clave INEGI de 3 dígitos y la población del Censo 2020.

Salidas en data/raw/catalogos/.
"""

from __future__ import annotations

import json

import requests

from durango.config import CVE_ENT_INEGI, RAW

URL_DICC_IMSS = (
    "https://datos.imss.gob.mx/dataset/e542fbce-18c2-4444-9ffc-1bde69694115/"
    "resource/d54dafd6-d977-45f7-9d68-1962c93d4113/download/diccionario_de_datos_1.xlsx"
)
URL_MGEM_INEGI = f"https://gaia.inegi.org.mx/wscatgeo/v2/mgem/{CVE_ENT_INEGI}"


def main() -> None:
    destino = RAW / "catalogos"
    destino.mkdir(parents=True, exist_ok=True)

    resp = requests.get(URL_DICC_IMSS, timeout=120)
    resp.raise_for_status()
    (destino / "imss_diccionario_asg.xlsx").write_bytes(resp.content)
    print("[catalogos] imss_diccionario_asg.xlsx")

    resp = requests.get(URL_MGEM_INEGI, timeout=120)
    resp.raise_for_status()
    datos = resp.json()["datos"]
    if len(datos) != 39:
        raise RuntimeError(f"[catalogos] INEGI devolvió {len(datos)} municipios, se esperaban 39")
    (destino / "inegi_municipios_durango.json").write_text(
        json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print("[catalogos] inegi_municipios_durango.json: 39 municipios")


if __name__ == "__main__":
    main()
