"""Cruces de becerro mexicano a EE. UU. por puerto, USDA AMS (reporte 3486), diario.

El sitio de MyMarketNews (Akamai) rechaza clientes que no son navegador, así que la descarga
se hace una vez desde el navegador: en https://mymarketnews.ams.usda.gov/public_data?slug_id=3486
se consulta la sección "Report Volume" mes por mes (el sitio corta en 1,500 filas por consulta)
y se guarda un CSV con report_date, final_ind, crossing_state, crossing_point,
receipts_current_est y receipts_current_wtd_est. Este script solo lo copia a data/raw/ams/.

Uso: uv run python -m durango.extract.ams --csv ~/Downloads/ams_3486_volumen_2023-05_2026-12.csv
"""

from __future__ import annotations

import argparse
import shutil
from datetime import date
from pathlib import Path

from durango.config import RAW

DIR = RAW / "ams"
COLUMNAS = "report_date,final_ind,crossing_state,crossing_point,receipts_current_est,receipts_current_wtd_est"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--csv", type=Path, required=True)
    args = p.parse_args()
    origen = args.csv.expanduser()
    if origen.read_text().splitlines()[0].strip() != COLUMNAS:
        raise SystemExit(f"{origen}: columnas inesperadas")
    DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy(origen, DIR / origen.name)
    (DIR / "fuente.txt").write_text(
        f"Copiado: {date.today():%Y-%m-%d}\nUSDA AMS, reporte 3486, sección Report Volume\n"
        "https://mymarketnews.ams.usda.gov/public_data?slug_id=3486\n")
    print(f"[ams] {origen.name} -> {DIR}")


if __name__ == "__main__":
    main()
