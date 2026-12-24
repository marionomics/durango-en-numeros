"""Durango en cifras: las cifras clave del reporte, calculadas desde data/processed/.

Cada cifra sale de una tabla procesada y se recalcula con `make analisis`, así que el
reporte nunca lleva un número que no se pueda reproducir. Correr después de `make clean`
y de los otros análisis (empleo, inversiones, pib2026).

Salida: data/processed/cifras_clave.csv con eje, cifra (texto listo para el reporte),
valor, unidad, corte y tabla de origen.
"""

from __future__ import annotations

import pandas as pd

from durango.config import CVE_ENT_INEGI, PROCESSED

GOMEZ, AGRO = "10007", "0"


def _censos(filas: list[dict]) -> None:
    r = pd.read_csv(PROCESSED / "censos_resumen.csv").set_index(["area", "indicador"])
    s = pd.read_csv(PROCESSED / "censos_sectores.csv", dtype={"codigo": str}).set_index("codigo")
    m = pd.read_csv(PROCESSED / "censos_municipios.csv")
    va = lambda a: r.loc[(a, "valor_agregado_mdp"), "cambio_pct"]  # noqa: E731
    filas.append(dict(eje="Censos", cifra=f"Valor agregado real 2018–2023: Durango {va('Durango'):+.1f}%, país sin "
                                         f"petróleo {va('Nacional sin petróleo'):+.1f}%",
                      valor=va("Durango"), unidad="%", corte="2023", tabla="censos_resumen.csv"))
    pd_, pn = (r.loc[(a, "va_por_ocupado_miles"), "v2023"] for a in ("Durango", "Nacional sin petróleo"))
    filas.append(dict(eje="Censos", cifra=f"Valor agregado por ocupado: {pd_:.0f} mil pesos, {pd_ / pn:.0%} del país sin petróleo",
                      valor=pd_ / pn * 100, unidad="%", corte="2023", tabla="censos_resumen.csv"))
    rd, rn = (r.loc[(a, "remuneracion_media_miles"), "v2023"] for a in ("Durango", "Nacional"))
    filas.append(dict(eje="Censos", cifra=f"Remuneración media anual: {rd:.0f} mil pesos, {rd / rn:.0%} de la del país "
                                         f"(real 2018–2023: {r.loc[('Durango', 'remuneracion_media_miles'), 'cambio_pct']:+.0f}%)",
                      valor=rd / rn * 100, unidad="%", corte="2023", tabla="censos_resumen.csv"))
    filas.append(dict(eje="Censos", cifra=f"Manufactura {s.loc['31-33', 'cambio_va_dgo']:+.0f}% y minería "
                                         f"{s.loc['21', 'cambio_va_dgo']:+.0f}% en valor agregado real 2018–2023",
                      valor=s.loc["21", "cambio_va_dgo"], unidad="%", corte="2023", tabla="censos_sectores.csv"))
    o = pd.read_csv(PROCESSED / "oportunidades_subsector.csv", dtype={"codigo": str}).set_index("codigo")
    ss = pd.read_csv(PROCESSED / "censos_shift_share.csv").set_index("sector").loc["total"]
    filas.append(dict(eje="Censos", cifra=f"Empleo 2018–2023 {ss['cambio']:+,.0f}: {ss['efecto_competitivo']:+,.0f} porque "
                                         "Durango creció más que el país en los mismos subsectores",
                      valor=ss["efecto_competitivo"], unidad="ocupados", corte="2023", tabla="censos_shift_share.csv"))
    filas.append(dict(eje="Censos", cifra=f"Equipo de transporte: {o.loc['336', 'po_2023']:,.0f} ocupados, "
                                         f"{o.loc['336', 'productividad_rel_rama']:.0f}% del valor agregado por persona y "
                                         f"{o.loc['336', 'remuneracion_rel_rama']:.0f}% de la remuneración del país (rama contra rama)",
                      valor=o.loc["336", "productividad_rel_rama"], unidad="%", corte="2023",
                      tabla="oportunidades_subsector.csv"))
    filas.append(dict(eje="Censos", cifra=f"{int(m['vigilar'].sum())} municipios a vigilar en los Censos Económicos",
                      valor=int(m["vigilar"].sum()), unidad="municipios", corte="2023", tabla="censos_municipios.csv"))


