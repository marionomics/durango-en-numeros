"""Limpia la EFIPEM de INEGI: finanzas de los 32 estados y de los municipios de Durango.

Salidas en data/processed/:
- finanzas_estatal.csv: todas las entidades, tema y capítulo (y los conceptos que usan los
  indicadores), desde DESDE. Sirve para comparar a Durango con el resto.
- finanzas_municipal_durango.csv: municipios de Durango, tema, capítulo y concepto.
- finanzas_indicadores.csv: indicadores por gobierno y año (estados y municipios de Durango).

Montos en pesos corrientes. Ingresos propios = impuestos + derechos + productos +
aprovechamientos (+ contribuciones de mejoras en municipios). Los ingresos sin
financiamiento excluyen empréstitos y la disponibilidad inicial, que no son ingreso.
"""

from __future__ import annotations

import zipfile

import pandas as pd

from durango.config import CVE_ENT_INEGI, PROCESSED, RAW

DESDE = 2010
NIVELES = {"Tema", "Capítulo", "Concepto"}
PROPIOS = ["Impuestos", "Contribuciones de mejoras", "Derechos", "Productos", "Aprovechamientos"]


def _leer(nombre: str, filtro_ent: str | None) -> pd.DataFrame:
    z = zipfile.ZipFile(RAW / "efipem" / f"efipem_{nombre}.zip")
    partes = []
    for n in sorted(z.namelist()):
        if "conjunto_de_datos" not in n or not n.endswith(".csv"):
            continue
        anio = int(n.rsplit("_", 1)[-1][:4])
        if anio < DESDE:
            continue
        d = pd.read_csv(z.open(n), dtype=str, encoding="utf-8")
        d.columns = [c.lower() for c in d.columns]
        if filtro_ent:
            d = d[d["cve_ent"] == filtro_ent]
        partes.append(d[d["categoria"].isin(NIVELES)])
    d = pd.concat(partes, ignore_index=True)
    d["descripcion_categoria"] = d["descripcion_categoria"].str.replace("\xa0", " ").str.strip()
    d["anio"] = d["anio"].astype(int)
    d["valor"] = pd.to_numeric(d["valor"], errors="coerce")
    return d


def _indicadores(d: pd.DataFrame, llave: str) -> pd.DataFrame:
    cap = (d[d["categoria"].isin(["Tema", "Capítulo"])]
           .pivot_table(index=[llave, "anio"], columns=["tema", "descripcion_categoria"],
                        values="valor", aggfunc="sum").fillna(0))
    con = (d[d["categoria"] == "Concepto"]
           .pivot_table(index=[llave, "anio"], columns=["tema", "descripcion_categoria"],
                        values="valor", aggfunc="sum").fillna(0))

    def g(t, nombre, fuente=cap):
        return fuente[(t, nombre)] if (t, nombre) in fuente.columns else 0.0

    r = pd.DataFrame(index=cap.index)
    r["ingresos_total"] = g("Ingresos", "Total de ingresos")
    r["financiamiento"] = g("Ingresos", "Financiamiento")
    r["disponibilidad_inicial"] = g("Ingresos", "Disponibilidad inicial")
    r["ingresos_sin_financiamiento"] = r["ingresos_total"] - r["financiamiento"] - r["disponibilidad_inicial"]
    r["ingresos_propios"] = sum(g("Ingresos", c) for c in PROPIOS)
    r["participaciones"] = g("Ingresos", "Participaciones federales")
    r["aportaciones"] = g("Ingresos", "Aportaciones federales")
    r["empréstitos"] = g("Ingresos", "Empréstitos", con)
    r["egresos_total"] = g("Egresos", "Total de egresos")
    r["servicios_personales"] = g("Egresos", "Servicios personales")
    r["inversion_publica"] = g("Egresos", "Inversión pública")
    r["deuda_publica"] = g("Egresos", "Deuda pública")
    r["amortizacion"] = g("Egresos", "Amortización de la deuda pública", con)
    r["intereses"] = g("Egresos", "Intereses de la deuda pública", con)
    r["pct_propios"] = r["ingresos_propios"] / r["ingresos_sin_financiamiento"] * 100
    r["pct_federal"] = (r["participaciones"] + r["aportaciones"]) / r["ingresos_sin_financiamiento"] * 100
    r["pct_inversion"] = r["inversion_publica"] / r["egresos_total"] * 100
    r["pct_intereses"] = r["intereses"] / r["egresos_total"] * 100
    return r.round(2).reset_index()


def main() -> None:
    est = _leer("estatal", None)
    mun = _leer("municipal", CVE_ENT_INEGI)
    cols = ["anio", "cvegeo", "tema", "categoria", "descripcion_categoria", "valor", "estatus"]
    est[cols].to_csv(PROCESSED / "finanzas_estatal.csv", index=False)
    mun[cols].to_csv(PROCESSED / "finanzas_municipal_durango.csv", index=False)

    ind_est = _indicadores(est, "cvegeo").assign(ambito="estatal")
    ind_mun = _indicadores(mun, "cvegeo").assign(ambito="municipal")
    ind = pd.concat([ind_est, ind_mun], ignore_index=True)
    ind = ind[["ambito"] + [c for c in ind.columns if c != "ambito"]]
    ind.to_csv(PROCESSED / "finanzas_indicadores.csv", index=False)
    dgo = ind_est[ind_est["cvegeo"] == CVE_ENT_INEGI].iloc[-1]
    print(f"[clean] finanzas: {est['anio'].min()}–{est['anio'].max()}, {mun['cvegeo'].nunique()} municipios; "
          f"Durango {int(dgo['anio'])}: propios {dgo['pct_propios']:.1f}%, federal {dgo['pct_federal']:.1f}%")


if __name__ == "__main__":
    main()
