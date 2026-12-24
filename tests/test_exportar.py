import json
import math

import pytest

from durango.config import ROOT
from durango.web.exportar import conteo_cuadrantes, corte_texto, exportar, slug

CONGELADOS = ROOT / "web" / "static" / "datos"
DATOS = None


@pytest.fixture(scope="module", autouse=True)
def _exportado(tmp_path_factory):
    # Se exporta a una carpeta temporal: las pruebas no tocan la edición congelada de web/static/datos.
    global DATOS
    DATOS = tmp_path_factory.mktemp("datos")
    exportar(DATOS)


def _sin_constantes(c):
    raise ValueError(f"constante no válida en JSON: {c}")


def _leer(p):
    return json.loads(p.read_text(), parse_constant=_sin_constantes)


def test_slug():
    assert slug("Gómez Palacio") == "gomez-palacio"
    assert slug("Peñón Blanco") == "penon-blanco"
    assert slug("San Juan del Río") == "san-juan-del-rio"
    slugs = [m["slug"] for m in _leer(DATOS / "municipios.json")["municipios"]]
    assert len(slugs) == 39 and len(set(slugs)) == 39


def test_sin_nan():
    archivos = list(DATOS.rglob("*.json"))
    assert len(archivos) >= 43
    for p in archivos:
        _leer(p)  # falla con NaN o Infinity


def test_39_paginas():
    assert len(list((DATOS / "municipio").glob("*.json"))) == 39


def test_todos_tienen_corte():
    for p in DATOS.rglob("*.json"):
        if p.name == "mapa.topo.json":
            continue
        assert _leer(p).get("corte"), p.name


def test_municipio_sin_imss():
    m = _leer(DATOS / "municipio" / "san-bernardo.json")
    assert m["serie_imss"] == []
    empleo = next(i for i in m["indicadores"] if i["clave"] == "crec_imss_anual_pct")
    assert empleo["valor"] is None


def test_indicadores_y_estado():
    m = _leer(DATOS / "municipio" / "durango.json")
    assert [i["clave"] for i in m["indicadores"]] == [
        "crec_imss_anual_pct", "puestos_imss_por_100_15a64", "salario_pct_estatal",
        "crec_pob_2020_2025_pct", "remesas_usd_por_habitante", "censo_va_por_ocupado_miles"]
    va = m["indicadores"][-1]
    assert math.isclose(va["valor_estado"], 383.7, abs_tol=0.5)
    assert 3 <= len(m["comparables"]) <= 5
    assert m["matriz"]["fuente"] == "censos"


def test_portada():
    p = _leer(DATOS / "portada.json")
    assert p["cifra"] == "+0.8%"
    assert p["etiqueta"] == "Estimación para 2026"
    assert p["texto"] == "La economía de Durango crecería 0.8% en 2026, frente a 2.0% del país."
    assert "+0.1% a +1.4%" in p["nota"]
    assert p["corte"] == "Durango, segundo trimestre de 2026; país, tercer trimestre de 2026"
    assert "ITAEE" in p["fuente"] or "Actividad Económica Estatal" in p["fuente"]


def test_empleo_sin_alta_de_gomez():
    d = _leer(DATOS / "municipio" / "lerdo.json")
    e = d["indicadores"][0]
    assert math.isclose(e["valor_estado"], 4.52, abs_tol=0.01)
    g = _leer(DATOS / "municipio" / "gomez-palacio.json")["indicadores"][0]
    assert math.isclose(g["valor"], 4.16, abs_tol=0.01)
    assert "alta agrícola" in g["nota"]


def test_alertas_formales():
    from durango.web.exportar import alertas_formales

    cortes = {"imss": "noviembre de 2026", "remesas": "tercer trimestre de 2026", "finanzas": "2025"}
    assert alertas_formales("censos: perdió empleo, concentrado en un sector; remesas −42% en un año", cortes) == [
        "Perdió personal ocupado entre 2018 y 2023 (INEGI, Censos Económicos).",
        "Más de 60% del personal ocupado se concentra en un solo sector (INEGI, Censos Económicos).",
        "Las remesas cayeron 42% en el último año (Banxico, tercer trimestre de 2026).",
    ]
    assert alertas_formales("menos de 5% de ingresos propios", cortes) == [
        "Menos de 5% de sus ingresos son propios (INEGI, finanzas públicas municipales, 2025)."]
    assert alertas_formales(float("nan"), cortes) == []


def test_serie_de_gomez_trae_nota():
    g = _leer(DATOS / "municipio" / "gomez-palacio.json")
    assert "alta agrícola" in g["nota_serie"]
    assert _leer(DATOS / "municipio" / "lerdo.json")["nota_serie"] is None


def test_exportar_no_toca_la_edicion_congelada():
    assert DATOS != CONGELADOS and (DATOS / "portada.json").exists()


def test_corte_texto():
    assert corte_texto("2026-11") == "noviembre de 2026"
    assert corte_texto("2026Q3") == "tercer trimestre de 2026"
    assert corte_texto("2025") == "2025"
    assert corte_texto("2026T2") == "segundo trimestre de 2026"


def test_cortes_formales_en_json():
    m = _leer(DATOS / "municipio" / "lerdo.json")
    assert m["indicadores"][0]["corte"] == "noviembre de 2026"
    sin_serie = json.dumps({k: v for k, v in m.items() if k != "serie_imss"}, ensure_ascii=False)
    assert "2026-11" not in sin_serie and "2026Q3" not in sin_serie


def test_conteo_con_los_cuatro_cuadrantes():
    import pandas as pd
    c = conteo_cuadrantes(pd.Series(["motor", "motor", "rezagado"]))
    assert c == {"motor": 2, "en_riesgo": 0, "emergente": 0, "rezagado": 1}


def test_oportunidades_trae_umbral():
    assert _leer(DATOS / "estado" / "oportunidades.json")["min_po"] == 1000


def test_portada_toma_el_pais_de_los_datos():
    p = _leer(DATOS / "portada.json")
    assert p["valor_pais"] == 2.0


def test_ejes():
    d = _leer(DATOS / "estado" / "desempeno.json")
    # Las aportaciones suman el cambio total del PIB (la gráfica 2 del reporte).
    assert abs(sum(g["durango"] for g in d["grupos"]) - d["total"]["durango"]) < 0.3
    assert d["estimacion_2026"]["baja"] <= d["estimacion_2026"]["durango"] <= d["estimacion_2026"]["alta"]
    c = _leer(DATOS / "estado" / "choques.json")
    assert {"autopartes", "ropa_madera", "remesas", "becerros"} <= set(c)
    assert c["remesas"]["ultimo"]["Nacional"] > 0
    i = _leer(DATOS / "estado" / "internos.json")
    assert i["finanzas"]["cruce"] <= i["finanzas"]["anio"]
    for e in (d, c, i):
        assert e["corte"]