def _imss(filas: list[dict]) -> None:
    d = pd.read_parquet(PROCESSED / "imss_durango_mensual.parquet",
                        columns=["fecha", "cvegeo", "sector_economico_1", "ta"])
    agro = (d["cvegeo"] == GOMEZ) & (d["sector_economico_1"] == AGRO)
    tot = d.groupby("fecha")["ta"].sum()
    gom = d[agro].groupby("fecha")["ta"].sum()
    u = tot.index.max()
    base = pd.Timestamp(u.year - 1, 12, 31)
    gan, gan_agro = tot[u] - tot[base], gom[u] - gom[base]
    corte = f"{u:%Y-%m}"
    filas += [
        dict(eje="Empleo", cifra=f"{gan:,.0f} puestos formales más de dic. {base.year} a {corte}",
             valor=gan, unidad="puestos", corte=corte, tabla="imss_durango_mensual.parquet"),
        dict(eje="Empleo", cifra=f"{gan_agro / gan:.0%} de ese aumento es agricultura de Gómez Palacio "
                                 f"({gan_agro:,.0f} puestos, casi todos en un mes)",
             valor=gan_agro / gan * 100, unidad="%", corte=corte, tabla="imss_durango_mensual.parquet"),
    ]
    e = pd.read_csv(PROCESSED / "empleo_tendencia_estado.csv").set_index("grupo")
    r = e.loc["total_sin_agro_gomez"]
    filas.append(dict(eje="Empleo", cifra=f"Sin ese renglón, el empleo crece {r['crec_anual_pct']:.1f}% anual "
                                          f"contra una tendencia de {r['tendencia_pct']:.1f}%",
                      valor=r["crec_anual_pct"], unidad="%", corte=corte, tabla="empleo_tendencia_estado.csv"))
    m = pd.read_csv(PROCESSED / "empleo_tendencia_municipio.csv", dtype={"cvegeo": str})
    vig = m[m["vigilar"]]
    filas.append(dict(eje="Empleo", cifra=f"{len(vig)} municipios pierden empleo o crecen muy debajo de su "
                                          f"tendencia: {', '.join(vig['municipio'])}",
                      valor=len(vig), unidad="municipios", corte=corte, tabla="empleo_tendencia_municipio.csv"))


def _inversiones(filas: list[dict]) -> None:
    t = pd.read_csv(PROCESSED / "inversiones_vs_imss.csv").iloc[0]
    filas.append(dict(eje="Inversiones",
                      cifra=f"{t['empleos_prometidos']:,.0f} empleos anunciados con 28 proyectos; la manufactura "
                            f"suma {t['cambio_manufactura']:+,.0f} puestos desde {t['base']}",
                      valor=t["cambio_manufactura"], unidad="puestos", corte=t["corte"],
                      tabla="inversiones_vs_imss.csv"))
    i = pd.read_csv(PROCESSED / "ied_entidad_tipo.csv")
    d = i[(i["serie"] == "actualizada") & (i["entidad"] == "Durango")]
    ult = d.groupby("anio")["trimestre"].transform("max")
    d = d[(d["trimestre"] == ult) & (d["trimestre"] == 4)].pivot(index="anio", columns="tipo", values="acumulado_mdd")
    a = d.index.max()
    filas += [
        dict(eje="Inversiones", cifra=f"IED nueva registrada en Durango: {d.loc[a - 1, 'nuevas']:,.0f} mdd en {a - 1} "
                                      f"y {d.loc[a, 'nuevas']:,.0f} en {a}",
             valor=d.loc[a, "nuevas"], unidad="mdd", corte=str(a), tabla="ied_entidad_tipo.csv"),
        dict(eje="Inversiones", cifra=f"La reinversión de utilidades cayó de {d.loc[a - 2, 'reinversion']:,.0f} a "
                                      f"{d.loc[a, 'reinversion']:,.0f} mdd entre {a - 2} y {a}",
             valor=d.loc[a, "reinversion"], unidad="mdd", corte=str(a), tabla="ied_entidad_tipo.csv"),
    ]


def _remesas(filas: list[dict]) -> None:
    r = pd.read_csv(PROCESSED / "remesas_entidad.csv")
    r = r[r["entidad"] == "Durango"].set_index("trimestre")["mdd"]
    ult4, prev4 = r.iloc[-4:].sum(), r.iloc[-8:-4].sum()
    filas.append(dict(eje="Remesas", cifra=f"{ult4:,.0f} mdd de remesas en los últimos 4 trimestres "
                                           f"({ult4 / prev4 - 1:+.1%} anual)".replace("-", "−"),
                      valor=ult4, unidad="mdd", corte=r.index[-1], tabla="remesas_entidad.csv"))


