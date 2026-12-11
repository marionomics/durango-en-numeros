"""Revisión de la IED de Durango antes de publicarla: cifra original contra actualizada y vecinos.

Entrada: data/processed/ied_entidad_tipo.csv y ied_entidad_sector.csv (`make se_ied`, `make clean`).
Salida: data/processed/ied_revision_durango.csv con entidad, anio, original_mdd (publicada al cierre del 4T de ese
año), actualizada_mdd (último corte), revision_mdd, mineria_mdd (SCIAN 21, cifra actualizada) y pct_nacional.

Para qué: la SE revisa todas las cifras desde 1999 en cada informe trimestral (síntesis metodológica, apartado 9).
La IED de un año recién cerrado es preliminar; antes de citarla hay que mostrar cuánto se ha movido en el pasado.
Desde 2015 la SE asigna la IED a la entidad según la presencia operativa de la empresa, no según su domicilio.
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED

ENTIDADES = ["Durango", "Zacatecas", "Chihuahua", "Sinaloa", "Sonora", "Coahuila de Zaragoza"]
DESDE = 2018


def main() -> None:
    t = pd.read_csv(PROCESSED / "ied_entidad_tipo.csv")
    t = t[(t["tipo"] == "total") & (t["trimestre"] == 4) & (t["anio"] >= DESDE)]
    p = t.pivot_table(index=["entidad", "anio"], columns="serie", values="acumulado_mdd").reset_index()
    p = p.rename(columns={"original": "original_mdd", "actualizada": "actualizada_mdd"})
    nac = p[p["entidad"] == "Nacional"].set_index("anio")["actualizada_mdd"]
    p["pct_nacional"] = (p["actualizada_mdd"] / p["anio"].map(nac) * 100).round(2)
    p["revision_mdd"] = p["actualizada_mdd"] - p["original_mdd"]
    s = pd.read_csv(PROCESSED / "ied_entidad_sector.csv", dtype={"scian": str})
    s = s[(s["nivel"] == 2) & (s["scian"] == "21") & (s["trimestre"] == 4)]
    p = p.merge(s[["entidad", "anio", "acumulado_mdd"]].rename(columns={"acumulado_mdd": "mineria_mdd"}),
                on=["entidad", "anio"], how="left")
    p = p[p["entidad"].isin(ENTIDADES + ["Nacional"])].round(1)
    p.to_csv(PROCESSED / "ied_revision_durango.csv", index=False)
    d = p[p["entidad"] == "Durango"].set_index("anio")
    u = int(d.index.max())
    print(f"[analisis] IED Durango {u}: original {d.loc[u, 'original_mdd']:.0f}, actualizada "
          f"{d.loc[u, 'actualizada_mdd']:.0f} mdd; revisiones {DESDE}–{u - 1}: "
          f"{d.loc[:u - 1, 'revision_mdd'].min():+.0f} a {d.loc[:u - 1, 'revision_mdd'].max():+.0f} mdd")


if __name__ == "__main__":
    main()
