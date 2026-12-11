"""Producción minera de Durango y del país, por metal. BIE de INEGI, API de indicadores.

Ids verificados el 10 dic. 2026 (Estadística de la industria minerometalúrgica, mensual):
- Volumen de producción minera por principales entidades federativas y municipios (área "10" = Durango,
  "00" = nacional): 1367 oro (kg), 1418 plata (kg), 1470 plomo (t), 1512 cobre (t), 1536 zinc (t).
- Valor de la producción minerometalúrgica nacional, millones de pesos corrientes (solo "00"):
  1335 oro, 1336 plata, 1338 plomo, 1339 cobre, 1340 zinc. Con valor / volumen nacional se obtiene
  el precio implícito de cada metal en pesos. Ojo: el valor es de la industria minerometalúrgica y el
  volumen es de la producción minera, así que ese cociente no sirve como precio; se guarda solo como referencia.
- El volumen también existe para los "principales municipios" (área "10" + clave municipal de 3 dígitos).
  Los 39 municipios se probaron el 10 dic. 2026; responden solo los de MUNICIPIOS (abajo). El resto de la
  producción no se publica por municipio. Si INEGI agrega municipios, hay que volver a probar.

Salida: data/raw/inegi/mineria.parquet (tipo, metal, area, periodo, valor). area: 00, 10 o 10XXX.
"""

from __future__ import annotations

import pandas as pd

from durango.config import INEGI_TOKEN, RAW
from durango.extract.inegi_actividad import API, _get

VOLUMEN = {1367: "oro", 1418: "plata", 1470: "plomo", 1512: "cobre", 1536: "zinc"}
MUNICIPIOS = {  # id -> claves municipales que publica INEGI
    1367: [9, 19, 20, 26, 32, 34], 1418: [4, 9, 19, 20, 26, 32], 1470: [4, 9, 19, 32, 37], 1512: [], 1536: [4],
}
VALOR = {1335: "oro", 1336: "plata", 1338: "plomo", 1339: "cobre", 1340: "zinc"}


def main() -> None:
    if not INEGI_TOKEN:
        raise SystemExit("Falta INEGI_TOKEN en .env")
    filas = []
    pedidos = [("volumen", i, m, a) for i, m in VOLUMEN.items() for a in ("10", "00")]
    pedidos += [("valor_mdp", i, m, "00") for i, m in VALOR.items()]
    pedidos += [("volumen_municipal", i, m, f"10{k:03d}") for i, m in VOLUMEN.items() for k in MUNICIPIOS[i]]
    for tipo, ind, metal, area in pedidos:
        r = _get(API.format(ind=ind, area=area, token=INEGI_TOKEN))
        if r.status_code != 200:
            raise SystemExit(f"minería {ind} ({metal}) área {area}: sin datos")
        for o in r.json()["Series"][0]["OBSERVATIONS"]:
            filas.append(dict(tipo=tipo.replace("_municipal", ""), metal=metal, area=area, periodo=o["TIME_PERIOD"], valor=o["OBS_VALUE"]))
    df = pd.DataFrame(filas)
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    destino = RAW / "inegi" / "mineria.parquet"
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destino, index=False)
    print(f"[inegi] minería: {len(df):,} observaciones; último {df['periodo'].max()}")


if __name__ == "__main__":
    main()
