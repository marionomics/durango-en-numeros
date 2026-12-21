import pandas as pd

from durango.analisis.oportunidades_municipal import cuadrante, matriz_censos, matriz_imss
from durango.config import PROCESSED


def test_cuadrantes():
    assert cuadrante(1.5, 3) == "motor"
    assert cuadrante(1.5, -1) == "en_riesgo"
    assert cuadrante(0.5, 2) == "emergente"
    assert cuadrante(0.5, -2) == "rezagado"


def _censos(n_sub: int) -> pd.DataFrame:
    filas = []
    for i in range(n_sub):
        cod = f"3{i:02d}"
        for censo, po_m, po_e in [(2019, 200, 2000), (2024, 220 + i, 2100)]:
            filas.append({"censo": censo, "cvegeo": "10099", "nivel": "subsector", "codigo": cod,
                          "actividad": f"S{i}", "personal_ocupado": po_m})
            filas.append({"censo": censo, "cvegeo": "10", "nivel": "subsector", "codigo": cod,
                          "actividad": f"S{i}", "personal_ocupado": po_e})
    return pd.DataFrame(filas)


def test_censos_requiere_cinco():
    assert matriz_censos(_censos(4)).empty
    assert matriz_censos(_censos(5))["codigo"].nunique() == 5


def test_imss_ventana_12_meses():
    fechas = pd.date_range("2024-01-31", periods=36, freq="ME")
    filas = []
    for k, f in enumerate(fechas):
        filas.append({"fecha": f, "cvegeo": "10099", "rama": "01", "rama_nombre": "A", "ta_ajustada": 100 if k < 24 else 110})
        for r in ("02", "03"):
            filas.append({"fecha": f, "cvegeo": "10099", "rama": r, "rama_nombre": r, "ta_ajustada": 50})
        for r in ("01", "02", "03"):
            filas.append({"fecha": f, "cvegeo": "10098", "rama": r, "rama_nombre": r, "ta_ajustada": 1000})
    m = matriz_imss(pd.DataFrame(filas))
    a = m[(m["cvegeo"] == "10099") & (m["codigo"] == "01")].iloc[0]
    assert round(a["crec_mun_pct"], 6) == 10.0  # 12 meses en 110 contra 12 en 100
    assert set(m.loc[m["cvegeo"] == "10099", "codigo"]) == {"01", "02", "03"}


def test_real_cobertura():
    t = pd.read_csv(PROCESSED / "oportunidades_municipio.csv", dtype={"cvegeo": str})
    fuentes = t.groupby("cvegeo")["fuente"].nunique()
    assert (fuentes == 1).all()
    n_censos = t.loc[t["fuente"] == "censos", "cvegeo"].nunique()
    assert 9 <= n_censos <= 15
