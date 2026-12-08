"""Descarga las series de remesas del SIE de Banxico (API REST, requiere BANXICO_TOKEN).

Cuadros del SIE (ids verificados el 7 dic. 2026 en la estructura de cada cuadro):
- CE100 "Ingresos por remesas, distribución por entidad federativa":
  32 entidades y el total nacional, trimestral desde 2003-T1, millones de dólares.
- CE166 "Ingresos por remesas, distribución por municipio": los 39 municipios
  de Durango más "No identificado", trimestral desde 2013-T1, millones de dólares.

Salida: data/raw/banxico/remesas.parquet con columnas nivel, nombre, serie,
fecha (inicio del trimestre) y mdd.
"""

from __future__ import annotations

import pandas as pd
import requests

from durango.config import BANXICO_TOKEN, RAW

API = "https://www.banxico.org.mx/SieAPIRest/service/v1/series/{ids}/datos/{ini}/{fin}"
MAX_SERIES = 20  # límite de series por consulta del API

# CE100, en el orden del cuadro (SE29670 ... SE29702).
ENTIDADES = {
    "Aguascalientes": "SE29670", "Baja California": "SE29671",
    "Baja California Sur": "SE29672", "Campeche": "SE29673",
    "Coahuila": "SE29674", "Colima": "SE29675", "Chiapas": "SE29676",
    "Chihuahua": "SE29677", "Ciudad de México": "SE29678", "Durango": "SE29679",
    "Estado de México": "SE29680", "Guanajuato": "SE29681", "Guerrero": "SE29682",
    "Hidalgo": "SE29683", "Jalisco": "SE29684", "Michoacán": "SE29685",
    "Morelos": "SE29686", "Nayarit": "SE29687", "Nuevo León": "SE29688",
    "Oaxaca": "SE29689", "Puebla": "SE29690", "Querétaro": "SE29691",
    "Quintana Roo": "SE29692", "San Luis Potosí": "SE29693", "Sinaloa": "SE29694",
    "Sonora": "SE29695", "Tabasco": "SE29696", "Tamaulipas": "SE29697",
    "Tlaxcala": "SE29698", "Veracruz": "SE29699", "Yucatán": "SE29700",
    "Zacatecas": "SE29701", "Nacional": "SE29702",
}

# CE166, nodo Durango (SE41477 ... SE41516).
MUNICIPIOS = {
    "Canatlán": "SE41477", "Canelas": "SE41478", "Coneto de Comonfort": "SE41479",
    "Cuencamé": "SE41480", "Durango": "SE41481", "El Oro": "SE41482",
    "General Simón Bolívar": "SE41483", "Gómez Palacio": "SE41484",
    "Guadalupe Victoria": "SE41485", "Guanaceví": "SE41486", "Hidalgo": "SE41487",
    "Indé": "SE41488", "Lerdo": "SE41489", "Mapimí": "SE41490",
    "Mezquital": "SE41491", "Nazas": "SE41492", "Nombre de Dios": "SE41493",
    "Nuevo Ideal": "SE41494", "Ocampo": "SE41495", "Otáez": "SE41496",
    "Pánuco de Coronado": "SE41497", "Peñón Blanco": "SE41498", "Poanas": "SE41499",
    "Pueblo Nuevo": "SE41500", "Rodeo": "SE41501", "San Bernardo": "SE41502",
    "San Dimas": "SE41503", "San Juan de Guadalupe": "SE41504",
    "San Juan del Río": "SE41505", "San Luis del Cordero": "SE41506",
    "San Pedro del Gallo": "SE41507", "Santa Clara": "SE41508",
    "Santiago Papasquiaro": "SE41509", "Súchil": "SE41510", "Tamazula": "SE41511",
    "Tepehuanes": "SE41512", "Tlahualilo": "SE41513", "Topia": "SE41514",
    "Vicente Guerrero": "SE41515", "No identificado": "SE41516",
}


def consulta(ids: list[str], ini: str, fin: str) -> list[dict]:
    resp = requests.get(
        API.format(ids=",".join(ids), ini=ini, fin=fin),
        headers={"Bmx-Token": BANXICO_TOKEN},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["bmx"]["series"]


def descargar(ini: str = "2003-01-01", fin: str = "2026-12-31") -> pd.DataFrame:
    if not BANXICO_TOKEN:
        raise SystemExit("Falta BANXICO_TOKEN en .env")

    catalogo = [("entidad", n, s) for n, s in ENTIDADES.items()]
    catalogo += [("municipio", n, s) for n, s in MUNICIPIOS.items()]
    por_id = {s: (nivel, nombre) for nivel, nombre, s in catalogo}
    ids = [s for _, _, s in catalogo]

    filas = []
    for i in range(0, len(ids), MAX_SERIES):
        for serie in consulta(ids[i : i + MAX_SERIES], ini, fin):
            nivel, nombre = por_id[serie["idSerie"]]
            for obs in serie.get("datos", []):
                filas.append(
                    {"nivel": nivel, "nombre": nombre, "serie": serie["idSerie"],
                     "fecha": obs["fecha"], "mdd": obs["dato"]}
                )

    df = pd.DataFrame(filas)
    faltan = set(ids) - set(df["serie"])
    if faltan:
        raise RuntimeError(f"[banxico] series sin datos: {sorted(faltan)}")
    df["fecha"] = pd.to_datetime(df["fecha"], dayfirst=True)
    # El SIE marca sin dato como "N/E"; se vuelve NaN.
    df["mdd"] = pd.to_numeric(df["mdd"].str.replace(",", ""), errors="coerce")
    return df


def main() -> None:
    df = descargar()
    destino = RAW / "banxico" / "remesas.parquet"
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destino, index=False)
    print(f"[banxico] {len(df):,} observaciones, {df['serie'].nunique()} series, "
          f"hasta {df['fecha'].max():%Y-%m}")


if __name__ == "__main__":
    main()
