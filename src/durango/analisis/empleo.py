"""Empleo formal 2026 contra la tendencia 2015–2025, por sector y por municipio (Eje 1).

Método (simple a propósito, para que se pueda explicar en una línea):
- Tendencia de cada grupo = crecimiento anual compuesto del promedio anual de puestos
  (`ta`) entre 2015 y 2025. Los extremos no tocan la pandemia.
- Lo esperado para un mes de 2026 = puestos del mismo mes de 2025 × (1 + tendencia).
  Comparar mes contra mismo mes quita la estacionalidad.
- Brecha = observado − esperado, en puestos, para el último mes y para el promedio
  enero–último mes de 2026.

El salto de noviembre de 2026 en agricultura de Gómez Palacio (+13.8 mil permanentes del
campo en un mes) se aísla como grupo aparte ("agro_gomez") para que no contamine la
lectura del resto. Ver data/README.md.

Salidas en data/processed/:
- empleo_tendencia_estado.csv: total, total sin agro de Gómez Palacio, y ese agro.
- empleo_tendencia_sector.csv: por sector_economico_1.
- empleo_tendencia_municipio.csv: por municipio, con la marca `vigilar` (promedio del año,
  no un solo mes), más una fila de Gómez Palacio sin agricultura (cvegeo "10007-sa").
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED

BASE_INI, BASE_FIN = 2015, 2025
GOMEZ = "10007"
AGRO = "0"
MIN_PUESTOS = 1_000      # municipios más chicos son demasiado ruidosos para marcarlos
UMBRAL_PP = 2.0          # puntos debajo de su tendencia para marcar "vigilar"

SECTORES = {
    "0": "Agricultura, ganadería, silvicultura, pesca y caza",
    "1": "Industrias extractivas",
    "3": "Industrias de transformación",
    "4": "Construcción",
    "5": "Electricidad y agua",
    "6": "Comercio",
    "7": "Transportes y comunicaciones",
    "8": "Servicios para empresas, personas y hogar",
    "9": "Servicios sociales y comunales",
}


def _cargar() -> tuple[pd.DataFrame, pd.Timestamp]:
    d = pd.read_parquet(PROCESSED / "imss_durango_mensual.parquet",
                        columns=["fecha", "cvegeo", "sector_economico_1", "ta"])
    d = d[d["sector_economico_1"] != "sin_empleo"]
    d["agro_gomez"] = (d["cvegeo"] == GOMEZ) & (d["sector_economico_1"] == AGRO)
    return d, d["fecha"].max()


def _compara(serie: pd.Series, ultimo: pd.Timestamp) -> dict:
    """serie: puestos mensuales de un grupo, indexada por fecha."""
    anual = serie.groupby(serie.index.year).mean()
    ini, fin = anual.get(BASE_INI), anual.get(BASE_FIN)
    if not ini or not fin:
        return {}
    tend = (fin / ini) ** (1 / (BASE_FIN - BASE_INI)) - 1

    meses = range(1, ultimo.month + 1)
    obs = pd.Series({m: serie.get(pd.Timestamp(ultimo.year, m, 1) + pd.offsets.MonthEnd(0)) for m in meses})
    prev = pd.Series({m: serie.get(pd.Timestamp(ultimo.year - 1, m, 1) + pd.offsets.MonthEnd(0)) for m in meses})
    esp = prev * (1 + tend)
    u = ultimo.month
    return {
        "puestos_2015": round(ini),
        "puestos_2025": round(fin),
        "tendencia_pct": round(tend * 100, 2),
        f"ta_{ultimo.year - 1}_{u:02d}": int(prev[u]),
        f"ta_{ultimo.year}_{u:02d}": int(obs[u]),
        "crec_anual_pct": round((obs[u] / prev[u] - 1) * 100, 2),
        "diferencia_pp": round((obs[u] / prev[u] - 1 - tend) * 100, 2),
        "brecha_ultimo_mes": int(round(obs[u] - esp[u])),
        "brecha_promedio_anio": int(round((obs - esp).mean())),
        "crec_prom_anio_pct": round(((obs / prev - 1).mean()) * 100, 2),
        "diferencia_prom_pp": round(((obs / prev - 1).mean() - tend) * 100, 2),
    }


def _por_grupo(d: pd.DataFrame, col: str, ultimo: pd.Timestamp) -> pd.DataFrame:
    filas = []
    for clave, g in d.groupby(col):
        r = _compara(g.groupby("fecha")["ta"].sum(), ultimo)
        if r:
            filas.append({col: clave, **r})
    return pd.DataFrame(filas)


def main() -> None:
    d, ultimo = _cargar()

    estado = pd.DataFrame([
        {"grupo": "total", **_compara(d.groupby("fecha")["ta"].sum(), ultimo)},
        {"grupo": "total_sin_agro_gomez",
         **_compara(d[~d["agro_gomez"]].groupby("fecha")["ta"].sum(), ultimo)},
        {"grupo": "agro_gomez", **_compara(d[d["agro_gomez"]].groupby("fecha")["ta"].sum(), ultimo)},
    ])

    sector = _por_grupo(d, "sector_economico_1", ultimo)
    sector.insert(1, "sector", sector["sector_economico_1"].map(SECTORES))

    eq = pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype=str)[["cvegeo", "municipio"]]
    mun = _por_grupo(d, "cvegeo", ultimo).merge(eq, on="cvegeo", how="left")
    sin_agro = d[(d["cvegeo"] == GOMEZ) & ~d["agro_gomez"]].groupby("fecha")["ta"].sum()
    mun = pd.concat([mun, pd.DataFrame([{"cvegeo": f"{GOMEZ}-sa",
                                         "municipio": "Gómez Palacio (sin agricultura)",
                                         **_compara(sin_agro, ultimo)}])], ignore_index=True)
    mun = mun[["cvegeo", "municipio"] + [c for c in mun.columns if c not in ("cvegeo", "municipio")]]
    mun["vigilar"] = (mun["puestos_2025"] >= MIN_PUESTOS) & (
        (mun["diferencia_prom_pp"] <= -UMBRAL_PP) | (mun["crec_prom_anio_pct"] < 0)
    )

    for nombre, t, orden in [("estado", estado, None), ("sector", sector, "brecha_ultimo_mes"),
                             ("municipio", mun, "brecha_ultimo_mes")]:
        if orden:
            t = t.sort_values(orden, ignore_index=True)
        destino = PROCESSED / f"empleo_tendencia_{nombre}.csv"
        t.to_csv(destino, index=False)
        print(f"[analisis] {destino.name}: {len(t)} filas (corte {ultimo:%Y-%m})")


if __name__ == "__main__":
    main()
