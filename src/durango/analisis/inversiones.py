"""Empleos anunciados en el tracker contra puestos nuevos del IMSS, por municipio (Eje 2).

Compara los empleos prometidos (suma de los proyectos del tracker que dieron cifra, por
municipio) con el cambio de puestos afiliados en industrias de transformación
(sector_economico_1 = 3) desde el mes anterior al anuncio de los 28 proyectos
(agosto de 2025) hasta el último mes del IMSS. Casi todos los proyectos con cifra son
manufactura (autopartes, semiconductores, química).

No es una prueba de causalidad: los empleos prometidos son proyecciones a varios años y
el cambio del IMSS mezcla altas y bajas de todas las empresas del sector. Sirve para
dimensionar: cuánto de lo anunciado ya se ve en el registro.

Salida: data/processed/inversiones_vs_imss.csv
"""

from __future__ import annotations

import pandas as pd

from durango.config import PROCESSED

BASE = "2025-08-31"  # mes previo al anuncio de los 28 proyectos (2025-09-10)
MANUFACTURA = "3"
EMPLEOS_28 = 16_373  # cifra oficial del 2025-09-10 (ver data/README.md)


def main() -> None:
    tr = pd.read_csv(PROCESSED / "tracker_inversiones.csv")
    prom = (tr.dropna(subset=["empleos_prometidos"])
              .groupby("municipio")
              .agg(proyectos_con_cifra=("empresa_proyecto", "count"),
                   empleos_prometidos=("empleos_prometidos", "sum"),
                   proyectos=("empresa_proyecto", lambda s: "; ".join(s))))

    d = pd.read_parquet(PROCESSED / "imss_durango_mensual.parquet",
                        columns=["fecha", "cvegeo", "sector_economico_1", "ta"])
    ultimo = d["fecha"].max()
    eq = pd.read_csv(PROCESSED / "equivalencias_municipios.csv", dtype=str).set_index("cvegeo")["municipio"]
    man = (d[d["sector_economico_1"] == MANUFACTURA]
           .pivot_table(index="cvegeo", columns="fecha", values="ta", aggfunc="sum")
           [[pd.Timestamp(BASE), ultimo]])
    man.index = man.index.map(eq)
    man.columns = ["manufactura_base", "manufactura_ultimo"]
    man["cambio_manufactura"] = man["manufactura_ultimo"] - man["manufactura_base"]

    t = prom.join(man, how="left")
    estado = pd.DataFrame([{
        "municipio": "Estado (28 proyectos, cifra oficial)",
        "proyectos_con_cifra": None,
        "empleos_prometidos": EMPLEOS_28,
        "proyectos": "",
        "manufactura_base": man["manufactura_base"].sum(),
        "manufactura_ultimo": man["manufactura_ultimo"].sum(),
        "cambio_manufactura": man["manufactura_ultimo"].sum() - man["manufactura_base"].sum(),
    }]).set_index("municipio")
    t = pd.concat([estado, t.sort_values("empleos_prometidos", ascending=False)])
    t["base"], t["corte"] = BASE[:7], f"{ultimo:%Y-%m}"
    destino = PROCESSED / "inversiones_vs_imss.csv"
    t.reset_index(names="municipio").to_csv(destino, index=False)
    print(f"[analisis] {destino.name}: {len(t)} filas; estado {EMPLEOS_28:,} prometidos vs "
          f"{int(estado['cambio_manufactura'].iloc[0]):+,} en manufactura ({BASE[:7]} a {ultimo:%Y-%m})")


if __name__ == "__main__":
    main()
