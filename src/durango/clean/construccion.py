"""Valor de la producción de las empresas constructoras (ENEC, INEGI): Durango y el país.

Entrada: data/raw/enec/enec_mensual_csv.zip (`make enec`) y el INPC de data/processed/contexto_mensual.csv.

Salida: data/processed/construccion_enec_mensual.csv con mes, area (Durango, Nacional), variable, valor_mdp
(millones de pesos corrientes) y valor_mdp_real (millones de pesos de la 2a. quincena de jul. 2018, deflactado
con el INPC general). Variables: total, por tipo de obra (edificacion, agua_riego_saneamiento,
electricidad_telecom, transporte_urbanizacion, petroleo_petroquimica, otras) y por sector contratante (publico,
privado). Más personal_ocupado (personas; sin valor real).

Cuidados: la ENEC cubre empresas constructoras formales, no la autoconstrucción. El valor se asigna a la
entidad donde se ejecuta la obra. Cifras definitivas hasta dic. 2025, revisadas ene–jul 2026 y preliminares después.
"""

from __future__ import annotations

import zipfile

import pandas as pd

from durango.config import PROCESSED, RAW

VARIABLES = {
    "O110A": "total", "O110A_1": "edificacion", "O110A_2": "agua_riego_saneamiento",
    "O110A_3": "electricidad_telecom", "O110A_4": "transporte_urbanizacion",
    "O110A_5": "petroleo_petroquimica", "O110A_6": "otras", "O110B_1": "publico", "O110B_2": "privado",
    "H001A": "personal_ocupado",
}
AREAS = {"10": "Durango", "00": "Nacional"}


def main() -> None:
    with zipfile.ZipFile(RAW / "enec" / "enec_mensual_csv.zip") as z:
        nombre = next(n for n in z.namelist() if n.endswith("enec_absoluto_entidad_2018_2026.csv")
                      or ("absoluto_entidad" in n and n.startswith("conjunto")))
        with z.open(nombre) as f:
            d = pd.read_csv(f, dtype=str, encoding="latin-1")
    d.columns = [c.strip() for c in d.columns]
    d = d.apply(lambda s: s.str.strip())
    d = d[(d["CODIGO_ACTIVIDAD"] == "23") & d["CVE_ENT"].isin(AREAS)]
    d["mes"] = d["ANIO"] + "-" + d["MES"].str.zfill(2) + "-01"
    t = d.melt(id_vars=["mes", "CVE_ENT"], value_vars=list(VARIABLES), var_name="var", value_name="v")
    t["area"] = t["CVE_ENT"].map(AREAS)
    t["variable"] = t["var"].map(VARIABLES)
    t["v"] = pd.to_numeric(t["v"], errors="raise")
    monetaria = t["variable"] != "personal_ocupado"
    t["valor_mdp"] = t["v"].where(~monetaria, t["v"] / 1000)  # miles de pesos -> millones

    inpc = pd.read_csv(PROCESSED / "contexto_mensual.csv").query("serie == 'inpc'").set_index("mes")["valor"]
    falta = set(t["mes"]) - set(inpc.index)
    if falta:
        raise SystemExit(f"Falta el INPC de {sorted(falta)}; corre make contexto")
    t["valor_mdp_real"] = (t["valor_mdp"] / t["mes"].map(inpc) * 100).where(monetaria).round(2)
    t["valor_mdp"] = t["valor_mdp"].round(2)

    # Control: las partes suman el total (tipo de obra y sector contratante).
    p = t.pivot_table(index=["mes", "area"], columns="variable", values="valor_mdp")
    tipos = ["edificacion", "agua_riego_saneamiento", "electricidad_telecom", "transporte_urbanizacion",
             "petroleo_petroquimica", "otras"]
    for partes in (tipos, ["publico", "privado"]):
        dif = (p[partes].sum(axis=1) - p["total"]).abs().max()
        if dif > 1:
            raise SystemExit(f"Las partes {partes} no suman el total (diferencia {dif:.1f} mdp)")

    t = t[["mes", "area", "variable", "valor_mdp", "valor_mdp_real"]].sort_values(["area", "variable", "mes"])
    t.to_csv(PROCESSED / "construccion_enec_mensual.csv", index=False)
    print(f"[clean] construccion_enec_mensual.csv: {len(t)} filas, {t['mes'].min()} a {t['mes'].max()}")


if __name__ == "__main__":
    main()
