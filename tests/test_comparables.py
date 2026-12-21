import pandas as pd

from durango.analisis.comparables import comparables
from durango.config import PROCESSED


def _juguete() -> pd.DataFrame:
    # región A: 10k, 6k, 18k, 30k; región B: 9k, 11k, 40k, 2k
    return pd.DataFrame({
        "cvegeo": ["a1", "a2", "a3", "a4", "b1", "b2", "b3", "b4"],
        "region": ["A"] * 4 + ["B"] * 4,
        "poblacion": [10_000, 6_000, 18_000, 30_000, 9_000, 11_000, 40_000, 2_000],
    })


def _de(res: pd.DataFrame, c: str) -> pd.DataFrame:
    return res[res["cvegeo"] == c].sort_values("orden")


def test_misma_region_y_tamano():
    r = _de(comparables(_juguete()), "a1")
    propios = set(r.loc[r["misma_region"], "comparable_cvegeo"])
    assert {"a2", "a3"} <= propios
    assert "a4" not in propios


def test_completa_hasta_tres():
    # a4 (30k): en su región solo a3 (18k) cae entre 15k y 60k.
    r = _de(comparables(_juguete()), "a4")
    assert len(r) == 3
    assert r["misma_region"].sum() == 1
    assert (~r["misma_region"]).sum() == 2
    assert r.iloc[0]["comparable_cvegeo"] == "a3"  # los de su región van primero


def test_maximo_cinco():
    pob = pd.DataFrame({"cvegeo": [f"m{i}" for i in range(9)], "region": ["A"] * 9,
                        "poblacion": [1000 + 10 * i for i in range(9)]})
    assert comparables(pob).groupby("cvegeo").size().max() == 5


def test_no_se_compara_consigo_mismo():
    res = comparables(_juguete())
    assert (res["cvegeo"] != res["comparable_cvegeo"]).all()


def test_archivo_real():
    res = pd.read_csv(PROCESSED / "comparables_municipios.csv", dtype={"cvegeo": str, "comparable_cvegeo": str})
    n = res.groupby("cvegeo").size()
    assert len(n) == 39
    assert n.between(3, 5).all()


def test_completa_con_el_mas_cercano_aunque_sea_de_su_region():
    # g (400k) no tiene vecinos de región en el rango; l (170k) es de su región y es el más cercano en tamaño.
    pob = pd.DataFrame({"cvegeo": ["g", "l", "x1", "x2", "x3"], "region": ["S", "S", "V", "V", "V"],
                        "poblacion": [400_000, 170_000, 50_000, 45_000, 700_000]})
    r = _de(comparables(pob), "g")
    assert set(r["comparable_cvegeo"]) == {"x3", "l", "x1"}
