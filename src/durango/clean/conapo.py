"""Población a mitad de año de CONAPO (reconstrucción 1990–2019 y proyecciones 2020–2040).

Fuente: datos.gob.mx, conjunto "proyecciones-de-poblacion", recurso "Población a mitad de año
por municipio y grupos quinquenales de edad" (pobproy_quinq1.csv). La descarga automática da 403:
el archivo se baja a mano desde el navegador a data/raw/conapo/.

Salidas:
- data/processed/poblacion_municipal_durango.csv: cvegeo, municipio, anio, sexo (Total, Hombres,
  Mujeres), pob_total y 18 grupos quinquenales (pob_00_04 … pob_85_mas).
- data/processed/poblacion_entidad.csv: entidad (32 más "Nacional"), anio, pob_total.
"""

from __future__ import annotations

import pandas as pd

from durango.config import CVE_ENT_INEGI, PROCESSED, RAW

ARCHIVO = RAW / "conapo" / "pobproy_quinq1.csv"
SEXOS = {"HOMBRES": "Hombres", "MUJERES": "Mujeres"}


def _grupos(columnas: list[str]) -> dict[str, str]:
    """POB_010_014 -> pob_10_14, POB_85_mm -> pob_85_mas."""
    ren = {}
    for c in columnas:
        if not c.startswith("POB_") or c == "POB_TOTAL":
            continue
        partes = c.split("_")[1:]
        if partes[1] == "mm":
            ren[c] = f"pob_{int(partes[0]):02d}_mas"
        else:
            ren[c] = f"pob_{int(partes[0]):02d}_{int(partes[1]):02d}"
    return ren


def main() -> None:
    d = pd.read_csv(ARCHIVO)
    if set(d["SEXO"].unique()) != set(SEXOS):
        raise ValueError(f"Valores de SEXO inesperados: {d['SEXO'].unique()}")
    grupos = _grupos(list(d.columns))
    if len(grupos) != 18:
        raise ValueError(f"Se esperaban 18 grupos de edad y hay {len(grupos)}")
    edad = list(grupos.values())
    d = d.rename(columns={**grupos, "POB_TOTAL": "pob_total", "ANO": "anio"})
    if (d[edad].sum(axis=1) != d["pob_total"]).any():
        raise ValueError("Los grupos de edad no suman pob_total")
    d["sexo"] = d["SEXO"].map(SEXOS)
    d["cvegeo"] = d["CLAVE"].astype(str).str.zfill(5)

    # Municipios de Durango, con fila de ambos sexos.
    dgo = d[d["CLAVE_ENT"] == int(CVE_ENT_INEGI)].rename(columns={"NOM_MUN": "municipio"})
    cols = ["cvegeo", "municipio", "anio", "sexo", "pob_total", *edad]
    dgo = dgo[cols]
    total = (dgo.groupby(["cvegeo", "municipio", "anio"], as_index=False)[["pob_total", *edad]].sum()
             .assign(sexo="Total"))
    dgo = pd.concat([total[cols], dgo]).sort_values(["cvegeo", "anio", "sexo"])
    if dgo["cvegeo"].nunique() != 39:
        raise ValueError(f"Durango debería tener 39 municipios y tiene {dgo['cvegeo'].nunique()}")

    # Entidades (suma de sus municipios) y nacional.
    ent = d.groupby(["NOM_ENT", "anio"], as_index=False)["pob_total"].sum().rename(
        columns={"NOM_ENT": "entidad"})
    nac = ent.groupby("anio", as_index=False)["pob_total"].sum().assign(entidad="Nacional")
    ent = pd.concat([ent, nac[ent.columns]]).sort_values(["entidad", "anio"])

    dgo.to_csv(PROCESSED / "poblacion_municipal_durango.csv", index=False)
    ent.to_csv(PROCESSED / "poblacion_entidad.csv", index=False)
    p25 = total[total["anio"] == 2025]["pob_total"].sum()
    print(f"[clean] poblacion_municipal_durango.csv: {len(dgo):,} filas, {dgo['anio'].min()}–"
          f"{dgo['anio'].max()}; Durango 2025 = {p25:,}. poblacion_entidad.csv: {len(ent):,} filas")


if __name__ == "__main__":
    main()
