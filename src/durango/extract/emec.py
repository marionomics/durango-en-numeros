"""Baja los boletines mensuales de la EMEC (INEGI) con la variación anual por entidad federativa.

Los datos abiertos de la EMEC por entidad (emec_mensual_entidad_federativa_csv.zip) se quedaron en marzo de 2025,
así que el dato reciente se toma del Cuadro 2 del boletín de cada mes: variación anual real de ingresos, personal,
mercancías y remuneraciones, comercio al por mayor y al por menor, por entidad.

El boletín del mes m sale dos meses después y se llama emec{AAAA}_{MM} con el mes de publicación (los datos de
septiembre de 2026 vienen en emec2026_11). Salida: data/raw/emec/boletines/emec{AAAA}_{MM}.pdf. No vuelve a bajar los
que ya existen y se salta los que aún no se publican.
"""

from __future__ import annotations

import requests

from durango.config import RAW

BASE = "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/{anio}/emec/emec{anio}_{mes:02d}.pdf"
# Meses de datos que se bajan (año, mes de los datos).
MESES = [(2025, m) for m in range(1, 13)] + [(2026, m) for m in range(1, 13)]


def publicacion(anio: int, mes: int) -> tuple[int, int]:
    """Año y mes del boletín que trae los datos de (anio, mes)."""
    m = mes + 2
    return (anio + 1, m - 12) if m > 12 else (anio, m)


def main() -> None:
    destino = RAW / "emec" / "boletines"
    destino.mkdir(parents=True, exist_ok=True)
    for anio, mes in MESES:
        pa, pm = publicacion(anio, mes)
        ruta = destino / f"emec{pa}_{pm:02d}.pdf"
        if ruta.exists():
            continue
        r = requests.get(BASE.format(anio=pa, mes=pm), timeout=120, headers={"User-Agent": "durango-en-numeros"})
        if r.status_code == 200 and r.content.startswith(b"%PDF"):
            ruta.write_bytes(r.content)
            print(f"[emec] {ruta.name} (datos de {anio}-{mes:02d})")
        else:
            print(f"[emec] {anio}-{mes:02d}: boletín aún no publicado")


if __name__ == "__main__":
    main()
