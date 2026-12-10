"""Monitor de Sequía para los municipios de Durango, en formato largo.

Salida: data/processed/sequia_municipal.csv con cvegeo, municipio, fecha, categoria
("sin_sequia", "D0" … "D4") y nivel (0 = sin sequía, 1 = D0, …, 5 = D4).
"""

from __future__ import annotations

import pandas as pd

from durango.config import CVE_ENT_INEGI, PROCESSED, RAW

NIVEL = {"sin_sequia": 0, "D0": 1, "D1": 2, "D2": 3, "D3": 4, "D4": 5}


def main() -> None:
    d = pd.read_excel(RAW / "conagua" / "MunicipiosSequia.xlsx", sheet_name="MUNICIPIOS", dtype=str)
    d = d[d["CVE_ENT"] == CVE_ENT_INEGI]
    fechas = [c for c in d.columns if not isinstance(c, str)]  # encabezados de fecha
    t = d.melt(id_vars=["CVE_CONCATENADA", "NOMBRE_MUN"], value_vars=fechas,
               var_name="fecha", value_name="categoria")
    t = t.rename(columns={"CVE_CONCATENADA": "cvegeo", "NOMBRE_MUN": "municipio"})
    t["municipio"] = t["municipio"].str.rstrip("*").str.strip()
    t["fecha"] = pd.to_datetime(t["fecha"]).dt.date
    t["categoria"] = t["categoria"].fillna("sin_sequia").str.strip()
    desconocidas = set(t["categoria"]) - set(NIVEL)
    if desconocidas:
        raise SystemExit(f"Categorías de sequía desconocidas: {desconocidas}")
    t["nivel"] = t["categoria"].map(NIVEL)
    t = t.sort_values(["cvegeo", "fecha"], ignore_index=True)
    t.to_csv(PROCESSED / "sequia_municipal.csv", index=False)
    print(f"[clean] sequia_municipal.csv: {t['cvegeo'].nunique()} municipios, "
          f"{t['fecha'].min()} a {t['fecha'].max()}")


if __name__ == "__main__":
    main()
