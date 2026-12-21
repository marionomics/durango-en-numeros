import json

import pandas as pd

from durango.config import PROCESSED

TOPO = PROCESSED / "durango_municipios.topo.json"


def test_39_municipios():
    topo = json.loads(TOPO.read_text())
    geoms = topo["objects"]["municipios"]["geometries"]
    claves = {g["properties"]["cvegeo"] for g in geoms}
    eq = pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype={"cvegeo": str})
    assert len(geoms) == 39
    assert claves == set(eq["cvegeo"])
    assert all(g["properties"]["nombre"] for g in geoms)
    assert TOPO.stat().st_size < 300_000
