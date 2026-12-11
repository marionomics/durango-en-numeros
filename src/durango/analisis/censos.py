"""Lectura de los Censos Económicos 2019 y 2024: Durango contra el país y sus 39 municipios.

Entrada: censos_economicos.csv (`make clean`) y el INPC de contexto_mensual.csv para deflactar.
Salidas en data/processed/:
- censos_resumen.csv: indicadores de Durango y del país en 2018 y 2023 (año de referencia) con cambio real.
  El nacional se calcula también sin extracción de petróleo y gas (SCIAN 211), que Durango no tiene.
- censos_sectores.csv: por sector SCIAN, peso, cambio real del valor agregado y del personal ocupado, y
  coeficiente de localización (participación en Durango / participación nacional; >1 = especialización).
- censos_municipios.csv: por municipio, personal ocupado, valor agregado real, productividad, remuneración media,
  sector principal y su peso, el peso de lo no publicado por confidencialidad, y la marca `vigilar` con su motivo
  (perdió más de 2% del empleo; valor agregado real −20% o más; un sector pesa más de 60%). Las dos últimas solo con 500 o más
  ocupados: en municipios chicos una sola empresa mueve el total.
Los montos van en millones de pesos de 2023 (INPC promedio anual).
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED

MONTOS = ["remuneraciones", "produccion_bruta", "valor_agregado", "formacion_capital", "activos_fijos"]
CONTEOS = ["ue", "personal_ocupado", "personal_remunerado"]


def deflactor() -> float:
    c = pd.read_csv(PROCESSED / "contexto_mensual.csv")
    i = c[c["serie"] == "inpc"].assign(anio=lambda x: x["mes"].str[:4]).groupby("anio")["valor"].mean()
    return float(i["2023"] / i["2018"])


def _reales(t: pd.DataFrame, d: float) -> pd.DataFrame:
    t = t.copy()
    m = t["censo"] == 2019
    t.loc[m, MONTOS] = t.loc[m, MONTOS] * d
    t["anio"] = t["censo"] - 1
    return t


def _indicadores(r: pd.Series) -> dict:
    return {"unidades": r["ue"], "personal_ocupado": r["personal_ocupado"],
            "valor_agregado_mdp": r["valor_agregado"], "formacion_capital_mdp": r["formacion_capital"],
            "va_por_ocupado_miles": r["valor_agregado"] / r["personal_ocupado"] * 1000,
            "remuneracion_media_miles": r["remuneraciones"] / r["personal_remunerado"] * 1000}


def resumen(t: pd.DataFrame) -> pd.DataFrame:
    filas = []
    tot = t[t["nivel"] == "total"]
    sin211 = t[(t["cvegeo"] == "00") & (t["codigo"] == "211")].set_index("anio")
    for _, r in tot[tot["cvegeo"].isin(["00", "10"])].iterrows():
        filas.append({"area": r["area"], "anio": r["anio"]} | _indicadores(r))
        if r["cvegeo"] == "00":
            s = r.copy()
            for k in CONTEOS + MONTOS:
                s[k] = r[k] - sin211.loc[r["anio"], k]
            filas.append({"area": "Nacional sin petróleo", "anio": r["anio"]} | _indicadores(s))
    out = pd.DataFrame(filas).melt(["area", "anio"], var_name="indicador")
    out = out.pivot_table(index=["area", "indicador"], columns="anio", values="value").reset_index()
    out.columns.name = None
    out = out.rename(columns={2018: "v2018", 2023: "v2023"})
    out["cambio_pct"] = (out["v2023"] / out["v2018"] - 1) * 100
    return out.round(2)


def sectores(t: pd.DataFrame) -> pd.DataFrame:
    s = t[(t["nivel"] == "sector") & t["cvegeo"].isin(["00", "10"])]
    p = s.pivot_table(index=["codigo", "actividad"], columns=["cvegeo", "anio"],
                      values=["valor_agregado", "personal_ocupado"])
    out = pd.DataFrame(index=p.index)
    for v, k in [("valor_agregado", "va"), ("personal_ocupado", "po")]:
        dg, na = p[v]["10"], p[v]["00"]
        out[f"peso_{k}_dgo"] = dg[2023] / dg[2023].sum() * 100
        out[f"cl_{k}"] = (dg[2023] / dg[2023].sum()) / (na[2023] / na[2023].sum())
        out[f"cambio_{k}_dgo"] = (dg[2023] / dg[2018] - 1) * 100
        out[f"cambio_{k}_nac"] = (na[2023] / na[2018] - 1) * 100
    out["va_dgo_2018"], out["va_dgo_2023"] = p["valor_agregado"]["10"][2018], p["valor_agregado"]["10"][2023]
    return out.reset_index().sort_values("peso_va_dgo", ascending=False).round(2)


def municipios(t: pd.DataFrame) -> pd.DataFrame:
    tot = t[(t["nivel"] == "total") & (t["cvegeo"].str.len() == 5)]
    p = tot.pivot_table(index=["cvegeo", "area"], columns="anio",
                        values=["personal_ocupado", "valor_agregado", "remuneraciones", "personal_remunerado", "ue"])
    o = pd.DataFrame(index=p.index)
    o["ue_2023"] = p["ue"][2023]
    o["po_2018"], o["po_2023"] = p["personal_ocupado"][2018], p["personal_ocupado"][2023]
    o["cambio_po_pct"] = (o["po_2023"] / o["po_2018"] - 1) * 100
    o["va_2018"], o["va_2023"] = p["valor_agregado"][2018], p["valor_agregado"][2023]
    o["cambio_va_pct"] = (o["va_2023"] / o["va_2018"] - 1) * 100
    o["va_por_ocupado_miles"] = o["va_2023"] / o["po_2023"] * 1000
    o["remuneracion_media_miles"] = p["remuneraciones"][2023] / p["personal_remunerado"][2023] * 1000
    o["peso_po_estatal"] = o["po_2023"] / o["po_2023"].sum() * 100
    sec = t[(t["nivel"] == "sector") & (t["cvegeo"].str.len() == 5) & (t["anio"] == 2023)].dropna(
        subset=["valor_agregado"])
    sec = sec[sec["valor_agregado"] > 0]
    top = sec.sort_values("valor_agregado").groupby("cvegeo").tail(1).set_index("cvegeo")
    o = o.reset_index().set_index("cvegeo")
    o["sector_principal"] = top["actividad"].str.split(",").str[0].str.slice(0, 40)
    o["peso_sector_principal"] = top["valor_agregado"] / o["va_2023"] * 100
    # Si lo que INEGI oculta por confidencialidad pesa más que el sector publicado más grande, no se sabe cuál es
    # el sector principal (típico en municipios con una o dos minas).
    oculto = o["va_2023"] - sec.groupby("cvegeo")["valor_agregado"].sum()
    o["peso_no_publicado"] = (oculto / o["va_2023"] * 100).clip(lower=0)
    duda = oculto.gt(top["valor_agregado"].reindex(oculto.index).fillna(0))
    o.loc[duda, "sector_principal"] = "no publicado (confidencial)"
    o.loc[duda, "peso_sector_principal"] = float("nan")
    est = o["cambio_po_pct"].median()
    motivos = []
    for _, r in o.iterrows():
        m = []
        if r["cambio_po_pct"] < -2:
            m.append("perdió empleo")
        if r["cambio_va_pct"] < -20 and r["po_2023"] >= 500:
            m.append("valor agregado real −20% o más")
        if r["peso_sector_principal"] > 60 and r["po_2023"] >= 500:
            m.append("concentrado en un sector")
        motivos.append("; ".join(m))
    o["vigilar"] = [bool(m) for m in motivos]
    o["motivo"] = motivos
    o["mediana_cambio_po"] = est
    return o.reset_index().rename(columns={"area": "municipio"}).sort_values("po_2023", ascending=False).round(2)


def main() -> None:
    d = deflactor()
    t = _reales(pd.read_csv(PROCESSED / "censos_economicos.csv", dtype={"cvegeo": str, "codigo": str}), d)
    r, s, m = resumen(t), sectores(t), municipios(t)
    r.to_csv(PROCESSED / "censos_resumen.csv", index=False)
    s.to_csv(PROCESSED / "censos_sectores.csv", index=False)
    m.to_csv(PROCESSED / "censos_municipios.csv", index=False)
    x = r.set_index(["area", "indicador"])
    print(f"[analisis] Censos (deflactor {d:.3f}): VA real Durango {x.loc[('Durango', 'valor_agregado_mdp'), 'cambio_pct']:+.1f}%, "
          f"país sin petróleo {x.loc[('Nacional sin petróleo', 'valor_agregado_mdp'), 'cambio_pct']:+.1f}%; "
          f"{m['vigilar'].sum()} municipios a vigilar")


if __name__ == "__main__":
    main()
