"""Matriz de oportunidades por municipio: el mismo método de la matriz estatal, con el estado en lugar del país.

- `cl` = participación de la actividad en el empleo del municipio entre su participación en el estado (>1 = el
  municipio está especializado).
- `ventaja_pp` = crecimiento del empleo de la actividad en el municipio menos el del estado en la misma actividad.
- Cuadrantes: motor (cl > 1 y ventaja > 0), en_riesgo (cl > 1 y ventaja <= 0), emergente (cl <= 1 y ventaja > 0),
  rezagado (cl <= 1 y ventaja <= 0).

Fuentes, en este orden:
1. Censos Económicos (2018–2023): subsectores con personal ocupado publicado en ambos censos y 100 o más en 2023.
   Se usa si el municipio tiene 5 subsectores o más.
2. IMSS (puestos afiliados, `ta_ajustada`): promedio de los últimos 12 meses contra los 12 anteriores, ramas con 20
   puestos o más en promedio en el periodo reciente. Se usa si hay 3 ramas o más.
Municipios sin ninguna de las dos no tienen filas.

Entrada: censos_economicos.csv, imss_ramas_mensual.parquet.
Salida: data/processed/oportunidades_municipio.csv.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED

MIN_PO_CENSOS = 100
MIN_SUB_CENSOS = 5
MIN_TA_IMSS = 20
MIN_RAMAS_IMSS = 3
MESES = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sep.", "oct.", "nov.", "dic."]
COLUMNAS = ["cvegeo", "fuente", "codigo", "actividad", "empleo", "cl", "crec_mun_pct", "crec_estado_pct",
            "ventaja_pp", "cuadrante", "periodo"]


def cuadrante(cl: float, ventaja_pp: float) -> str:
    if cl > 1:
        return "motor" if ventaja_pp > 0 else "en_riesgo"
    return "emergente" if ventaja_pp > 0 else "rezagado"


def _armar(d: pd.DataFrame, fuente: str, periodo: str) -> pd.DataFrame:
    """`d` con cvegeo, codigo, actividad, mun_0, mun_1, est_0, est_1, tot_mun_1, tot_est_1."""
    d = d.copy()
    d["empleo"] = d["mun_1"]
    d["cl"] = (d["mun_1"] / d["tot_mun_1"]) / (d["est_1"] / d["tot_est_1"])
    d["crec_mun_pct"] = (d["mun_1"] / d["mun_0"] - 1) * 100
    d["crec_estado_pct"] = (d["est_1"] / d["est_0"] - 1) * 100
    d["ventaja_pp"] = d["crec_mun_pct"] - d["crec_estado_pct"]
    d["cuadrante"] = [cuadrante(c, v) for c, v in zip(d["cl"], d["ventaja_pp"])]
    d["fuente"] = fuente
    d["periodo"] = periodo
    return d[COLUMNAS]


def matriz_censos(t: pd.DataFrame) -> pd.DataFrame:
    s = t[t["nivel"] == "subsector"]
    p = s.pivot_table(index=["cvegeo", "codigo", "actividad"], columns="censo", values="personal_ocupado")
    p = p.dropna().reset_index()
    est = p[p["cvegeo"] == "10"].set_index("codigo")
    mun = p[p["cvegeo"].str.len() == 5]
    tot = t[t["nivel"] == "total"].pivot_table(index="cvegeo", columns="censo", values="personal_ocupado")
    suma = s.pivot_table(index="cvegeo", columns="censo", values="personal_ocupado", aggfunc="sum")
    tot = tot.combine_first(suma) if len(tot) else suma
    d = pd.DataFrame({
        "cvegeo": mun["cvegeo"], "codigo": mun["codigo"], "actividad": mun["actividad"],
        "mun_0": mun[2019], "mun_1": mun[2024],
        "est_0": mun["codigo"].map(est[2019]), "est_1": mun["codigo"].map(est[2024]),
        "tot_mun_1": mun["cvegeo"].map(tot[2024]), "tot_est_1": tot.loc["10", 2024],
    }).dropna()
    d = d[d["mun_1"] >= MIN_PO_CENSOS]
    n = d.groupby("cvegeo")["codigo"].transform("size")
    d = d[n >= MIN_SUB_CENSOS]
    if d.empty:
        return pd.DataFrame(columns=COLUMNAS)
    return _armar(d, "censos", "2018–2023")


def _periodo(ini: pd.Timestamp, fin: pd.Timestamp) -> str:
    return f"{MESES[ini.month - 1]} {ini.year}–{MESES[fin.month - 1]} {fin.year}"


def matriz_imss(r: pd.DataFrame) -> pd.DataFrame:
    fechas = sorted(r["fecha"].unique())
    reciente, previo = fechas[-12:], fechas[-24:-12]
    nombres = r.drop_duplicates("rama").set_index("rama")["rama_nombre"]

    def prom(f):
        return r[r["fecha"].isin(f)].groupby(["cvegeo", "rama"])["ta_ajustada"].sum() / 12

    p1, p0 = prom(reciente), prom(previo)
    d = pd.DataFrame({"mun_1": p1, "mun_0": p0}).dropna().reset_index()
    est1, est0 = p1.groupby("rama").sum(), p0.groupby("rama").sum()
    d["est_1"], d["est_0"] = d["rama"].map(est1), d["rama"].map(est0)
    d["tot_mun_1"] = d["cvegeo"].map(p1.groupby("cvegeo").sum())
    d["tot_est_1"] = p1.sum()
    d = d[(d["mun_1"] >= MIN_TA_IMSS) & (d["mun_0"] > 0)]
    d = d[d.groupby("cvegeo")["rama"].transform("size") >= MIN_RAMAS_IMSS]
    d["codigo"], d["actividad"] = d["rama"], d["rama"].map(nombres)
    if d.empty:
        return pd.DataFrame(columns=COLUMNAS)
    ini_r, fin_r = pd.Timestamp(reciente[0]), pd.Timestamp(reciente[-1])
    ini_p, fin_p = pd.Timestamp(previo[0]), pd.Timestamp(previo[-1])
    periodo = f"{_periodo(ini_r, fin_r)} contra {_periodo(ini_p, fin_p)}"
    return _armar(d, "imss", periodo)


def matriz_municipal() -> pd.DataFrame:
    t = pd.read_csv(PROCESSED / "censos_economicos.csv", dtype={"cvegeo": str, "codigo": str})
    r = pd.read_parquet(PROCESSED / "imss_ramas_mensual.parquet")
    c = matriz_censos(t)
    i = matriz_imss(r)
    i = i[~i["cvegeo"].isin(c["cvegeo"])]
    return pd.concat([c, i], ignore_index=True)


def main() -> None:
    m = matriz_municipal()
    m.to_csv(PROCESSED / "oportunidades_municipio.csv", index=False)
    n = m.groupby("fuente")["cvegeo"].nunique()
    print(f"oportunidades_municipio.csv: censos {n.get('censos', 0)}, imss {n.get('imss', 0)}, "
          f"sin dato {39 - m['cvegeo'].nunique()} municipios")


if __name__ == "__main__":
    main()
