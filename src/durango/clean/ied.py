"""Tablas de inversión extranjera directa (IED) por entidad, Secretaría de Economía.

Entrada: data/raw/se_ied/flujos_ef_{ac,or}.xlsx (make se_ied).
Salidas en data/processed/:
- ied_entidad_tipo.csv: 32 entidades y el total nacional, por tipo de inversión, trimestral.
  Serie `actualizada` (AC, 2006 en adelante) y `original` (OR, publicada al cierre de cada
  trimestre, 2018 en adelante).
- ied_entidad_sector.csv: Durango y estados gemelos, por actividad SCIAN (2 y 3 dígitos),
  serie actualizada, cifra anual (cuarto trimestre) y acumulado del año en curso.
- ied_entidad_origen.csv: mismos estados, por país de origen, igual que la anterior.

Las cifras de la SE son flujos acumulados desde enero (el dato del 2T = ene-jun). El flujo
del trimestre se obtiene restando el acumulado anterior del mismo año. "C" = confidencial
(art. 31 de la Ley de Inversión Extranjera): queda vacío y `confidencial` = True.
La IED no se publica por municipio.
"""

from __future__ import annotations

import re

import pandas as pd

from durango.config import PROCESSED, RAW

DIR = RAW / "se_ied"
HOJA_TIPO = "EF por Tipo de Inversión"
HOJA_ORIGEN = "EF por Origen"
HOJA_SECTOR = "EF por Actividad Económica"
TIPOS = {"Nuevas inversiones": "nuevas", "Reinversión de utilidades": "reinversion",
         "Cuentas entre compañías": "cuentas_entre_companias"}
NACIONAL = "Total general"
# Gemelos del plan (herramienta 3) y Coahuila por la Laguna.
FOCO = ["Durango", "Zacatecas", "San Luis Potosí", "Aguascalientes", "Chihuahua", "Coahuila de Zaragoza"]
SCIAN = re.compile(r"^(\d{2}-\d{2}|\d{2,6})\s+(.+)$")  # "31-33 Industrias manufactureras"


def _hoja(libro: str, hoja: str) -> pd.DataFrame:
    """Lee una hoja y la pasa a formato largo: etiqueta, anio, trimestre, acumulado_mdd."""
    crudo = pd.read_excel(DIR / f"flujos_ef_{libro}.xlsx", sheet_name=hoja, header=None, dtype=object)
    anios = crudo.iloc[2, 1:].astype(str).str.extract(r"^(\d{4})")[0].ffill().astype(int)
    trims = pd.to_numeric(crudo.iloc[3, 1:]).astype(int)
    cuerpo = crudo.iloc[4:].copy()
    cuerpo = cuerpo[cuerpo[0].notna()]
    fin = cuerpo[0].astype(str).str.startswith("Fuente:").idxmax()
    cuerpo = cuerpo.loc[: fin - 1]
    cuerpo.columns = ["etiqueta"] + list(zip(anios, trims))
    cuerpo["etiqueta"] = cuerpo["etiqueta"].astype(str).str.strip()
    cuerpo["orden"] = range(len(cuerpo))
    largo = cuerpo.melt(id_vars=["etiqueta", "orden"], var_name="periodo", value_name="valor")
    largo["anio"] = largo["periodo"].str[0]
    largo["trimestre"] = largo["periodo"].str[1]
    largo["confidencial"] = largo["valor"].astype(str).str.strip().eq("C")
    largo["acumulado_mdd"] = pd.to_numeric(largo["valor"].where(~largo["confidencial"]), errors="coerce")
    return largo.drop(columns=["periodo", "valor"])


def _entidades() -> list[str]:
    """Nombres de entidad tal como los escribe la SE: la fila previa a 'Nuevas inversiones'."""
    t = pd.read_excel(DIR / "flujos_ef_ac.xlsx", sheet_name=HOJA_TIPO, header=None, usecols=[0])[0]
    t = t.astype(str).str.strip()
    ents = [t[i - 1] for i in t.index[t.eq("Nuevas inversiones")] if t[i - 1] != NACIONAL]
    if len(ents) != 32:
        raise ValueError(f"Esperaba 32 entidades y encontré {len(ents)}")
    return ents


def _asigna_entidad(largo: pd.DataFrame, entidades: list[str]) -> pd.DataFrame:
    """Cada fila hereda la última entidad (o total nacional) que apareció arriba."""
    cab = largo["etiqueta"].isin(entidades + [NACIONAL])
    orden = largo[["orden", "etiqueta"]].drop_duplicates().sort_values("orden")
    ent = orden["etiqueta"].where(orden["etiqueta"].isin(entidades + [NACIONAL])).ffill()
    largo = largo.merge(pd.DataFrame({"orden": orden["orden"], "entidad": ent}), on="orden")
    largo["es_total"] = cab
    largo["entidad"] = largo["entidad"].replace({NACIONAL: "Nacional"})
    return largo


def _flujo_trimestral(d: pd.DataFrame, llaves: list[str]) -> pd.Series:
    d = d.sort_values(llaves + ["anio", "trimestre"])
    previo = d.groupby(llaves + ["anio"])["acumulado_mdd"].shift()
    return (d["acumulado_mdd"] - previo.where(d["trimestre"] > 1, 0)).reindex(d.index)