def _finanzas(filas: list[dict]) -> None:
    i = pd.read_csv(PROCESSED / "finanzas_indicadores.csv", dtype={"cvegeo": str})
    e = i[(i["ambito"] == "estatal") & (i["cvegeo"] == CVE_ENT_INEGI)].set_index("anio")
    a = e.index.max()
    r = e.loc[a]
    filas += [
        dict(eje="Finanzas", cifra=f"Inversión pública del estado: {r['pct_inversion']:.1f}% del gasto en {a} "
                                   f"({e.loc[e.index.min(), 'pct_inversion']:.1f}% en {e.index.min()})",
             valor=r["pct_inversion"], unidad="%", corte=f"{a} (preliminar)", tabla="finanzas_indicadores.csv"),
        dict(eje="Finanzas", cifra=f"Intereses de la deuda: {r['intereses'] / 1e6:,.0f} mdp, más que la inversión "
                                   f"pública ({r['inversion_publica'] / 1e6:,.0f} mdp)",
             valor=r["intereses"] / 1e6, unidad="mdp", corte=f"{a} (preliminar)", tabla="finanzas_indicadores.csv"),
        dict(eje="Finanzas", cifra=f"{r['pct_federal']:.0f} de cada 100 pesos del gobierno estatal vienen de la federación",
             valor=r["pct_federal"], unidad="%", corte=f"{a} (preliminar)", tabla="finanzas_indicadores.csv"),
    ]
    fin = pd.read_csv(PROCESSED / "finanzas_municipal_durango.csv", usecols=["anio", "estatus"])
    am = fin.loc[fin["estatus"] == "Cifras Definitivas", "anio"].max()
    m = i[(i["ambito"] == "municipal") & (i["anio"] == am)]
    n = int((m["pct_propios"].round(1) < 5).sum())
    filas.append(dict(eje="Finanzas", cifra=f"En {n} de 39 municipios, menos de 5% del ingreso es recaudación propia",
                      valor=n, unidad="municipios", corte=str(am), tabla="finanzas_indicadores.csv"))


def _agua(filas: list[dict]) -> None:
    s = pd.read_csv(PROCESSED / "sequia_municipal.csv", parse_dates=["fecha"])
    c = (s["nivel"] >= 2).groupby(s["fecha"]).sum()
    prom = c["2023-01-01":"2024-12-31"].mean()
    u = c.index.max()
    filas.append(dict(eje="Agua", cifra=f"En 2023–2024, en promedio {prom:.0f} de 39 municipios estuvieron en sequía; "
                                        f"al {u:%d/%m/%Y}, {int(c[u])}",
                      valor=prom, unidad="municipios", corte=f"{u:%Y-%m-%d}", tabla="sequia_municipal.csv"))


def _ganaderia(filas: list[dict]) -> None:
    b = pd.read_csv(PROCESSED / "becerros_cruces_mensual.csv", parse_dates=["mes"])
    corte = b["ultimo_dia"].iloc[0]
    t = b[b["puerto"] == "Total"]
    anual = t.groupby(t["mes"].dt.year)["cabezas"].sum()
    a = anual.index.max()
    filas.append(dict(eje="Ganadería", cifra=f"En {a} han cruzado {anual[a] / 1e3:,.0f} mil cabezas de becerro mexicano "
                                             f"a EE. UU. (al {corte}), contra {anual[a - 2] / 1e6:,.2f} millones en {a - 2}",
                      valor=anual[a], unidad="cabezas", corte=corte, tabla="becerros_cruces_mensual.csv"))


