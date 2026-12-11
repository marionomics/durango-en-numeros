"""Descarga indicadores del Banco de Información Económica (BIE) de INEGI.

Documentación: https://www.inegi.org.mx/servicios/api-indicadores/
Requiere INEGI_TOKEN en .env.

POR LLENAR: los ids de indicador (INDICADORES), por ejemplo el ITAEE de
Durango, la informalidad laboral y la tasa de desocupación estatal. Se
buscan con el constructor de consultas de la misma página.
"""

from __future__ import annotations

import pandas as pd
import requests

from durango.config import CVE_ENT_INEGI, INEGI_TOKEN, RAW

API = (
    "https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/"
    "INDICATOR/{ind}/es/{area}/false/{fuente}/2.0/{token}?type=json"
)

# nombre_legible -> (id_indicador, fuente). Ids verificados el 8 dic. 2026 en el
# constructor de consultas (inegi.org.mx/servicios/api-indicadores/) y probados con area "10".
# Los ids del BIE se piden con la fuente "BIE-BISE".
INDICADORES: dict[str, tuple[str, str]] = {
    # ITAEE base 2018, serie desestacionalizada, trimestral desde 1980.
    "itaee_indice_desest": ("741927", "BIE-BISE"),
    "itaee_var_trimestral_desest": ("741928", "BIE-BISE"),
    "itaee_var_anual_desest": ("741929", "BIE-BISE"),
    # ENOE trimestral, serie original: tasa de desocupación, desde 2005.
    "enoe_tasa_desocupacion": ("303259", "BIE-BISE"),
    # Población total (BISE); el último dato es 2025.
    "poblacion_total": ("1002000001", "BISE"),
    # PIB nacional trimestral, base 2018, serie desestacionalizada, millones de pesos de 2018
    # (verificado 10 dic. 2026; 735879 es la serie original). Es el equivalente nacional del ITAEE.
    "pib_nacional_desest": ("736181", "BIE-BISE"),
}
# Indicadores que se piden para el país y no para Durango.
AREA_POR_INDICADOR = {"pib_nacional_desest": "00"}
# Pendientes: la informalidad laboral (TIL1) y la subocupación del BIE solo existen a
# nivel nacional (303309 y 380713 dan error con area "10"); buscar la versión estatal
# en el Banco de Indicadores (BISE) o en los tabulados de la ENOE.

# Área geográfica (verificado 8 dic. 2026 con 1002000001, población total, BISE):
# "00" nacional, "10" Durango, "10" + clave municipal de 3 dígitos para municipios ("10005").
AREA = CVE_ENT_INEGI


def descargar() -> pd.DataFrame:
    if not INEGI_TOKEN:
        raise SystemExit("Falta INEGI_TOKEN en .env")
    if not INDICADORES:
        raise SystemExit("Llena INDICADORES antes de correr")

    filas = []
    for nombre, (ind, fuente) in INDICADORES.items():
        area = AREA_POR_INDICADOR.get(nombre, AREA)
        url = API.format(ind=ind, area=area, fuente=fuente, token=INEGI_TOKEN)
        resp = requests.get(url, timeout=120)
        resp.raise_for_status()
        for serie in resp.json()["Series"]:
            for obs in serie["OBSERVATIONS"]:
                filas.append(
                    {"indicador": nombre, "periodo": obs["TIME_PERIOD"], "valor": obs["OBS_VALUE"]}
                )
    df = pd.DataFrame(filas)
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df


def main() -> None:
    df = descargar()
    destino = RAW / "inegi" / "bie.parquet"
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destino, index=False)
    print(f"[inegi] {len(df):,} observaciones")


if __name__ == "__main__":
    main()
