"""Actividad económica por sector: PIB por entidad federativa (anual) y actividad industrial
por entidad federativa (mensual), de Durango y del total nacional. BIE de INEGI, API de indicadores.

Ids verificados el 10 dic. 2026 (nombre con el endpoint CL_INDICATOR; el área "10" da Durango
y "00" el nacional con el mismo id):
- PIB por entidad federativa, base 2018, valores a precios constantes de 2018 (millones de pesos),
  anual 2003–2025 (2025 preliminar, actualizado el 7 dic. 2026): ids 756261 a 756302, en el orden
  del árbol del BIE (total, primarias, secundarias con sus ramas, terciarias con sus sectores).
- Actividad industrial por entidad federativa, base 2018, series originales, índice 2018 = 100,
  mensual desde 2003: ids 739271 a 739280 (secundarias, minería, electricidad, construcción,
  manufacturas).
El ITAEE (741927) no existe con el área "00": el nacional equivalente es el IGAE.

Salida: data/raw/inegi/actividad.parquet (fuente, id, nombre, area, periodo, valor).
"""

from __future__ import annotations

import time

import pandas as pd
import requests

from durango.config import INEGI_TOKEN, RAW

API = ("https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/"
       "INDICATOR/{ind}/es/{area}/false/BIE-BISE/2.0/{token}?type=json")
META = ("https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/"
        "CL_INDICATOR/{ind}/es/BIE-BISE/2.0/{token}?type=json")
AREAS = ["00", "10"]
GRUPOS = {
    "pibe": range(756261, 756303),
    "aief": range(739271, 739281),
}


def _get(url: str) -> requests.Response:
    for intento in range(3):
        r = requests.get(url, timeout=60)
        if r.status_code == 200 or r.status_code == 400:
            return r
        time.sleep(2 * (intento + 1))
    r.raise_for_status()
    return r


def main() -> None:
    if not INEGI_TOKEN:
        raise SystemExit("Falta INEGI_TOKEN en .env")
    filas = []
    for fuente, ids in GRUPOS.items():
        for ind in ids:
            meta = _get(META.format(ind=ind, token=INEGI_TOKEN))
            if meta.status_code != 200:
                continue  # hueco en la numeración del árbol
            nombre = meta.json()["CODE"][0]["Description"].strip()
            for area in AREAS:
                r = _get(API.format(ind=ind, area=area, token=INEGI_TOKEN))
                if r.status_code != 200:
                    raise SystemExit(f"{fuente} {ind} área {area}: sin datos")
                for o in r.json()["Series"][0]["OBSERVATIONS"]:
                    filas.append(dict(fuente=fuente, id=str(ind), nombre=nombre, area=area,
                                      periodo=o["TIME_PERIOD"], valor=o["OBS_VALUE"]))
    df = pd.DataFrame(filas)
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    destino = RAW / "inegi" / "actividad.parquet"
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destino, index=False)
    ult = df.groupby("fuente")["periodo"].max().to_dict()
    print(f"[inegi] actividad: {len(df):,} observaciones, {df['id'].nunique()} series; último: {ult}")


if __name__ == "__main__":
    main()
