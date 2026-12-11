"""Fichas municipales: una fila por municipio con los indicadores de todos los ejes del reporte.

Entradas (todas en data/processed/): poblacion_municipal_durango, imss_durango_mensual, empleo_tendencia_municipio,
censos_municipios, remesas_municipio, finanzas_indicadores, sequia_municipal y ganaderia_municipal.
Salida: data/processed/fichas_municipales.csv. Los nombres de columna dicen unidad y corte. `alertas` junta en texto
los motivos para vigilar el municipio; `n_alertas` los cuenta.

Notas:
- Población: proyección de CONAPO para 2025 y cambio 2020–2025.
- Empleo formal: puestos de trabajo afiliados al IMSS del último mes. En Gómez Palacio el crecimiento anual se
  reporta también sin la agricultura, por el salto de noviembre de 2026 (ver analisis/empleo.py).
- Salario: salario diario promedio de los puestos asegurados del último mes, en pesos, y como % del estatal.
- Remesas: últimos cuatro trimestres contra los cuatro anteriores (Banxico).
- Sequía: meses con sequía (D1 a D4) en los últimos 24 meses del Monitor de Sequía. Es contexto, no alerta: la sequía
  de 2024–2025 tocó a casi todos los municipios y al último corte ninguno está en sequía.
- Alertas de remesas solo si el municipio recibe 1 mdd o más al año (con montos chicos, el porcentaje es ruido).
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED

EDADES_TRABAJO = [f"pob_{a:02d}_{a + 4:02d}" for a in range(15, 65, 5)]


def _poblacion() -> pd.DataFrame:
    p = pd.read_csv(PROCESSED / "poblacion_municipal_durango.csv", dtype={"cvegeo": str})
    p = p[p["sexo"] == "Total"]
    p["pob_15_64"] = p[EDADES_TRABAJO].sum(axis=1)
    p["pob_65_mas"] = p[["pob_65_69", "pob_70_74", "pob_75_79", "pob_80_84", "pob_85_mas"]].sum(axis=1)
    a = p[p["anio"] == 2025].set_index("cvegeo")
    b = p[p["anio"] == 2020].set_index("cvegeo")
    return pd.DataFrame({"municipio": a["municipio"], "poblacion_2025": a["pob_total"],
                         "crec_pob_2020_2025_pct": (a["pob_total"] / b["pob_total"] - 1) * 100,
                         "pct_65_mas_2025": a["pob_65_mas"] / a["pob_total"] * 100,
                         "pob_15_64_2025": a["pob_15_64"]})


def _imss() -> pd.DataFrame:
    d = pd.read_parquet(PROCESSED / "imss_durango_mensual.parquet")
    u = d[d["fecha"] == d["fecha"].max()]
    g = u.groupby("cvegeo")[["ta", "masa_sal_ta", "ta_sal"]].sum()
    estatal = g["masa_sal_ta"].sum() / g["ta_sal"].sum()
    o = pd.DataFrame({"salario_diario_imss": g["masa_sal_ta"] / g["ta_sal"]})
    o["salario_pct_estatal"] = o["salario_diario_imss"] / estatal * 100
    t = pd.read_csv(PROCESSED / "empleo_tendencia_municipio.csv", dtype={"cvegeo": str}).set_index("cvegeo")
    for c, n in [("ta_2026_11", "puestos_imss"), ("crec_anual_pct", "crec_imss_anual_pct"),
                 ("tendencia_pct", "tendencia_imss_pct"), ("vigilar", "vigilar_imss")]:
        o[n] = t[c]
    if "10007-sa" in t.index:
        o.loc["10007", "crec_imss_anual_sin_agro_pct"] = t.loc["10007-sa", "crec_anual_pct"]
    o.attrs["mes"] = d["fecha"].max().strftime("%Y-%m")
    return o


def _censos() -> pd.DataFrame:
    m = pd.read_csv(PROCESSED / "censos_municipios.csv", dtype={"cvegeo": str}).set_index("cvegeo")
    return m[["ue_2023", "po_2023", "cambio_po_pct", "cambio_va_pct", "va_por_ocupado_miles",
              "remuneracion_media_miles", "sector_principal", "peso_sector_principal", "vigilar", "motivo"]].rename(
        columns={"ue_2023": "censo_unidades_2023", "po_2023": "censo_ocupados_2023",
                 "cambio_po_pct": "censo_cambio_ocupados_pct", "cambio_va_pct": "censo_cambio_va_real_pct",
                 "va_por_ocupado_miles": "censo_va_por_ocupado_miles",
                 "remuneracion_media_miles": "censo_remuneracion_media_miles",
                 "sector_principal": "censo_sector_principal", "peso_sector_principal": "censo_peso_sector_pct",
                 "vigilar": "vigilar_censos", "motivo": "motivo_censos"})


def _remesas() -> pd.DataFrame:
    r = pd.read_csv(PROCESSED / "remesas_municipio.csv", dtype={"cvegeo": str})
    tr = sorted(r["trimestre"].unique())
    ult, ant = tr[-4:], tr[-8:-4]
    a = r[r["trimestre"].isin(ult)].groupby("cvegeo")["mdd"].sum()
    b = r[r["trimestre"].isin(ant)].groupby("cvegeo")["mdd"].sum()
    o = pd.DataFrame({"remesas_mdd_4t": a, "remesas_cambio_pct": (a / b - 1) * 100})
    o.attrs["corte"] = tr[-1]
    return o


def _finanzas() -> pd.DataFrame:
    f = pd.read_csv(PROCESSED / "finanzas_indicadores.csv", dtype={"cvegeo": str})
    f = f[f["ambito"] == "municipal"]
    f = f.sort_values("anio").groupby("cvegeo").tail(1).set_index("cvegeo")
    return f[["anio", "pct_propios", "pct_inversion"]].rename(
        columns={"anio": "finanzas_anio", "pct_propios": "ingresos_propios_pct", "pct_inversion": "inversion_publica_pct"})


def _sequia() -> pd.DataFrame:
    s = pd.read_csv(PROCESSED / "sequia_municipal.csv", dtype={"cvegeo": str}, parse_dates=["fecha"])
    u = s["fecha"].max()
    v = s[s["fecha"] > u - pd.DateOffset(months=24)]
    o = v.assign(seca=v["nivel"] >= 2).groupby("cvegeo")["seca"].sum().to_frame("meses_sequia_24m")
    o["sequia_actual"] = s[s["fecha"] == u].set_index("cvegeo")["categoria"]
    return o


def _ganaderia() -> pd.DataFrame:
    g = pd.read_csv(PROCESSED / "ganaderia_municipal.csv", dtype={"cvegeo": str})
    g = g[g["anio"] == g["anio"].max()]
    v = g.groupby("cvegeo")["valor_miles_mxn"].sum()
    return pd.DataFrame({"ganaderia_valor_mdp": v / 1000, "ganaderia_pct_estatal": v / v.sum() * 100})


def _alertas(r: pd.Series) -> list[str]:
    a = []
    if r.get("vigilar_imss") is True or r.get("vigilar_imss") == "True":
        a.append("empleo formal debajo de su tendencia")
    if r.get("vigilar_censos") is True or r.get("vigilar_censos") == "True":
        a.append("censos: " + str(r["motivo_censos"]).replace("; ", ", "))
    if pd.notna(r.get("remesas_cambio_pct")) and r["remesas_cambio_pct"] < -10 and r["remesas_mdd_4t"] >= 1:
        a.append(f"remesas {r['remesas_cambio_pct']:.0f}% en un año".replace("-", "−"))
    if pd.notna(r.get("ingresos_propios_pct")) and r["ingresos_propios_pct"] < 5:
        a.append("menos de 5% de ingresos propios")
    if pd.notna(r.get("crec_pob_2020_2025_pct")) and r["crec_pob_2020_2025_pct"] < 0:
        a.append("CONAPO proyecta que pierde población")
    return a


def main() -> None:
    im, rm = _imss(), _remesas()
    f = _poblacion().join([im, _censos(), rm, _finanzas(), _sequia(), _ganaderia()], how="left")
    f["puestos_imss_por_100_15a64"] = f["puestos_imss"] / f["pob_15_64_2025"] * 100
    f["remesas_usd_por_habitante"] = f["remesas_mdd_4t"] * 1e6 / f["poblacion_2025"]
    al = f.apply(_alertas, axis=1)
    f["alertas"], f["n_alertas"] = al.str.join("; "), al.str.len()
    f["corte_imss"], f["corte_remesas"] = im.attrs["mes"], rm.attrs["corte"]
    f = f.reset_index().rename(columns={"index": "cvegeo"}).sort_values("poblacion_2025", ascending=False)
    assert len(f) == 39, f"se esperaban 39 municipios, hay {len(f)}"
    f.round(2).to_csv(PROCESSED / "fichas_municipales.csv", index=False)
    top = f.sort_values("n_alertas", ascending=False).head(5)
    print(f"[analisis] fichas_municipales.csv: 39 municipios; más alertas: "
          + ", ".join(f"{r.municipio} ({r.n_alertas})" for r in top.itertuples()))


if __name__ == "__main__":
    main()
