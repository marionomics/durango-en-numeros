"""Busca en el DENUE (INEGI) los establecimientos de las empresas del tracker de inversiones.

Sirve como evidencia independiente para `estatus_verificable` en
data/processed/tracker_inversiones.csv: si el establecimiento existe, en qué municipio
y con qué tamaño (estrato de personal ocupado).

API: https://www.inegi.org.mx/servicios/api_denue.html (requiere INEGI_TOKEN).
La API da la edición vigente del DENUE y no trae fecha de alta; la fecha solo viene en
la descarga masiva. Una coincidencia prueba que el establecimiento existe, no que la
inversión anunciada (sobre todo si es una ampliación) se haya hecho.

Salida: data/raw/denue/tracker.parquet, una fila por (proyecto, término, establecimiento).
"""

from __future__ import annotations

from urllib.parse import quote

import pandas as pd
import requests

from durango.config import CVE_ENT_INEGI, INEGI_TOKEN, RAW

API = "https://www.inegi.org.mx/app/api/denue/v1/consulta/Nombre/{nombre}/{ent}/1/500/{token}"

# empresa_proyecto del tracker -> términos de búsqueda en el DENUE (nombre o razón social).
# Se omiten proyectos sin empresa identificable por nombre (centro de datos del CLID).
TERMINOS: dict[str, list[str]] = {
    "Coficab II": ["coficab"],
    "LS e-Mobility Solutions": ["ls e-mobility", "ls emobility", "ls e mobility"],
    "Daws Durango Sur": ["daws"],
    "Grupo Aeroportuario OMA": ["aeroportuario", "aeropuerto"],
    "Leoni": ["leoni"],
    "Johnson Controls": ["johnson controls"],
    "Arauco": ["arauco"],
    "Guadiana Logistic Park": ["guadiana logistic"],
    "Farmacias del Ahorro": ["farmacias del ahorro"],
    "Tim Hortons": ["tim hortons"],
    "Cofatech": ["cofatech"],
    "Multipak": ["multipak"],
    "Ammega": ["ammega", "megadyne"],
    "IPSE": ["ipse"],
    "Linamar": ["linamar"],
    "Vishay": ["vishay"],
    "Cisef": ["cisef"],
    "Parque Industrial Laguna": ["parque industrial laguna"],
    "Ciudad La Encantada": ["encantada"],
    "Parque Industrial Centalia": ["centalia"],
    "Kyungshin": ["kyungshin"],
    "Yura Lerdo": ["yura"],
    "Siete Leguas Automotive": ["siete leguas"],
    "Yura Mapimí": ["yura"],
    "Daws San Juan del Río": ["daws"],
    "Liga Mayor Tlahualilo": ["liga mayor"],
    "Fermachem": ["fermachem", "fermaca"],
    "Fermaca - Durango Digital City": ["fermaca", "digital city"],
    "EcoCab, tercera planta": ["ecocab"],
    "Pilgrim's, ampliación": ["pilgrim"],
    "MLS, centro de ingeniería": ["mls"],
    "Solarever, fábrica de celdas y paneles solares": ["solarever"],
}

CAMPOS = ["CLEE", "Id", "Nombre", "Razon_social", "Clase_actividad", "Estrato",
          "Calle", "Colonia", "Ubicacion", "Sitio_internet", "Latitud", "Longitud"]


def buscar(termino: str) -> list[dict]:
    url = API.format(nombre=quote(termino), ent=CVE_ENT_INEGI, token=INEGI_TOKEN)
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    datos = resp.json()
    return datos if isinstance(datos, list) else []


def main() -> None:
    if not INEGI_TOKEN:
        raise SystemExit("Falta INEGI_TOKEN en .env")
    cache: dict[str, list[dict]] = {}
    filas = []
    for proyecto, terminos in TERMINOS.items():
        for t in terminos:
            if t not in cache:
                cache[t] = buscar(t)
            for est in cache[t]:
                fila = {"empresa_proyecto": proyecto, "termino": t}
                fila.update({c: est.get(c) for c in CAMPOS})
                filas.append(fila)
    df = pd.DataFrame(filas)
    if len(df):
        df["Ubicacion"] = df["Ubicacion"].str.replace(r"\s+", " ", regex=True).str.strip()
        df["cvegeo"] = df["CLEE"].str[:5]
    destino = RAW / "denue" / "tracker.parquet"
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destino, index=False)
    print(f"[denue] {len(df):,} coincidencias para {df['empresa_proyecto'].nunique() if len(df) else 0} "
          f"de {len(TERMINOS)} proyectos")


if __name__ == "__main__":
    main()
