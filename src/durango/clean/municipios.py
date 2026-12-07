"""Tabla de equivalencias de claves de municipio IMSS -> INEGI para Durango.

El cruce se hace por nombre normalizado (sin acentos ni mayúsculas) y falla si
algún municipio queda sin pareja.

Salida: data/processed/equivalencias_municipios.csv
"""

from __future__ import annotations

import json
import unicodedata

import pandas as pd

from durango.config import CVE_ENT_INEGI, PROCESSED, RAW


def normaliza(nombre: str) -> str:
    sin_acentos = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return " ".join(sin_acentos.lower().split())


def catalogo_imss() -> pd.DataFrame:
    hoja = pd.read_excel(
        RAW / "catalogos" / "imss_diccionario_asg.xlsx",
        sheet_name="entidad-municipio",
        header=1,
        dtype=str,
    )
    hoja = hoja[hoja["cve_entidad"].str.strip().str.zfill(2) == CVE_ENT_INEGI]
    return pd.DataFrame(
        {
            "cve_municipio_imss": hoja["cve_municipio"].str.strip(),
            "llave": hoja["descripción municipio"].map(normaliza),
        }
    )


def catalogo_inegi() -> pd.DataFrame:
    datos = json.loads((RAW / "catalogos" / "inegi_municipios_durango.json").read_text("utf-8"))
    df = pd.DataFrame(datos)
    return pd.DataFrame(
        {
            "cvegeo": df["cvegeo"],
            "cve_mun_inegi": df["cve_mun"],
            "municipio": df["nomgeo"],
            "pob_total_2020": pd.to_numeric(df["pob_total"]),
            "llave": df["nomgeo"].map(normaliza),
        }
    )


def main() -> None:
    imss, inegi = catalogo_imss(), catalogo_inegi()
    tabla = inegi.merge(imss, on="llave", how="outer", indicator=True)
    huerfanos = tabla[tabla["_merge"] != "both"]
    if not huerfanos.empty:
        raise SystemExit(f"Municipios sin pareja IMSS/INEGI:\n{huerfanos}")

    tabla = tabla.drop(columns=["llave", "_merge"]).sort_values("cvegeo")
    PROCESSED.mkdir(parents=True, exist_ok=True)
    destino = PROCESSED / "equivalencias_municipios.csv"
    tabla.to_csv(destino, index=False)
    print(f"[clean] {destino.name}: {len(tabla)} municipios")


if __name__ == "__main__":
    main()