def _actividad(filas: list[dict]) -> None:
    p = pd.read_csv(PROCESSED / "pib_actividad.csv")
    t = p[p["nivel"] == "total"].pivot(index="anio", columns="area", values="mdp_2018")
    u = int(t.index.max())
    d, n = [(t.loc[u, a] / t.loc[2019, a] - 1) * 100 for a in ("Durango", "Nacional")]
    filas.append(dict(eje="Actividad", cifra=f"PIB de 2019 a {u}: Durango {d:+.1f}%, país {n:+.1f}%",
                      valor=d, unidad="%", corte=str(u), tabla="pib_actividad.csv"))
    g = (t.loc[u] / t.loc[u - 1] - 1) * 100
    filas.append(dict(eje="Actividad", cifra=f"{u}: Durango {g['Durango']:+.1f}%, país {g['Nacional']:+.1f}%",
                      valor=g["Durango"], unidad="%", corte=str(u), tabla="pib_actividad.csv"))
    e = pd.read_csv(PROCESSED / "pib_estimacion_2026.csv").set_index(["area", "escenario"])
    dc, nc = e.loc[("Durango", "plano"), "crec_2026"], e.loc[("Nacional", "plano"), "crec_2026"]
    filas.append(dict(eje="Actividad", cifra=f"2026 estimado: Durango {dc:+.1f}% (rango {e.loc[('Durango', 'baja'), 'crec_2026']:+.1f} a "
                                            f"{e.loc[('Durango', 'tendencia'), 'crec_2026']:+.1f}), país {nc:+.1f}%",
                      valor=dc, unidad="%", corte=e.loc[("Durango", "plano"), "ultimo_trimestre"],
                      tabla="pib_estimacion_2026.csv"))
    c = pd.read_csv(PROCESSED / "construccion_enec_mensual.csv")
    c = c.assign(anio=c["mes"].str[:4].astype(int), m=c["mes"].str[5:7].astype(int))
    um = c.loc[c["anio"] == c["anio"].max(), "m"].max()
    c = c[c["m"] <= um].pivot_table(index="anio", columns=["area", "variable"], values="valor_mdp_real", aggfunc="sum")
    ua = int(c.index.max())
    priv = (c.loc[ua, ("Durango", "privado")] / c.loc[2018, ("Durango", "privado")] - 1) * 100
    privn = (c.loc[ua, ("Nacional", "privado")] / c.loc[2018, ("Nacional", "privado")] - 1) * 100
    filas.append(dict(eje="Actividad", cifra=f"Obra privada en Durango: {priv:.0f}% real contra 2018 (país {privn:.0f}%), ene–{um:02d}",
                      valor=priv, unidad="%", corte=f"{ua}-{um:02d}", tabla="construccion_enec_mensual.csv"))
    agua = (c.loc[2024, ("Durango", "agua_riego_saneamiento")] - c.loc[2023, ("Durango", "agua_riego_saneamiento")])
    tot = (c.loc[2024, ("Durango", "total")] - c.loc[2023, ("Durango", "total")])
    filas.append(dict(eje="Actividad", cifra=f"Del aumento de la construcción en 2024, {agua / tot:.0%} fue obra de agua, "
                                            "riego y saneamiento",
                      valor=agua / tot * 100, unidad="%", corte="2024", tabla="construccion_enec_mensual.csv"))
    m = pd.read_csv(PROCESSED / "mineria_mensual.csv", dtype={"cvegeo": str})
    m = m.assign(anio=m["mes"].str[:4].astype(int), mm=m["mes"].str[5:7].astype(int))
    um = m.loc[m["anio"] == m["anio"].max(), "mm"].max()
    m = m[(m["mm"] <= um) & (m["cvegeo"] == CVE_ENT_INEGI)].pivot_table(index="anio", columns="metal",
                                                                         values="volumen", aggfunc="sum")
    ua = int(m.index.max())
    oro, plata = [(m.loc[ua, x] / m.loc[2022, x] - 1) * 100 for x in ("oro", "plata")]
    filas.append(dict(eje="Actividad", cifra=f"Producción de Durango contra 2022 (ene–{um:02d}): oro {oro:.0f}%, plata {plata:.0f}%",
                      valor=oro, unidad="%", corte=f"{ua}-{um:02d}", tabla="mineria_mensual.csv"))
    # Cambio anual (mismos meses del año anterior), Durango, país y municipios mineros.
    m = pd.read_csv(PROCESSED / "mineria_mensual.csv", dtype={"cvegeo": str})
    m = m.assign(anio=m["mes"].str[:4].astype(int), mm=m["mes"].str[5:7].astype(int))
    m = m[(m["mm"] <= um) & m["anio"].isin([ua - 1, ua])]
    v = m.pivot_table(index=["area", "metal"], columns="anio", values="volumen", aggfunc="sum")
    v = (v[ua] / v[ua - 1] - 1) * 100
    filas.append(dict(eje="Actividad", cifra=f"Producción ene–{um:02d} {ua} contra {ua - 1}: plata Durango {v[('Durango', 'plata')]:+.1f}%, "
                                             f"país {v[('Nacional', 'plata')]:+.1f}%; oro Durango {v[('Durango', 'oro')]:+.1f}%, "
                                             f"país {v[('Nacional', 'oro')]:+.1f}%",
                      valor=v[("Durango", "plata")], unidad="%", corte=f"{ua}-{um:02d}", tabla="mineria_mensual.csv"))
    filas.append(dict(eje="Actividad", cifra=f"Producción ene–{um:02d} {ua} contra {ua - 1}: plata San Dimas "
                                             f"{v[('San Dimas', 'plata')]:+.0f}%, oro Otáez {v[('Otáez', 'oro')]:+.0f}%",
                      valor=v[("San Dimas", "plata")], unidad="%", corte=f"{ua}-{um:02d}", tabla="mineria_mensual.csv"))


