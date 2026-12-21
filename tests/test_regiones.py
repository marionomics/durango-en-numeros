import pandas as pd

from durango.config import PROCESSED, REGIONES, region_de


def _municipios() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype={"cvegeo": str})


def test_cada_municipio_en_una_region():
    asignados = [m for lista in REGIONES.values() for m in lista]
    assert len(asignados) == len(set(asignados)), "un municipio está en dos regiones"
    assert set(asignados) == set(_municipios()["municipio"])
    assert len(asignados) == 39


def test_region_de():
    assert "Durango" in REGIONES[region_de("10005")]
    assert "Gómez Palacio" in REGIONES[region_de("10007")]
