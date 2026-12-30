"""Poder adquisitivo: salarios contra inflación, para el estado y los 39 municipios.

- Salario promedio: salario diario de los puestos asegurados en el IMSS (masa salarial / puestos con salario),
  último mes del IMSS contra el mismo mes del año anterior. Se excluye la agricultura de Gómez Palacio por el
  salto de noviembre de 2026 (ver data/README.md, imss_durango_mensual.parquet).
- Salario real: el cambio nominal se descuenta con la inflación anual del mismo mes de la ciudad de Durango;
  para Gómez Palacio y Lerdo (zona metropolitana de La Laguna) se usa la de Torreón, Coah. El INEGI no publica
  índices para otras ciudades del estado, así que es una aproximación para los municipios fuera de la capital.
- Salario mínimo general: CONASAMI, resolución publicada en el DOF el 21 dic. 2026.

Salidas: data/processed/precios_salarios.csv y data/processed/precios_salarios_municipio.csv.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED

# CONASAMI (gob.mx/conasami, "Incremento a los Salarios Mínimos para 2027"; DOF 21 dic. 2026).
SALARIO_MINIMO = {2026: 315.04, 2027: 348.12}
# Ingreso mensual equivalente al salario mínimo general de 2027, según la misma resolución de la CONASAMI.
SALARIO_MINIMO_MENSUAL_2027 = 10588.65
GOMEZ = "10007"
LAGUNA = {"10007", "10012"}  # Gómez Palacio y Lerdo
MIN_PUESTOS = 1000


def _salarios(imss: pd.DataFrame) -> pd.DataFrame:
    u = imss[imss["sector_economico_1"] != "sin_empleo"]
    u = u[~((u["cvegeo"] == GOMEZ) & (u["sector_economico_1"] == "0"))]
    return u.groupby(["fecha", "cvegeo"])[["ta_sal", "masa_sal_ta"]].sum().reset_index()


def main() -> None:
    imss = pd.read_parquet(PROCESSED / "imss_durango_mensual.parquet")
    infl = pd.read_csv(PROCESSED / "precios_inflacion_ciudades.csv")
    muni = pd.read_csv(PROCESSED / "poblacion_municipal_durango.csv", dtype=str)
    nombres = muni.drop_duplicates("cvegeo").set_index("cvegeo")
    col_nombre = next(c for c in ["municipio", "nombre", "nom_mun"] if c in nombres.columns)

    s = _salarios(imss)
    fin = s["fecha"].max()
    ini = fin - pd.DateOffset(years=1)
    ini = s.loc[s["fecha"] <= ini, "fecha"].max()
    mes_inpc = f"{fin:%Y-%m}"
    m = infl[(infl["periodicidad"] == "mensual") & (infl["periodo"] == mes_inpc)].set_index("ciudad")["var_anual_pct"]
    if m.empty:
        # El tabulado del INEGI solo trae el último mes; si el IMSS va más adelantado, hay que esperar al INPC.
        raise SystemExit(f"[precios] falta la inflación de {mes_inpc}: el último mes del IMSS y del INPC no coinciden")

    def tabla(g: pd.DataFrame) -> pd.DataFrame:
        a = g[g["fecha"] == ini].set_index("cvegeo")
        b = g[g["fecha"] == fin].set_index("cvegeo")
        o = pd.DataFrame({
            "puestos_con_salario": b["ta_sal"],
            "salario_diario_ini": a["masa_sal_ta"] / a["ta_sal"],
            "salario_diario_fin": b["masa_sal_ta"] / b["ta_sal"],
        })
        o["var_nominal_pct"] = (o["salario_diario_fin"] / o["salario_diario_ini"] - 1) * 100
        return o

    mun = tabla(s)
    mun["ciudad_inpc"] = ["Torreón, Coah." if c in LAGUNA else "Durango, Dgo." for c in mun.index]
    mun["inflacion_anual_pct"] = mun["ciudad_inpc"].map(m)
    mun["var_real_pct"] = ((1 + mun["var_nominal_pct"] / 100) / (1 + mun["inflacion_anual_pct"] / 100) - 1) * 100
    mun["vigilar"] = (mun["puestos_con_salario"] >= MIN_PUESTOS) & (mun["var_real_pct"] < 0)
    mun.insert(0, "municipio", nombres[col_nombre].reindex(mun.index))
    mun = mun.reset_index().round(2).sort_values("var_real_pct")
    mun.insert(1, "fecha_ini", ini.date())
    mun.insert(2, "fecha_fin", fin.date())

    est = tabla(s.assign(cvegeo="10").groupby(["fecha", "cvegeo"])[["ta_sal", "masa_sal_ta"]].sum().reset_index())
    est = est.iloc[0]
    infl_dgo = m["Durango, Dgo."]
    filas = [
        {"concepto": "Salario diario promedio IMSS (estado)", "fecha_ini": ini.date(), "fecha_fin": fin.date(),
         "valor_ini": est["salario_diario_ini"], "valor_fin": est["salario_diario_fin"],
         "var_nominal_pct": est["var_nominal_pct"], "inflacion_ref_pct": infl_dgo,
         "var_real_pct": ((1 + est["var_nominal_pct"] / 100) / (1 + infl_dgo / 100) - 1) * 100},
        {"concepto": "Salario mínimo general diario", "fecha_ini": "2026-01-01", "fecha_fin": "2027-01-01",
         "valor_ini": SALARIO_MINIMO[2026], "valor_fin": SALARIO_MINIMO[2027],
         "var_nominal_pct": (SALARIO_MINIMO[2027] / SALARIO_MINIMO[2026] - 1) * 100,
         "inflacion_ref_pct": None, "var_real_pct": None},
        {"concepto": "Salario mínimo general mensual", "fecha_ini": None, "fecha_fin": "2027-01-01",
         "valor_ini": None, "valor_fin": SALARIO_MINIMO_MENSUAL_2027, "var_nominal_pct": None,
         "inflacion_ref_pct": None, "var_real_pct": None},
    ]
    pd.DataFrame(filas).round(2).to_csv(PROCESSED / "precios_salarios.csv", index=False)
    mun.to_csv(PROCESSED / "precios_salarios_municipio.csv", index=False)
    print(f"[precios] salarios {ini:%Y-%m} → {fin:%Y-%m}: estado {est['var_nominal_pct']:.1f}% nominal; "
          f"{int(mun['vigilar'].sum())} municipios a vigilar")


if __name__ == "__main__":
    main()