def tipo(entidades: list[str]) -> pd.DataFrame:
    partes = []
    for libro, serie in [("ac", "actualizada"), ("or", "original")]:
        d = _asigna_entidad(_hoja(libro, HOJA_TIPO), entidades)
        d["tipo"] = d["etiqueta"].map(TIPOS).where(~d["es_total"], "total")
        if d["tipo"].isna().any():
            raise ValueError(f"Filas sin tipo en {libro}: {d.loc[d['tipo'].isna(), 'etiqueta'].unique()}")
        d["serie"] = serie
        d = d[d["acumulado_mdd"].notna() | d["confidencial"]]  # años sin publicar en OR
        d["flujo_trim_mdd"] = _flujo_trimestral(d, ["serie", "entidad", "tipo"])
        partes.append(d)
    cols = ["serie", "entidad", "tipo", "anio", "trimestre", "acumulado_mdd", "flujo_trim_mdd", "confidencial"]
    return pd.concat(partes)[cols].sort_values(cols[:5]).reset_index(drop=True)


def _anual(d: pd.DataFrame) -> pd.DataFrame:
    """Cuarto trimestre de cada año y, para el año en curso, el último acumulado."""
    ultimo = d.groupby("anio")["trimestre"].transform("max")
    d = d[d["trimestre"] == ultimo].copy()
    d["anio_completo"] = d["trimestre"] == 4
    return d


def sector(entidades: list[str]) -> pd.DataFrame:
    d = _anual(_asigna_entidad(_hoja("ac", HOJA_SECTOR), entidades))
    d = d[d["entidad"].isin(FOCO)]
    tot = d[d["es_total"]].assign(scian="total", nivel=0, actividad="Total")
    d = d[~d["es_total"]]
    m = d["etiqueta"].str.extract(SCIAN)
    d = d.assign(scian=m[0], actividad=m[1], nivel=m[0].str.replace(r"-\d+", "", regex=True).str.len())
    d = pd.concat([tot, d[d["nivel"].isin([2, 3])]])
    cols = ["entidad", "nivel", "scian", "actividad", "anio", "trimestre", "anio_completo",
            "acumulado_mdd", "confidencial"]
    return d[cols].sort_values(["entidad", "anio", "scian"]).reset_index(drop=True)


def origen(entidades: list[str]) -> pd.DataFrame:
    d = _anual(_asigna_entidad(_hoja("ac", HOJA_ORIGEN), entidades))
    d = d[d["entidad"].isin(FOCO)]
    d["pais"] = d["etiqueta"].where(~d["es_total"], "Total")
    # Se quitan los países que nunca registran IED en el estado.
    activos = d.groupby(["entidad", "pais"])["acumulado_mdd"].transform(lambda s: (s.fillna(0) != 0).any())
    d = d[activos | d.groupby(["entidad", "pais"])["confidencial"].transform("any")]
    cols = ["entidad", "pais", "anio", "trimestre", "anio_completo", "acumulado_mdd", "confidencial"]
    return d[cols].sort_values(["entidad", "anio", "pais"]).reset_index(drop=True)


def _control(t: pd.DataFrame) -> None:
    """Los tres tipos suman el total (cuando no hay confidenciales) y las entidades suman el nacional."""
    a = t[t["serie"] == "actualizada"]
    piv = a.pivot_table(index=["entidad", "anio", "trimestre"], columns="tipo", values="acumulado_mdd")
    conf = a[a["confidencial"]].set_index(["entidad", "anio", "trimestre"]).index.unique()
    piv = piv.drop(index=conf, errors="ignore")
    dif = (piv[list(TIPOS.values())].sum(axis=1, min_count=3) - piv["total"]).abs().max()
    if dif > 0.01:
        raise ValueError(f"Los tipos no suman el total (dif. máx. {dif:.3f} mdd)")
    tot = a[a["tipo"] == "total"].pivot_table(index=["anio", "trimestre"], columns="entidad",
                                               values="acumulado_mdd")
    dif = (tot.drop(columns="Nacional").sum(axis=1) - tot["Nacional"]).abs().max()
    if dif > 0.5:
        raise ValueError(f"Las entidades no suman el nacional (dif. máx. {dif:.3f} mdd)")


def main() -> None:
    entidades = _entidades()
    t = tipo(entidades)
    _control(t)
    s = sector(entidades)
    o = origen(entidades)
    t.to_csv(PROCESSED / "ied_entidad_tipo.csv", index=False)
    s.to_csv(PROCESSED / "ied_entidad_sector.csv", index=False)
    o.to_csv(PROCESSED / "ied_entidad_origen.csv", index=False)

    for serie, g in t.groupby("serie"):
        anio, trim = max(zip(g["anio"], g["trimestre"]))
        print(f"[clean] ied_entidad_tipo.csv ({serie}): {len(g)} filas, "
              f"{g['anio'].min()}-1T a {anio}-{trim}T")
    print(f"[clean] ied_entidad_sector.csv: {len(s)} filas; ied_entidad_origen.csv: {len(o)} filas")
    dgo = t[(t["entidad"] == "Durango") & (t["serie"] == "actualizada") & (t["trimestre"] == 4)
            & (t["anio"] >= 2018)]
    print(dgo.pivot(index="anio", columns="tipo", values="acumulado_mdd").round(1).to_string())


if __name__ == "__main__":
    main()
