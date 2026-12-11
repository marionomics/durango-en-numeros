"""Matriz de oportunidades por subsector (Censos Económicos 2019 y 2024) y descomposición del empleo.

Entrada: censos_economicos.csv (`make clean`) e INPC de contexto_mensual.csv.
Salidas en data/processed/:
- oportunidades_subsector.csv: subsectores SCIAN con 1,000 ocupados o más en Durango en 2023. Columnas:
  personal ocupado 2018 y 2023; `cl` (coeficiente de localización del empleo: participación en Durango entre
  participación nacional; >1 = Durango está especializado); crecimiento del empleo en Durango y en el país;
  `ventaja_pp` (diferencia en puntos: >0 = Durango crece más que el país en ese mismo subsector); cambio real del
  valor agregado; `productividad_rel` (valor agregado por ocupado de Durango como % del nacional del subsector);
  `remuneracion_rel` (lo mismo con la remuneración media); `productividad_rel_rama` y `remuneracion_rel_rama`
  (lo mismo, pero rama contra rama: es la medida que se cita) con `cobertura_rama`; `comerciable` (minería, manufactura, autotransporte de
  carga y alojamiento: venden fuera del estado) y `cuadrante`:
    motor: especializado y crece más que el país; en_riesgo: especializado y crece menos;
    emergente: no especializado y crece más; rezagado: no especializado y crece menos.
- censos_shift_share.csv: descomposición del cambio del empleo 2018–2023 de Durango (suma de subsectores) en efecto
  nacional (si cada subsector creciera como el empleo total del país), efecto estructura (por crecer el subsector
  más o menos que el total nacional) y efecto competitivo (por crecer Durango más o menos que el país en el mismo
  subsector). Por sector y total.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from durango.analisis.censos import deflactor
from durango.config import PROCESSED

MIN_PO = 1000
COMERCIABLE_SECTOR = ("21", "31", "32", "33")
COMERCIABLE_EXTRA = {"484", "721"}


def _subsectores() -> tuple[pd.DataFrame, pd.Series]:
    t = pd.read_csv(PROCESSED / "censos_economicos.csv", dtype={"cvegeo": str, "codigo": str})
    s = t[(t["nivel"] == "subsector") & t["cvegeo"].isin(["00", "10"])]
    p = s.pivot_table(index=["codigo", "actividad"], columns=["cvegeo", "censo"],
                      values=["personal_ocupado", "valor_agregado", "remuneraciones", "personal_remunerado"])
    tot = t[t["nivel"] == "total"].set_index(["cvegeo", "censo"])["personal_ocupado"]
    return p, tot


def _relativos_por_rama() -> pd.DataFrame:
    """Productividad y remuneración de Durango contra el país comparando rama con rama (SCIAN 4 dígitos).

    Cada rama de Durango se compara con la misma rama nacional y se pondera por su empleo en Durango. Así no
    se compara, por ejemplo, una planta de autopartes con el promedio que incluye a las ensambladoras de autos.
    `cobertura_rama` = % del empleo del subsector en Durango que está en ramas publicadas.
    """
    t = pd.read_csv(PROCESSED / "censos_economicos.csv", dtype={"cvegeo": str, "codigo": str})
    r = t[(t["censo"] == 2024) & (t["nivel"] == "rama") & t["cvegeo"].isin(["00", "10"])]
    p = r.pivot_table(index="codigo", columns="cvegeo",
                      values=["personal_ocupado", "valor_agregado", "remuneraciones", "personal_remunerado"])
    ok = p[("valor_agregado", "10")].notna() & p[("personal_ocupado", "10")].gt(0)
    p = p[ok]
    x = pd.DataFrame({
        "subsector": p.index.str[:3],
        "po": p[("personal_ocupado", "10")],
        "va": p[("valor_agregado", "10")],
        "va_esperado": p[("personal_ocupado", "10")] * p[("valor_agregado", "00")] / p[("personal_ocupado", "00")],
        "rem": p[("remuneraciones", "10")],
        "rem_esperada": p[("personal_remunerado", "10")] * p[("remuneraciones", "00")]
                        / p[("personal_remunerado", "00")],
    })
    g = x.groupby("subsector")[["po", "va", "va_esperado", "rem", "rem_esperada"]].sum()
    return pd.DataFrame({"productividad_rel_rama": g["va"] / g["va_esperado"] * 100,
                         "remuneracion_rel_rama": g["rem"] / g["rem_esperada"] * 100, "po_ramas": g["po"]})


def matriz(p: pd.DataFrame, tot: pd.Series, d: float) -> pd.DataFrame:
    po, va = p["personal_ocupado"], p["valor_agregado"]
    rem, prem = p["remuneraciones"], p["personal_remunerado"]
    o = pd.DataFrame(index=p.index)
    o["po_2018"], o["po_2023"] = po["10"][2019], po["10"][2024]
    o["cl"] = (po["10"][2024] / tot[("10", 2024)]) / (po["00"][2024] / tot[("00", 2024)])
    o["crec_po_dgo"] = (po["10"][2024] / po["10"][2019] - 1) * 100
    o["crec_po_nac"] = (po["00"][2024] / po["00"][2019] - 1) * 100
    o["ventaja_pp"] = o["crec_po_dgo"] - o["crec_po_nac"]
    o["crec_va_dgo"] = (va["10"][2024] / va["10"][2019] / d - 1) * 100
    o["crec_va_nac"] = (va["00"][2024] / va["00"][2019] / d - 1) * 100
    o["productividad_rel"] = (va["10"][2024] / po["10"][2024]) / (va["00"][2024] / po["00"][2024]) * 100
    o["remuneracion_rel"] = (rem["10"][2024] / prem["10"][2024]) / (rem["00"][2024] / prem["00"][2024]) * 100
    o = o[o["po_2023"] >= MIN_PO].reset_index()
    rr = _relativos_por_rama()
    o = o.join(rr, on="codigo")
    o["cobertura_rama"] = o.pop("po_ramas") / o["po_2023"] * 100
    o["comerciable"] = o["codigo"].str[:2].isin(COMERCIABLE_SECTOR) | o["codigo"].isin(COMERCIABLE_EXTRA)
    esp, gana = o["cl"] >= 1, o["ventaja_pp"] > 0
    o["cuadrante"] = np.select([esp & gana, esp & ~gana, ~esp & gana], ["motor", "en_riesgo", "emergente"],
                               "rezagado")
    return o.sort_values("po_2023", ascending=False).round(2)


def shift_share(p: pd.DataFrame, tot: pd.Series) -> pd.DataFrame:
    po = p["personal_ocupado"].dropna(subset=[("10", 2019), ("10", 2024), ("00", 2019), ("00", 2024)])
    g_tot = tot[("00", 2024)] / tot[("00", 2019)] - 1
    g_nac = po["00"][2024] / po["00"][2019] - 1
    g_dgo = po["10"][2024] / po["10"][2019] - 1
    e0 = po["10"][2019]
    o = pd.DataFrame({"po_2018": e0, "po_2023": po["10"][2024], "efecto_nacional": e0 * g_tot,
                      "efecto_estructura": e0 * (g_nac - g_tot), "efecto_competitivo": e0 * (g_dgo - g_nac)})
    o["cambio"] = o["po_2023"] - o["po_2018"]
    o = o.reset_index()
    o["sector"] = o["codigo"].str[:2].replace({"32": "31", "33": "31", "49": "48"})
    por_sector = o.groupby("sector")[["po_2018", "po_2023", "cambio", "efecto_nacional", "efecto_estructura",
                                      "efecto_competitivo"]].sum().reset_index()
    total = por_sector.drop(columns="sector").sum().to_frame().T.assign(sector="total")
    out = pd.concat([por_sector, total], ignore_index=True)
    out["cobertura_pct"] = out["po_2023"] / tot[("10", 2024)] * 100
    return out.round(0)


def main() -> None:
    d = deflactor()
    p, tot = _subsectores()
    m, ss = matriz(p, tot, d), shift_share(p, tot)
    m.to_csv(PROCESSED / "oportunidades_subsector.csv", index=False)
    ss.to_csv(PROCESSED / "censos_shift_share.csv", index=False)
    t = ss[ss["sector"] == "total"].iloc[0]
    print(f"[analisis] oportunidades: {len(m)} subsectores, {m['cuadrante'].value_counts().to_dict()}; "
          f"empleo {t['cambio']:+,.0f} = nacional {t['efecto_nacional']:+,.0f}, estructura "
          f"{t['efecto_estructura']:+,.0f}, competitivo {t['efecto_competitivo']:+,.0f}")


if __name__ == "__main__":
    main()
