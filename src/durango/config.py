"""Rutas y constantes compartidas."""

from functools import lru_cache
from pathlib import Path
import os

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"

load_dotenv(ROOT / ".env")
BANXICO_TOKEN = os.getenv("BANXICO_TOKEN", "")
INEGI_TOKEN = os.getenv("INEGI_TOKEN", "")

# Clave INEGI de Durango.
CVE_ENT_INEGI = "10"

# Regionalización del estado (INAFED, Enciclopedia de los Municipios, "Regionalización - Durango"; ver
# data/README.md). La Sierra incluye la región de las Quebradas: el INAFED no asigna ningún municipio completo a
# las Quebradas y todos los que toca están, al menos en parte, en la Sierra.
REGIONES = {
    "Semidesierto": [
        "Hidalgo", "Mapimí", "Tlahualilo", "San Pedro del Gallo", "San Luis del Cordero", "Nazas", "Lerdo",
        "Gómez Palacio", "Cuencamé", "Santa Clara", "General Simón Bolívar", "San Juan de Guadalupe",
    ],
    "Valles": [
        "Nombre de Dios", "Durango", "Nuevo Ideal", "Canatlán", "Guadalupe Victoria", "Pánuco de Coronado",
        "Poanas", "Súchil", "Vicente Guerrero", "Ocampo", "San Bernardo", "Indé", "Coneto de Comonfort", "El Oro",
        "Rodeo", "San Juan del Río", "Peñón Blanco",
    ],
    "Sierra": [
        "Guanaceví", "Tepehuanes", "Santiago Papasquiaro", "Topia", "Canelas", "Otáez", "Tamazula", "San Dimas",
        "Pueblo Nuevo", "Mezquital",
    ],
}


@lru_cache(maxsize=1)
def _nombres_municipio() -> dict[str, str]:
    import pandas as pd

    eq = pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype={"cvegeo": str})
    return dict(zip(eq["cvegeo"], eq["municipio"]))


def region_de(cvegeo: str) -> str:
    """Región del municipio con esa clave INEGI de 5 dígitos."""
    nombre = _nombres_municipio()[cvegeo]
    return next(r for r, lista in REGIONES.items() if nombre in lista)
