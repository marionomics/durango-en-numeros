"""Rutas y constantes compartidas."""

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

# Regiones de análisis (ajustar a la regionalización oficial).
REGIONES = {
    "Capital": ["Durango"],
    "La Laguna": ["Gómez Palacio", "Lerdo", "Tlahualilo", "Mapimí"],
    "Valles y Centro": [],
    "Sierra": [],
    "Semidesierto": [],
}
