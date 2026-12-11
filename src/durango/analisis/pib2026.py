"""Estimación del crecimiento del PIB de 2026: Durango (ITAEE) contra el país (PIB trimestral).

Entrada: data/processed/inegi_durango.csv (itaee_indice_desest y pib_nacional_desest, series desestacionalizadas).

Método: el crecimiento anual es el del promedio de los cuatro trimestres de 2026 contra el de 2025. Los trimestres
observados se toman tal cual; los que faltan se completan con tres supuestos sobre su variación trimestral:
- baja: −1% cada trimestre que falta
- plano (central): el último trimestre observado se repite
- tendencia: cada trimestre que falta crece el promedio trimestral de lo observado en 2026

Salida: data/processed/pib_estimacion_2026.csv con area, escenario, crec_2026 (%), trimestres_observados,
ultimo_trimestre, crec_2025 (%, misma fuente) y arrastre (% si todo lo que falta se quedara en el último dato
observado; igual a "plano").

Cuidados: el ITAEE todavía no incorpora la revisión del PIB estatal publicada el 7 dic. 2026 (con el ITAEE, 2025 da
−2.8%; con el PIB estatal, −2.0%). Es una estimación con supuestos explícitos, no un pronóstico. El ITAEE del 3T
sale a fines de enero y reduce el rango.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED

SERIES = {"Durango": "itaee_indice_desest", "Nacional": "pib_nacional_desest"}
ANIO = 2026
BAJA = -0.01


def estimar(s: pd.Series) -> list[dict]:
    """s: serie trimestral desestacionalizada indexada por periodo ("2026T2")."""
    s = s.sort_index()
    obs = s[s.index.str.startswith(str(ANIO))]
    previo = s[s.index.str.startswith(str(ANIO - 1))]
    antes = s[s.index.str.startswith(str(ANIO - 2))]
    if len(previo) != 4 or len(antes) != 4 or obs.empty:
        raise SystemExit("Faltan trimestres de 2024, 2025 o 2026")
    faltan = 4 - len(obs)
    ultimo = obs.iloc[-1]
    # Promedio de las variaciones trimestrales de 2026 (incluye la del 4T del año anterior al 1T).
    cadena = pd.concat([previo.iloc[-1:], obs])
    tendencia = (cadena.iloc[-1] / cadena.iloc[0]) ** (1 / (len(cadena) - 1)) - 1
    filas = []
    for escenario, g in [("baja", BAJA), ("plano", 0.0), ("tendencia", tendencia)]:
        resto = [ultimo * (1 + g) ** (k + 1) for k in range(faltan)]
        prom = (obs.sum() + sum(resto)) / 4
        filas.append(dict(escenario=escenario, supuesto_trimestral=round(g * 100, 2),
                          crec_2026=round((prom / previo.mean() - 1) * 100, 2)))
    for f in filas:
        f.update(trimestres_observados=len(obs), ultimo_trimestre=obs.index[-1],
                 crec_2025=round((previo.mean() / antes.mean() - 1) * 100, 2))
    return filas


def main() -> None:
    d = pd.read_csv(PROCESSED / "inegi_durango.csv")
    filas = []
    for area, ind in SERIES.items():
        s = d[d["indicador"] == ind].set_index("periodo")["valor"]
        filas += [dict(area=area, **f) for f in estimar(s)]
    t = pd.DataFrame(filas)
    t.to_csv(PROCESSED / "pib_estimacion_2026.csv", index=False)
    for area, g in t.groupby("area", sort=False):
        e = g.set_index("escenario")["crec_2026"]
        print(f"[analisis] PIB {ANIO} {area} (al {g['ultimo_trimestre'].iloc[0]}): {e['baja']:+.1f}% a "
              f"{e['tendencia']:+.1f}%, central {e['plano']:+.1f}%")


if __name__ == "__main__":
    main()
