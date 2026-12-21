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

from durango.config import PROCESSED, ROOT, region_de

DESTINO = ROOT / "web" / "static" / "datos"
MIN_PUESTOS = 50

# Cifra titular de la portada: fila de cifras_clave.csv. Mario confirma la final (debe abrir también el PDF).
CIFRA_PORTADA = "2025: Durango -2.0%, país +0.6%"
TEXTO_PORTADA = "Se contrajo la economía de Durango en 2025, mientras la del país creció 0.6%."
FUENTE_PORTADA = "INEGI, Producto Interno Bruto por Entidad Federativa"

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


CENSOS = {
    "perdió empleo": "Perdió personal ocupado entre 2018 y 2023 (Censos Económicos).",
    "valor agregado real −20% o más": "Su valor agregado real cayó 20% o más entre 2018 y 2023 (Censos Económicos).",
    "concentrado en un sector": "Más de 60% del personal ocupado se concentra en un solo sector (Censos Económicos).",
}
OTRAS = {
    "empleo formal debajo de su tendencia": "El empleo formal está por debajo de su tendencia.",
    "menos de 5% de ingresos propios": "Menos de 5% de sus ingresos son propios.",
    "CONAPO proyecta que pierde población": "El CONAPO proyecta que pierde población.",
}


def alertas_formales(texto) -> list[str]:
    """Convierte la columna `alertas` de fichas_municipales.csv en oraciones formales para la web."""
    if not isinstance(texto, str) or not texto:
        return []
    salida = []
    for a in texto.split("; "):
        if a.startswith("censos: "):
            salida += [CENSOS[m] for m in a.removeprefix("censos: ").split(", ")]
        elif a.startswith("remesas "):
            caida = a.removeprefix("remesas ").split("%")[0].lstrip("−-")
            salida.append(f"Las remesas cayeron {caida}% en el último año.")
        else:
            salida.append(OTRAS[a])
    return salida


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
             "corte": r[corte] if corte in r.index else corte}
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


def exportar() -> None:
    f = pd.read_csv(PROCESSED / "fichas_municipales.csv", dtype={"cvegeo": str})
    f["slug"] = f["municipio"].map(slug)
    f["region"] = f["cvegeo"].map(region_de)
    comp = pd.read_csv(PROCESSED / "comparables_municipios.csv", dtype={"cvegeo": str, "comparable_cvegeo": str})
    mat = pd.read_csv(PROCESSED / "oportunidades_municipio.csv", dtype={"cvegeo": str, "codigo": str})
    estado = _valores_estado(f)
    series = _series_imss()
    corte = f"IMSS {f['corte_imss'].iloc[0]}; remesas {f['corte_remesas'].iloc[0]}; Censos 2023"
    por_clave = f.set_index("cvegeo")

    if DESTINO.exists():
        shutil.rmtree(DESTINO)

    _escribir(DESTINO / "municipios.json", {"corte": corte, "municipios": [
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
        alertas = alertas_formales(r["alertas"])
        _escribir(DESTINO / "municipio" / f"{r['slug']}.json", {
            "cvegeo": r["cvegeo"], "slug": r["slug"], "nombre": r["municipio"], "region": r["region"],
            "poblacion": int(r["poblacion_2025"]), "indicadores": _indicadores(r, estado),
            "comparables": comparables, "serie_imss": serie, "alertas": alertas,
            "nota_serie": NOTA_SERIE if pd.notna(r.get("crec_imss_anual_sin_agro_pct")) else None,
            "sector_principal": r["censo_sector_principal"], "matriz": matriz, "corte": corte})

    op = pd.read_csv(PROCESSED / "oportunidades_subsector.csv", dtype={"codigo": str})
    _escribir(DESTINO / "estado" / "oportunidades.json", {
        "corte": "Censos Económicos 2019 y 2024 (2018–2023)",
        "conteo": op["cuadrante"].value_counts().to_dict(),
        "puntos": [{"codigo": p.codigo, "actividad": p.actividad, "empleo": p.po_2023, "cl": p.cl,
                    "ventaja_pp": p.ventaja_pp, "cuadrante": p.cuadrante} for p in op.itertuples()]})

    cc = pd.read_csv(PROCESSED / "cifras_clave.csv")
    fila = cc[cc["cifra"] == CIFRA_PORTADA].iloc[0]
    _escribir(DESTINO / "portada.json", {
        "cifra": f"{fila['valor']:+.1f}%".replace("-", "−"), "texto": TEXTO_PORTADA,
        "fuente": FUENTE_PORTADA, "corte": str(fila["corte"])})

    shutil.copy(PROCESSED / "durango_municipios.topo.json", DESTINO / "mapa.topo.json")
    print(f"[web] {len(list(DESTINO.rglob('*.json')))} archivos en {DESTINO.relative_to(ROOT)}")


if __name__ == "__main__":
    exportar()
