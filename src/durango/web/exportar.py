"""Exporta los datos de la web a web/static/datos/ (`make web-datos`).

La web no calcula indicadores: solo lee estos JSON. Se generan a propósito y se versionan (edición congelada); la
construcción de la web nunca llama a este módulo. Todo archivo lleva `corte`. Los valores faltantes salen como
`null`, nunca como NaN.
"""

from __future__ import annotations

import json
import math
import shutil
import unicodedata
from pathlib import Path

import pandas as pd

from durango.analisis.oportunidades import MIN_PO
from durango.config import PROCESSED, ROOT, region_de
from durango.web import ejes

DESTINO = ROOT / "web" / "static" / "datos"
MIN_PUESTOS = 50

# Cifra titular de la portada (decisión de Mario, 21 dic. 2026): estimación del PIB 2026, escenario plano, de
# pib_estimacion_2026.csv. Debe ser también la cifra que abra el PDF.
ESCENARIO_PORTADA = "plano"
FUENTE_PORTADA = ("Estimación propia con el Indicador Trimestral de la Actividad Económica Estatal (ITAEE) y el PIB "
                  "trimestral del INEGI")

NOTA_ALTA = "Sin el alta agrícola de noviembre de 2026, un registro único que no refleja la tendencia."
NOTA_SERIE = ("El salto de noviembre de 2026 corresponde a un alta agrícola única; sin ella, el cambio anual del "
              "empleo formal es el que se reporta en el texto.")
NOTA_ESTADO = "El total estatal excluye el alta agrícola de noviembre de 2026 en Gómez Palacio."

INDICADORES = [
    # clave, etiqueta, unidad, fuente, corte (columna de fichas o texto fijo)
    ("crec_imss_anual_pct", "Empleo formal, cambio anual", "%", "IMSS, puestos de trabajo afiliados", "corte_imss"),
    ("puestos_imss_por_100_15a64", "Puestos formales por cada 100 personas de 15 a 64 años", "puestos",
     "IMSS y CONAPO", "corte_imss"),
    ("salario_pct_estatal", "Salario diario como % del estatal", "%", "IMSS, salario de cotización", "corte_imss"),
    ("crec_pob_2020_2025_pct", "Cambio de la población, 2020–2025", "%", "CONAPO, proyecciones de población",
     "2025"),
    ("remesas_usd_por_habitante", "Remesas por habitante", "dólares",
     "Banxico, remesas por municipio (últimos cuatro trimestres)", "corte_remesas"),
    ("censo_va_por_ocupado_miles", "Valor agregado por persona ocupada", "miles de pesos",
     "INEGI, Censos Económicos 2024", "2023"),
]


def slug(nombre: str) -> str:
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().lower()
    return "-".join(s.split())


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
TRIMESTRES = ["primer", "segundo", "tercer", "cuarto"]


def corte_texto(corte) -> str:
    """'2026-11' → 'noviembre de 2026'; '2026Q3' → 'tercer trimestre de 2026'; cualquier otro, sin cambio."""
    c = str(corte)
    if len(c) == 7 and c[4] == "-":
        return f"{MESES[int(c[5:]) - 1]} de {c[:4]}"
    if len(c) == 6 and c[4] in "QT":
        return f"{TRIMESTRES[int(c[5]) - 1]} trimestre de {c[:4]}"
    return c


CENSOS = {
    "perdió empleo": "Perdió personal ocupado entre 2018 y 2023 (INEGI, Censos Económicos).",
    "valor agregado real −20% o más":
        "Su valor agregado real cayó 20% o más entre 2018 y 2023 (INEGI, Censos Económicos).",
    "concentrado en un sector":
        "Más de 60% del personal ocupado se concentra en un solo sector (INEGI, Censos Económicos).",
}
OTRAS = {
    "empleo formal debajo de su tendencia": "El empleo formal está por debajo de su tendencia (IMSS, {imss}).",
    "menos de 5% de ingresos propios":
        "Menos de 5% de sus ingresos son propios (INEGI, finanzas públicas municipales, {finanzas}).",
    "CONAPO proyecta que pierde población": "El CONAPO proyecta que pierde población (CONAPO, proyecciones de población).",
}


def alertas_formales(texto, cortes: dict[str, str]) -> list[str]:
    """Convierte la columna `alertas` de fichas_municipales.csv en oraciones formales con su fuente y corte.

    `cortes` trae los textos de corte `imss`, `remesas` y `finanzas`.
    """
    if not isinstance(texto, str) or not texto:
        return []
    salida = []
    for a in texto.split("; "):
        if a.startswith("censos: "):
            salida += [CENSOS[m] for m in a.removeprefix("censos: ").split(", ")]
        elif a.startswith("remesas "):
            caida = a.removeprefix("remesas ").split("%")[0].lstrip("−-")
            salida.append(f"Las remesas cayeron {caida}% en el último año (Banxico, {cortes['remesas']}).")
        else:
            salida.append(OTRAS[a].format(**cortes))
    return salida


