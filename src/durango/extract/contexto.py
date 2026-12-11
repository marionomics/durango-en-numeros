"""Series de contexto nacional e internacional.

- Banxico SIE (requiere BANXICO_TOKEN): tipo de cambio FIX (SF43718, diario), tasa objetivo
  (SF61745, diaria) e inflación anual del INPC (SP30578, mensual). Títulos verificados el
  10 dic. 2026 con el endpoint de metadatos del SIE.
- FRED (Reserva Federal de St. Louis, CSV público, sin llave): producción industrial de
  vehículos automotores y autopartes de EE. UU. (IPG3361T3S, índice 2017 = 100, mensual, desest.).

Salida: data/raw/contexto/series.parquet (fuente, serie, fecha, valor).
"""

from __future__ import annotations

import io

import pandas as pd
import requests

from durango.config import BANXICO_TOKEN, RAW

DESDE = "2015-01-01"
BANXICO = {"SF43718": "tipo_cambio_fix", "SF61745": "tasa_objetivo", "SP30578": "inflacion_anual", "SP1": "inpc"}
FRED = {"IPG3361T3S": "eeuu_produccion_autos"}
API_BMX = "https://www.banxico.org.mx/SieAPIRest/service/v1/series/{ids}/datos/{ini}/{fin}"
API_FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={id}&cosd={ini}"


def banxico() -> pd.DataFrame:
    if not BANXICO_TOKEN:
        raise SystemExit("Falta BANXICO_TOKEN en .env")
    hoy = pd.Timestamp.today().strftime("%Y-%m-%d")
    r = requests.get(API_BMX.format(ids=",".join(BANXICO), ini=DESDE, fin=hoy),
                     headers={"Bmx-Token": BANXICO_TOKEN}, timeout=120)
    r.raise_for_status()
    filas = []
    for s in r.json()["bmx"]["series"]:
        for o in s.get("datos", []):
            filas.append(dict(fuente="Banxico", serie=BANXICO[s["idSerie"]],
                              fecha=pd.to_datetime(o["fecha"], dayfirst=True),
                              valor=pd.to_numeric(o["dato"].replace(",", ""), errors="coerce")))
    return pd.DataFrame(filas)


def fred() -> pd.DataFrame:
    partes = []
    for id_, nombre in FRED.items():
        r = requests.get(API_FRED.format(id=id_, ini=DESDE), timeout=60)
        r.raise_for_status()
        if not r.text.startswith("observation_date"):
            raise SystemExit(f"FRED no devolvió CSV para {id_}")
        d = pd.read_csv(io.StringIO(r.text), parse_dates=["observation_date"])
        partes.append(pd.DataFrame(dict(fuente="FRED", serie=nombre, fecha=d["observation_date"],
                                        valor=pd.to_numeric(d[id_], errors="coerce"))))
    return pd.concat(partes)


def main() -> None:
    df = pd.concat([banxico(), fred()], ignore_index=True).dropna(subset=["valor"])
    destino = RAW / "contexto" / "series.parquet"
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destino, index=False)
    ult = df.groupby("serie")["fecha"].max().dt.strftime("%Y-%m-%d").to_dict()
    print(f"[contexto] {len(df):,} observaciones; último dato: {ult}")


if __name__ == "__main__":
    main()
