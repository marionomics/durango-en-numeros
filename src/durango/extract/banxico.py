"""Descarga series de remesas desde la API del SIE de Banxico.

Documentación: https://www.banxico.org.mx/SieAPIRest/service/v1/doc/consultaDatosSerieRango
Requiere BANXICO_TOKEN en .env.

POR LLENAR: los identificadores de serie (SERIES) de remesas para Durango y
sus municipios. Se buscan en el catálogo del SIE: Sector externo >
Ingresos por remesas > por entidad federativa y municipio.
"""

from __future__ import annotations

import pandas as pd
import requests

from durango.config import BANXICO_TOKEN, RAW

API = "https://www.banxico.org.mx/SieAPIRest/service/v1/series/{ids}/datos/{ini}/{fin}"

# nombre_legible -> id de serie SIE
SERIES: dict[str, str] = {
    # "remesas_durango": "SE....",
}


def descargar(ini: str = "2003-01-01", fin: str = "2026-12-31") -> pd.DataFrame:
    if not BANXICO_TOKEN:
        raise SystemExit("Falta BANXICO_TOKEN en .env")
    if not SERIES:
        raise SystemExit("Llena SERIES con los ids del SIE antes de correr")

    ids = ",".join(SERIES.values())
    resp = requests.get(
        API.format(ids=ids, ini=ini, fin=fin),
        headers={"Bmx-Token": BANXICO_TOKEN},
        timeout=120,
    )
    resp.raise_for_status()

    nombre_por_id = {v: k for k, v in SERIES.items()}
    filas = []
    for serie in resp.json()["bmx"]["series"]:
        for obs in serie.get("datos", []):
            filas.append(
                {
                    "serie": nombre_por_id.get(serie["idSerie"], serie["idSerie"]),
                    "fecha": obs["fecha"],
                    "valor": obs["dato"],
                }
            )
    df = pd.DataFrame(filas)
    df["fecha"] = pd.to_datetime(df["fecha"], dayfirst=True)
    df["valor"] = pd.to_numeric(df["valor"].str.replace(",", ""), errors="coerce")
    return df


def main() -> None:
    df = descargar()
    destino = RAW / "banxico" / "remesas.parquet"
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destino, index=False)
    print(f"[banxico] {len(df):,} observaciones")


if __name__ == "__main__":
    main()