def conteo_cuadrantes(cuadrantes: pd.Series) -> dict[str, int]:
    """Subsectores por cuadrante, con los cuatro cuadrantes aunque alguno quede vacío."""
    orden = ["motor", "en_riesgo", "emergente", "rezagado"]
    return {k: int(v) for k, v in cuadrantes.value_counts().reindex(orden, fill_value=0).items()}


def _portada() -> dict:
    e = pd.read_csv(PROCESSED / "pib_estimacion_2026.csv").set_index(["area", "escenario"])
    dgo = e.loc[("Durango", ESCENARIO_PORTADA)]
    pais = round(e.loc[("Nacional", ESCENARIO_PORTADA), "crec_2026"], 1)
    d = round(dgo["crec_2026"], 1)
    baja, alta = e.loc[("Durango", "baja"), "crec_2026"], e.loc[("Durango", "tendencia"), "crec_2026"]
    verbo = "crecería" if d >= 0 else "se contraería"
    fmt = lambda v: f"{v:+.1f}%".replace("-", "−")  # noqa: E731
    return {
        "etiqueta": "Estimación para 2026",
        "cifra": fmt(d),
        "texto": f"La economía de Durango {verbo} {abs(d):.1f}% en 2026, frente a {pais:.1f}% del país.",
        "valor_pais": pais,
        "nota": (f"Estimación con supuestos, no pronóstico: los trimestres que faltan repiten el último observado. "
                 f"Con otros supuestos, el rango va de {fmt(baja)} a {fmt(alta)}."),
        "fuente": FUENTE_PORTADA,
        "corte": (f"Durango, {corte_texto(dgo['ultimo_trimestre'])}; país, "
                  f"{corte_texto(e.loc[('Nacional', ESCENARIO_PORTADA), 'ultimo_trimestre'])}"),
    }