def _enoe(filas: list[dict]) -> None:
    i = pd.read_csv(PROCESSED / "enoe_indicadores.csv")
    t = i[i["indicador"] == "tasa_informalidad"].pivot(index="trimestre", columns="area", values="valor")
    t = t[~t.index.str.startswith("2019")]
    u, piso = t.index[-1], t["Durango"].idxmin()
    filas.append(dict(eje="Empleo", cifra=f"Informalidad laboral: {t.loc[piso, 'Durango']:.1f}% ({piso}) a "
                                          f"{t.loc[u, 'Durango']:.1f}% ({u}); país {t.loc[u, 'Nacional']:.1f}%",
                      valor=t.loc[u, "Durango"], unidad="%", corte=u, tabla="enoe_indicadores.csv"))
    a = pd.read_csv(PROCESSED / "enoe_anual.csv")
    p0, p1 = sorted(a.loc[a["periodo"].str.contains("–"), "periodo"].unique(), key=lambda x: x[-4:])
    a = a.set_index(["periodo", "area", "indicador"])["valor"]
    cambio = {ar: (a.loc[(p1, ar, "ingreso_mensual_mediana_real")] / a.loc[(p0, ar, "ingreso_mensual_mediana_real")] - 1)
              * 100 for ar in ("Durango", "Nacional")}
    nivel = a.loc[(p1, "Durango", "ingreso_mensual_mediana_real")] / a.loc[(p1, "Nacional", "ingreso_mensual_mediana_real")]
    filas.append(dict(eje="Empleo", cifra=f"Ingreso laboral mediano real, {p1} contra {p0}: Durango {cambio['Durango']:+.1f}%, "
                                          f"país {cambio['Nacional']:+.1f}%; nivel de Durango, {nivel:.0%} del país",
                      valor=cambio["Durango"], unidad="%", corte=p1, tabla="enoe_anual.csv"))
    for ind, nom in (("tasa_informalidad", "Informalidad laboral"), ("tasa_desocupacion", "Desocupación")):
        filas.append(dict(eje="Empleo", cifra=f"{nom}, promedio {p1} contra {p0}: Durango {a.loc[(p0, 'Durango', ind)]:.1f}% a "
                                              f"{a.loc[(p1, 'Durango', ind)]:.1f}%, país {a.loc[(p0, 'Nacional', ind)]:.1f}% a "
                                              f"{a.loc[(p1, 'Nacional', ind)]:.1f}%",
                          valor=a.loc[(p1, "Durango", ind)], unidad="%", corte=p1, tabla="enoe_anual.csv"))
    cs = pd.read_csv(PROCESSED / "enoe_cambio_sector.csv").query("sector == 'Manufacturas'").set_index("area")
    tm = {ar: (cs.loc[ar, "informales_previo"] / cs.loc[ar, "ocupados_previo"] * 100,
               cs.loc[ar, "informales_ultimo"] / cs.loc[ar, "ocupados_ultimo"] * 100) for ar in ("Durango", "Nacional")}
    filas.append(dict(eje="Empleo", cifra=f"Informalidad en manufacturas, {p1} contra {p0}: Durango {tm['Durango'][0]:.1f}% a "
                                          f"{tm['Durango'][1]:.1f}%, país {tm['Nacional'][0]:.1f}% a {tm['Nacional'][1]:.1f}%",
                      valor=tm["Durango"][1], unidad="%", corte=p1, tabla="enoe_cambio_sector.csv"))


