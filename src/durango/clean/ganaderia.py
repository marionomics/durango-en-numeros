"""Producción pecuaria de Durango por municipio, especie y producto (SIAP, cierres anuales).

Cuidado al usarla:
- No mide exportaciones ni inventario de cabezas: no sirve para medir el cierre fronterizo.
- Los crecimientos estatales anteriores a 2025 son casi constantes (1.5-2% anual en casi
  todos los estados) y 2025 trae saltos atípicos (Durango leche +34%): parece un ajuste
  de serie, no un cambio real.
- El "ganado en pie" de La Laguna (Tlahualilo, Gómez Palacio) es sobre todo ganado de
  lechería y engorda, no becerro de exportación.

Salida: data/processed/ganaderia_municipal.csv
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED, RAW

DIR = RAW / "siap"
NUM = ["Volumen", "Peso", "Precio", "Valor", "Asacrificado"]


def main() -> None:
    partes = []
    for f in sorted(DIR.glob("cierre_pecuario_*.csv")):
        d = pd.read_csv(f, encoding="latin-1", dtype=str)
        partes.append(d[d["Cveestado"].str.strip() == "10"])
    d = pd.concat(partes, ignore_index=True)
    for c in NUM:
        d[c] = pd.to_numeric(d[c].str.replace(",", ""), errors="coerce")
    for c in ("Nomespecie", "Nomproducto", "Nommunicipio"):
        d[c] = d[c].str.strip()
    d["Nomproducto"] = d["Nomproducto"].str.capitalize()
    t = pd.DataFrame({
        "anio": d["Anio"].astype(int),
        "cvegeo": "10" + d["Cvempio"].str.strip().str.zfill(3),
        "municipio": d["Nommunicipio"],
        "especie": d["Nomespecie"],
        "producto": d["Nomproducto"],
        "volumen_ton": d["Volumen"],
        "precio_mxn_kg": d["Precio"],
        "valor_miles_mxn": d["Valor"],
        "animales_sacrificados": d["Asacrificado"],
    }).sort_values(["anio", "cvegeo", "especie", "producto"])
    destino = PROCESSED / "ganaderia_municipal.csv"
    t.to_csv(destino, index=False)
    print(f"[clean] {destino.name}: {len(t):,} filas, {t['anio'].min()}-{t['anio'].max()}, "
          f"{t['cvegeo'].nunique()} municipios")


if __name__ == "__main__":
    main()