def _limpio(x):
    """Convierte NaN, numpy y Timestamps en tipos de JSON."""
    if isinstance(x, dict):
        return {k: _limpio(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_limpio(v) for v in x]
    if hasattr(x, "item"):
        x = x.item()
    if isinstance(x, float):
        return None if math.isnan(x) or math.isinf(x) else round(x, 4)
    return x


def _escribir(ruta: Path, datos: dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(_limpio(datos), ensure_ascii=False, allow_nan=False, separators=(",", ":")))


def _valores_estado(f: pd.DataFrame) -> dict[str, float]:
    est = pd.read_csv(PROCESSED / "empleo_tendencia_estado.csv").set_index("grupo")
    t = pd.read_csv(PROCESSED / "censos_economicos.csv", dtype={"cvegeo": str})
    tot = t[(t["cvegeo"] == "10") & (t["nivel"] == "total") & (t["censo"] == 2024)].iloc[0]
    pob_2020 = f["poblacion_2025"] / (1 + f["crec_pob_2020_2025_pct"] / 100)
    return {
        # Sin el alta agrícola de nov. 2026 en Gómez Palacio: es un evento único, no tendencia.
        "crec_imss_anual_pct": est.loc["total_sin_agro_gomez", "crec_anual_pct"],
        "puestos_imss_por_100_15a64": f["puestos_imss"].sum() / f["pob_15_64_2025"].sum() * 100,
        "salario_pct_estatal": 100.0,
        "crec_pob_2020_2025_pct": (f["poblacion_2025"].sum() / pob_2020.sum() - 1) * 100,
        "remesas_usd_por_habitante": f["remesas_mdd_4t"].sum() * 1e6 / f["poblacion_2025"].sum(),
        "censo_va_por_ocupado_miles": tot["valor_agregado"] / tot["personal_ocupado"] * 1000,
    }


def _indicadores(r: pd.Series, estado: dict | None) -> list[dict]:
    salida = []
    for clave, etiqueta, unidad, fuente, corte in INDICADORES:
        valor = r[clave]
        nota = None
        if clave == "crec_imss_anual_pct":
            if not r["puestos_imss"] >= MIN_PUESTOS:
                valor = None
            elif pd.notna(r.get("crec_imss_anual_sin_agro_pct")):
                valor = r["crec_imss_anual_sin_agro_pct"]
                nota = NOTA_ALTA
        d = {"clave": clave, "etiqueta": etiqueta, "valor": valor, "unidad": unidad, "fuente": fuente,
             "corte": corte_texto(r[corte] if corte in r.index else corte)}
        if clave == "crec_imss_anual_pct":
            d["nota"] = nota if nota else NOTA_ESTADO
        if estado is not None:
            d["valor_estado"] = estado[clave]
        salida.append(d)
    return salida


def _series_imss() -> dict[str, list[dict]]:
    im = pd.read_parquet(PROCESSED / "imss_durango_mensual.parquet")
    g = im.groupby(["cvegeo", "fecha"])["ta"].sum().reset_index()
    return {c: [{"fecha": f.strftime("%Y-%m"), "puestos": int(v)} for f, v in zip(d["fecha"], d["ta"])]
            for c, d in g.groupby("cvegeo")}


def exportar(destino: Path = DESTINO) -> None:
    f = pd.read_csv(PROCESSED / "fichas_municipales.csv", dtype={"cvegeo": str})
    f["slug"] = f["municipio"].map(slug)
    f["region"] = f["cvegeo"].map(region_de)
    comp = pd.read_csv(PROCESSED / "comparables_municipios.csv", dtype={"cvegeo": str, "comparable_cvegeo": str})
    mat = pd.read_csv(PROCESSED / "oportunidades_municipio.csv", dtype={"cvegeo": str, "codigo": str})
    estado = _valores_estado(f)
    series = _series_imss()
    c_imss, c_rem = corte_texto(f["corte_imss"].iloc[0]), corte_texto(f["corte_remesas"].iloc[0])
    corte = f"IMSS, {c_imss}; remesas, {c_rem}; Censos Económicos, 2023"
    por_clave = f.set_index("cvegeo")

    if destino.exists():
        shutil.rmtree(destino)

    _escribir(destino / "municipios.json", {"corte": corte, "municipios": [
        {"cvegeo": r.cvegeo, "slug": r.slug, "nombre": r.municipio, "region": r.region,
         "poblacion": int(r.poblacion_2025)} for r in f.itertuples()]})

    for _, r in f.iterrows():
        comparables = []
        for c in comp[comp["cvegeo"] == r["cvegeo"]].sort_values("orden")["comparable_cvegeo"]:
            o = por_clave.loc[c]
            comparables.append({"cvegeo": c, "slug": o["slug"], "nombre": o["municipio"], "region": o["region"],
                                "indicadores": _indicadores(o, None)})
        m = mat[mat["cvegeo"] == r["cvegeo"]]
        matriz = None
        if len(m):
            matriz = {"fuente": m["fuente"].iloc[0], "periodo": m["periodo"].iloc[0], "puntos": [
                {"codigo": p.codigo, "actividad": p.actividad, "empleo": p.empleo, "cl": p.cl,
                 "ventaja_pp": p.ventaja_pp, "cuadrante": p.cuadrante} for p in m.itertuples()]}
        serie = series.get(r["cvegeo"], []) if r["puestos_imss"] >= MIN_PUESTOS else []
        fin = r["finanzas_anio"]
        alertas = alertas_formales(r["alertas"], {"imss": c_imss, "remesas": c_rem,
                                                  "finanzas": str(int(fin)) if pd.notna(fin) else "último año"})
        _escribir(destino / "municipio" / f"{r['slug']}.json", {
            "cvegeo": r["cvegeo"], "slug": r["slug"], "nombre": r["municipio"], "region": r["region"],
            "poblacion": int(r["poblacion_2025"]), "indicadores": _indicadores(r, estado),
            "comparables": comparables, "serie_imss": serie, "alertas": alertas,
            "nota_serie": NOTA_SERIE if pd.notna(r.get("crec_imss_anual_sin_agro_pct")) else None,
            "sector_principal": r["censo_sector_principal"], "matriz": matriz, "corte": corte})

    op = pd.read_csv(PROCESSED / "oportunidades_subsector.csv", dtype={"codigo": str})
    _escribir(destino / "estado" / "oportunidades.json", {
        "corte": "Censos Económicos 2019 y 2024 (2018–2023)",
        "conteo": conteo_cuadrantes(op["cuadrante"]),
        "min_po": MIN_PO,
        "puntos": [{"codigo": p.codigo, "actividad": p.actividad, "empleo": p.po_2023, "cl": p.cl,
                    "ventaja_pp": p.ventaja_pp, "cuadrante": p.cuadrante} for p in op.itertuples()]})

    _escribir(destino / "portada.json", _portada())
    _escribir(destino / "estado" / "desempeno.json", ejes.desempeno())
    _escribir(destino / "estado" / "choques.json", ejes.choques())
    _escribir(destino / "estado" / "internos.json", ejes.internos())
    _escribir(destino / "estado" / "precios.json", ejes.precios())

    shutil.copy(PROCESSED / "durango_municipios.topo.json", destino / "mapa.topo.json")
    print(f"[web] {len(list(destino.rglob('*.json')))} archivos en {destino}")


if __name__ == "__main__":
    exportar()