def _productividad(filas: list[dict]) -> None:
    """PIB real por ocupado: PIB por entidad (INEGI) entre la población ocupada de la ENOE (promedio de 4 trimestres).

    El país se compara sin minería petrolera (como en los Censos); sus ocupados no se restan porque la ENOE no los
    separa y son una fracción muy chica del total.
    """
    i = pd.read_csv(PROCESSED / "enoe_indicadores.csv")
    o = i[i["indicador"] == "poblacion_ocupada"].assign(anio=lambda d: d["trimestre"].str[:4].astype(int))
    n = o.groupby(["area", "anio"])["trimestre"].count()
    o = o.groupby(["area", "anio"])["valor"].mean()[n == 4]
    p = pd.read_csv(PROCESSED / "pib_actividad.csv", dtype={"id": str}).pivot_table(
        index=["area", "anio"], columns="id", values="mdp_2018")
    pib = p["756261"].copy()
    pib.loc["Nacional"] = (p.loc["Nacional", "756261"] - p.loc["Nacional", "756270"]).values
    u = int(min(o.index.get_level_values("anio").max(), pib.index.get_level_values("anio").max()))
    a0 = u - 1  # último año con PIB publicado contra el anterior
    cambio = lambda s, a: (s.loc[(a, u)] / s.loc[(a, a0)] - 1) * 100  # noqa: E731
    porocup = pib / o * 1e3  # miles de pesos de 2018 por ocupado
    filas.append(dict(eje="Productividad", cifra=f"Ocupados (ENOE) {a0}–{u}: Durango {cambio(o, 'Durango'):+.1f}%, "
                                                 f"país {cambio(o, 'Nacional'):+.1f}%",
                      valor=cambio(o, "Durango"), unidad="%", corte=str(u), tabla="enoe_indicadores.csv"))
    filas.append(dict(eje="Productividad", cifra=f"PIB real por ocupado {a0}–{u}: Durango {cambio(porocup, 'Durango'):+.1f}%, "
                                                 f"país sin petróleo {cambio(porocup, 'Nacional'):+.1f}%",
                      valor=cambio(porocup, "Durango"), unidad="%", corte=str(u),
                      tabla="pib_actividad.csv; enoe_indicadores.csv"))
    rel = {a: porocup.loc[("Durango", a)] / porocup.loc[("Nacional", a)] for a in (a0, u)}
    filas.append(dict(eje="Productividad", cifra=f"PIB por ocupado {u}: {porocup.loc[('Durango', u)]:.0f} mil pesos de 2018, "
                                                 f"{rel[u]:.0%} del país sin petróleo ({rel[a0]:.0%} en {a0})",
                      valor=rel[u] * 100, unidad="%", corte=str(u), tabla="pib_actividad.csv; enoe_indicadores.csv"))
    # Año en curso: PIB estimado con el ITAEE (escenario plano) entre ocupados de los trimestres publicados, contra los
    # mismos trimestres del año anterior. El país usa el PIB total (la estimación no separa el petróleo).
    t = i[i["indicador"] == "poblacion_ocupada"].assign(anio=lambda d: d["trimestre"].str[:4].astype(int))
    a1 = int(t["anio"].max())
    trims = sorted(t.loc[t["anio"] == a1, "trimestre"].str[4:])
    m = t[t["trimestre"].str[4:].isin(trims)].groupby(["area", "anio"])["valor"].mean()
    e = pd.read_csv(PROCESSED / "pib_estimacion_2026.csv")
    e = e[e["escenario"] == "plano"].set_index("area")["crec_2026"]
    est = {a: ((1 + e[a] / 100) / (m.loc[(a, a1)] / m.loc[(a, a1 - 1)]) - 1) * 100 for a in ("Durango", "Nacional")}
    filas.append(dict(eje="Productividad", cifra=f"PIB por ocupado {a1} (estimado; PIB con el ITAEE, ocupados {trims[0]}–{trims[-1]}): "
                                                 f"Durango {round(est['Durango'], 1) + 0:+.1f}%, país {round(est['Nacional'], 1) + 0:+.1f}%",
                      valor=est["Durango"], unidad="%", corte=f"{a1}{trims[-1]}",
                      tabla="pib_estimacion_2026.csv; enoe_indicadores.csv"))


def main() -> None:
    filas: list[dict] = []
    for f in (_actividad, _censos, _imss, _enoe, _productividad, _inversiones, _remesas, _finanzas, _agua, _ganaderia):
        f(filas)
    t = pd.DataFrame(filas)
    t["valor"] = t["valor"].astype(float).round(2)
    destino = PROCESSED / "cifras_clave.csv"
    t.to_csv(destino, index=False)
    for _, r in t.iterrows():
        print(f"[cifras] {r['eje']:<12} {r['cifra']}")


if __name__ == "__main__":
    main()
