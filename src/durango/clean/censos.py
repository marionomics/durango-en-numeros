"""Tabla limpia de los Censos Económicos 2019 y 2024 (INEGI): Durango, sus municipios y el país.

Entrada: data/raw/censos/*.zip (`make censos`). Los dos censos vienen homologados a SCIAN 2023.
Salida: data/processed/censos_economicos.csv, una fila por censo, área y actividad, con la suma de estratos.
- censo: 2019 o 2024. Los datos se refieren al año anterior (2018 y 2023).
- area: Nacional, Durango o el municipio; cvegeo: "00", "10" o la clave de 5 dígitos.
- nivel: total, sector, subsector o rama. Los municipios llegan a subsector; el estado y el país, a rama.
- codigo (SCIAN) y actividad.
- ue, personal_ocupado, personal_remunerado, y en millones de pesos corrientes: remuneraciones, produccion_bruta,
  valor_agregado, formacion_capital y activos_fijos.
Las celdas que INEGI oculta por confidencialidad quedan vacías: no son cero.
"""

from __future__ import annotations

import zipfile

import pandas as pd

from durango.config import PROCESSED, RAW

VARIABLES = {"UE": "ue", "H001A": "personal_ocupado", "H010A": "personal_remunerado", "J000A": "remuneraciones",
             "A111A": "produccion_bruta", "A131A": "valor_agregado", "A221A": "formacion_capital",
             "Q000A": "activos_fijos"}


def _nivel(codigo: str) -> str | None:
    if codigo == "TOTAL DE SECTOR":
        return "total"
    if codigo in {"31-33", "48-49"} or len(codigo) == 2:
        return "sector"
    return {3: "subsector", 4: "rama"}.get(len(codigo))


def leer(ambito: str, censo: int) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    z = zipfile.ZipFile(RAW / "censos" / f"conjunto_de_datos_ce_{ambito}_{censo}_csv.zip")
    d = pd.read_csv(z.open(f"conjunto_de_datos/tr_ce_{ambito}_{censo}.csv"), dtype=str)
    act = pd.read_csv(z.open("catalogos/tc_codigo_actividad.csv"), dtype=str)
    mun = pd.read_csv(z.open("catalogos/tc_entidad_municipio.csv"), dtype=str)
    return d, act, mun


def main() -> None:
    partes = []
    for censo in (2019, 2024):
        for ambito in ("nac", "dgo"):
            d, act, mun = leer(ambito, censo)
            d = d[d["ID_ESTRATO"].isna()].copy()
            d["CODIGO"] = d["CODIGO"].str.strip()
            d["nivel"] = d["CODIGO"].map(_nivel)
            d = d[d["nivel"].notna()]
            if ambito == "dgo":
                d = d[d["E04"].isna() | d["nivel"].isin(["total", "sector", "subsector"])]
                d["cvegeo"] = "10" + d["E04"].fillna("")
            else:
                d["cvegeo"] = "00"
            out = d[["cvegeo", "nivel", "CODIGO"]].rename(columns={"CODIGO": "codigo"})
            for k, v in VARIABLES.items():
                out[v] = pd.to_numeric(d[k], errors="coerce")
            out.insert(0, "censo", censo)
            partes.append(out)
    t = pd.concat(partes, ignore_index=True)
    nombres = {"00": "Nacional", "10": "Durango"} | dict(zip(mun["CVEGEO"], mun["NOM_MUN"]))
    t.insert(2, "area", t["cvegeo"].map(nombres))
    col = [c for c in act.columns if "DESC" in c.upper() or "NOMBRE" in c.upper()][0]
    act_nom = dict(zip(act.iloc[:, 0].str.strip(), act[col].str.strip())) | {"TOTAL DE SECTOR": "Total"}
    t.insert(5, "actividad", t["codigo"].map(act_nom))
    assert t["area"].notna().all(), "municipio sin nombre"
    assert t.duplicated(["censo", "cvegeo", "codigo"]).sum() == 0, "filas repetidas"
    # Los municipios no deben sumar más que el estado (personal ocupado total).
    tot = t[t["nivel"] == "total"].set_index(["censo", "cvegeo"])["personal_ocupado"]
    for c in (2019, 2024):
        m = tot.loc[c].drop(["00", "10"]).sum()
        assert m <= tot.loc[(c, "10")] * 1.0001, f"{c}: municipios {m} > estado"
    t.to_csv(PROCESSED / "censos_economicos.csv", index=False)
    print(f"[clean] censos_economicos.csv: {len(t):,} filas, {t['cvegeo'].nunique()} áreas")


if __name__ == "__main__":
    main()
