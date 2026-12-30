# Diccionario de datos

Cada tabla de `data/processed/` se documenta aquí con su fuente, fecha de corte y definición de variables.
Esta información alimenta la nota metodológica en `paper/`.

## imss_durango_mensual.parquet

- Fuente: IMSS, datos abiertos de asegurados (datos.imss.gob.mx, conjuntos `asg-AAAA`)
- Corte: último día de cada mes, de 2015-01 al último mes publicado (2026-11 al 10 dic. 2026; 143 meses, sin huecos)
- Llaves: `fecha`, `cvegeo` (clave INEGI), `sector_economico_1` (`sin_empleo` = asegurados sin empleo asociado), `sexo` (1 hombre, 2 mujer), `ptpd` (1 trabajador de plataforma digital, 0 no, `sd` mes sin esa columna)
- Variables: `asegurados`, `ta` (puestos de trabajo afiliados), `teu`/`tec` (eventuales urbanos/del campo), `tpu`/`tpc` (permanentes urbanos/del campo), `ta_sal` (puestos con salario), `masa_sal_ta` (masa salarial diaria). Salario diario promedio = `masa_sal_ta / ta_sal`
- Control: dic. 2025 da 257,291 puestos (`ta`), igual a la cifra publicada
- Ojo, nov. 2026: `ta` pasa de 271,420 a 287,204. Casi todo (+13,772) son permanentes del campo (`tpc`) en agricultura
  (`sector_economico_4` = 101) de Gómez Palacio, que pasan de 3,524 a 17,296. Ningún noviembre previo se parece. Sin
  explicar todavía (¿un patrón grande o un programa de jornaleros?); no usar ese mes como empleo nuevo sin aclararlo.
  Perfil (revisado 10 dic. 2026): 13,750 de esos puestos están en patrones de más de 1,000 trabajadores (`tamaño_patron`
  = S7), que en oct. no tenían ningún puesto agrícola en Gómez Palacio. Mitad hombres y mitad mujeres (6,787 / 6,963),
  todas las edades (616 de 60 o más) y casi todos en un mismo rango de UMA (W5), con salario medio de 480 pesos diarios.
  No hay salto parecido en el país: según el boletín IMSS 628/2026, el agropecuario nacional cae 0.8% anual en nov.
  Apunta a un alta masiva de un solo registro patronal (o a un traslado de registro), no a contratación de temporada.
- `ptpd` vale siempre "0" para Durango (2026-05 en adelante): los datos abiertos no muestran trabajadores de plataforma
  en el estado. Pendiente revisar en el archivo nacional dónde quedan los `ptpd` = 1.
- Pendiente: patrones registrados (no están en los datos abiertos)

## equivalencias_municipios.csv

- Fuente: diccionario de datos de asegurados del IMSS (hoja `entidad-municipio`) y Catálogo Único de Claves Geoestadísticas de INEGI (servicio `wscatgeo`)
- Una fila por municipio (39). Cruce por nombre sin acentos; el script falla si alguno queda sin pareja
- Variables: `cvegeo`, `cve_mun_inegi`, `municipio`, `pob_total_2020` (Censo 2020), `cve_municipio_imss`

## remesas_municipio.csv

- Fuente: Banxico, SIE, cuadro CE166 "Ingresos por remesas, distribución por municipio" (series SE41477–SE41516)
- Corte: trimestral, de 2013-T1 al último trimestre publicado (2026-T3 al 7 dic. 2026)
- Variables: `cvegeo` (vacío para "No identificado"), `municipio`, `trimestre` (p. ej. `2026Q3`), `mdd` (millones de dólares corrientes)
- Control: la suma de los municipios cuadra con el total de Durango de CE100 (tolerancia 0.5 mdd)

## remesas_entidad.csv

- Fuente: Banxico, SIE, cuadro CE100 "Ingresos por remesas, distribución por entidad federativa" (SE29670–SE29701; total nacional SE29702)
- Corte: trimestral, de 2003-T1 al último trimestre publicado
- Variables: `entidad` (32 entidades y "Nacional"), `trimestre`, `mdd`

## inegi_durango.csv

- Fuente: INEGI, API de indicadores (BIE y BISE), área "10" (Durango). Ids en `src/durango/extract/inegi.py`
- Corte: ITAEE (base 2018, desestacionalizado) de 1980-T1 a 2026-T2; tasa de desocupación ENOE (serie original) de 2005-T1 a 2026-T3; población total de censos y conteos, 1910 a 2025
- Variables: `indicador` (`itaee_indice_desest`, `itaee_var_trimestral_desest`, `itaee_var_anual_desest`, `enoe_tasa_desocupacion`, `poblacion_total`), `frecuencia` (trimestral o censal), `periodo` ("2026T2" o "2025"), `fecha` (último día del periodo), `valor`, `unidad`
- Nota: la población de 2025 (1,943,290) viene del BISE; falta confirmar si es Conteo/Intercensal 2025 o una estimación

## semarnat_mia_durango.csv

- Fuente: SEMARNAT, Gaceta Ecológica semanal de la DGIRA (sinat.semarnat.gob.mx/Gacetas), proyectos con clave de Durango (prefijo 10DU). Extracción en `src/durango/extract/semarnat.py`, limpieza en `src/durango/clean/semarnat.py`
- Corte: gacetas de 2023 a la última publicada de 2026. Incluye proyectos ingresados antes de 2023 que se resolvieron en ese periodo
- Unidad: una fila por proyecto (clave)
- Variables: `clave`, `cvegeo`, `municipio`, `municipio_inferido` (True si el municipio salió del texto del proyecto y no del encabezado), `sector` (inferido de la letra de la clave: E energía eléctrica, H hidráulica, I industria, M minería, V vías de comunicación, F cambio de uso de suelo forestal), `oficina` (Durango si la clave termina en D, DGIRA si no), `modalidad` (MIA particular, regional o informe preventivo), `promovente_proyecto` (texto unido, sin separar), `fecha_ingreso`, `fecha_resolucion` (vacía si no aparece resuelto), `plazos` (de construcción y operación, solo en resoluciones), `gaceta_ingreso`, `gaceta_resolucion`, `descripcion` (primeros 500 caracteres)
- Cuidados: solo cubre obras de jurisdicción federal; la Gaceta no dice si la resolución autoriza o niega (los `plazos` solo aparecen cuando se autoriza, así que sirven de indicio). El texto del PDF pierde espacios, así que `promovente_proyecto` puede venir pegado. 7 proyectos sin municipio

## tracker_inversiones.csv

- Fuente: notas de prensa y boletines (captura manual). Cada fila liga su fuente en `fuente_anuncio`
- Una fila por proyecto. `en_lista_28` marca los 28 proyectos que el gobierno presentó el 2025-09-10 (4,170 mdd, 16,373 empleos directos) y repitió el 2026-01-19 con "más de 20 mil empleos directos"; el gobierno no publicó monto ni empleos por proyecto
- `tipo_reportado` y `estatus_reportado`: lo que dice la fuente, sin verificar
- `estatus_verificable` (anunciado / en construcción / operando / sin evidencia) y `evidencia`: se llenan solo con evidencia independiente (IMSS, permisos, IED, visita)
- Regla con el DENUE (`make denue`, búsqueda por nombre en `src/durango/extract/denue.py`): si el proyecto es un establecimiento nuevo y aparece en el DENUE, `estatus_verificable` = operando. En ampliaciones y reubicaciones el DENUE solo prueba que la empresa ya estaba, así que el estatus queda vacío. No aparecer en el DENUE no se marca como "sin evidencia": la API sirve la edición vigente, que puede ir atrasada respecto a plantas recientes. `evidencia` anota el estrato de personal ocupado, para compararlo con los empleos prometidos
- Regla con la Gaceta Ecológica de SEMARNAT (`make semarnat`, 2023–2026): `evidencia` anota si el proyecto ingresó su MIA federal. Solo es concluyente para obras de jurisdicción federal (química, energía, vías); las plantas de autopartes suelen evaluarse en el estado
- `monto` en la `moneda` original (mdd o mdp), sin convertir
- `hito_reportado` y `fecha_hito`: el último hito publicado (anuncio, primera piedra, inauguración) y su fecha; sirve para separar proyectos anteriores a 2025

## declaraciones.csv

- Afirmaciones públicas con fecha para la sección "Lo que se dijo vs. lo que dicen los datos"
- `verificada_textual`: True si la cita se leyó en la fuente; False si viene de una referencia secundaria y falta confirmarla

## ied_entidad_tipo.csv

- Fuente: Secretaría de Economía, Registro Nacional de Inversiones Extranjeras, libros `Flujos_EF_AC` y `Flujos_EF_OR` de [gob.mx/se](https://www.gob.mx/se/acciones-y-programas/competitividad-y-normatividad-inversion-extranjera-directa). Extracción en `src/durango/extract/se_ied.py` (lee los enlaces vigentes de la página), limpieza en `src/durango/clean/ied.py`
- Corte: publicación del 3T 2026 (información al 30-09-2026). Serie `actualizada` de 2006-1T a 2026-2T; serie `original` de 2018-1T a 2026-3T
- Unidad: entidad × tipo × trimestre × serie. 32 entidades y `Nacional` (el nacional solo trae `total`)
- Variables: `serie` (`actualizada` = cifras revisadas; `original` = cifra publicada al cierre de cada trimestre, cada columna es una publicación distinta), `entidad` (nombre como lo escribe la SE, p. ej. `Coahuila de Zaragoza`), `tipo` (`total`, `nuevas`, `reinversion`, `cuentas_entre_companias`), `anio`, `trimestre`, `acumulado_mdd` (flujo acumulado de enero al trimestre, millones de dólares corrientes), `flujo_trim_mdd` (acumulado menos el del trimestre anterior del mismo año), `confidencial` (True si la SE publica "C"; el valor queda vacío)
- Controles: los tres tipos suman el total (cuando ninguno es confidencial) y las 32 entidades suman el nacional (tolerancia 0.5 mdd)
- Cuidados: el dato anual es el acumulado del 4T. La revisión puede ser grande: Durango 2024 se publicó con 230 mdd y la serie actualizada dice 307. La IED no se publica por municipio. Los CSV de datos.gob.mx traen lo mismo con un trimestre de retraso y su servidor (repodatos.atdt.gob.mx) rechaza descargas automatizadas

## ied_entidad_sector.csv

- Fuente y corte: los de `ied_entidad_tipo.csv`, hoja "EF por Actividad Económica", serie actualizada (SCIAN 2023)
- Entidades: Durango, Zacatecas, San Luis Potosí, Aguascalientes, Chihuahua (gemelos del plan) y Coahuila de Zaragoza (la Laguna). Lista en `FOCO` de `clean/ied.py`
- Variables: `entidad`, `nivel` (0 total, 2 sector, 3 subsector), `scian` (p. ej. `21`, `31-33`, `331`), `actividad`, `anio`, `trimestre` (4, o el último publicado del año en curso), `anio_completo`, `acumulado_mdd`, `confidencial`
- Cuidado: con celdas confidenciales los sectores no suman el total

## ied_entidad_origen.csv

- Igual que `ied_entidad_sector.csv` pero por país de origen (hoja "EF por Origen"). `pais` = `Total` es el total de la entidad. Se quitan los países que nunca registran IED en esa entidad

## empleo_tendencia_estado.csv, empleo_tendencia_sector.csv, empleo_tendencia_municipio.csv

- Fuente: `imss_durango_mensual.parquet`; se generan con `make analisis` (`src/durango/analisis/empleo.py`)
- Corte: último mes del IMSS (2026-11)
- Método: tendencia = crecimiento anual compuesto del promedio anual de puestos (`ta`) 2015→2025. Esperado de un mes
  de 2026 = mismo mes de 2025 × (1 + tendencia). Brecha = observado − esperado
- Variables: `puestos_2015`, `puestos_2025` (promedios anuales), `tendencia_pct`, `ta_2025_MM`, `ta_2026_MM`,
  `crec_anual_pct`, `diferencia_pp` (crecimiento anual − tendencia), `brecha_ultimo_mes`, `brecha_promedio_anio`
  (promedio ene.–último mes de 2026)
- Estado: `total`, `total_sin_agro_gomez` y `agro_gomez` (agricultura de Gómez Palacio, aislada por el salto de nov. 2026)
- Municipio: `vigilar` = al menos 1,000 puestos en 2025 y (crecimiento anual negativo o 2 pp o más debajo de su tendencia).
  Ojo con tendencias de bases muy chicas (Nombre de Dios: 293 puestos en 2015 dan 22.6% anual)

## inversiones_vs_imss.csv

- Fuente: `tracker_inversiones.csv` e `imss_durango_mensual.parquet`; se genera con `make analisis` (`src/durango/analisis/inversiones.py`)
- Corte: de 2025-08 (mes previo al anuncio de los 28 proyectos) al último mes del IMSS
- Una fila por municipio con proyectos que dieron cifra de empleo, más una fila del estado con la cifra oficial de los 28 (16,373)
- Variables: `proyectos_con_cifra`, `empleos_prometidos` (suma de proyecciones), `proyectos`, `manufactura_base`, `manufactura_ultimo`,
  `cambio_manufactura` (puestos `ta` en `sector_economico_1` = 3), `base`, `corte`
- No mide causalidad: lo anunciado son proyecciones a varios años y el IMSS registra altas y bajas de todas las empresas

## finanzas_estatal.csv, finanzas_municipal_durango.csv, finanzas_indicadores.csv

- Fuente: INEGI, Estadística de finanzas públicas estatales y municipales (EFIPEM), datos abiertos (`make efipem`, `src/durango/clean/finanzas.py`)
- Corte: anual, 2010–2025. Estados: definitivas hasta 2024, 2025 preliminar. Municipios: 2025 preliminar y sin un municipio
- `finanzas_estatal.csv` (32 entidades) y `finanzas_municipal_durango.csv` (39 municipios): `anio`, `cvegeo`, `tema` (Ingresos/Egresos),
  `categoria` (Tema, Capítulo, Concepto), `descripcion_categoria`, `valor` (pesos corrientes), `estatus`
- `finanzas_indicadores.csv`: una fila por gobierno y año (`ambito` estatal o municipal). Montos en pesos: `ingresos_total`, `financiamiento`,
  `disponibilidad_inicial`, `ingresos_sin_financiamiento`, `ingresos_propios` (impuestos, contribuciones de mejoras, derechos, productos,
  aprovechamientos), `participaciones`, `aportaciones`, `empréstitos`, `egresos_total`, `servicios_personales`, `inversion_publica`
  (capítulo 6000), `deuda_publica`, `amortizacion`, `intereses`. Porcentajes: `pct_propios` y `pct_federal` (sobre ingresos sin
  financiamiento), `pct_inversion` y `pct_intereses` (sobre egresos totales)
- Ojo: el capítulo 6000 no incluye obra pagada con transferencias a organismos públicos o municipios

## sequia_municipal.csv

- Fuente: Conagua, SMN, Monitor de Sequía de México por municipio (`make conagua`, `src/durango/clean/sequia.py`)
- Corte: quincenal (mensual al inicio), de 2003-01 al último monitor (2026-11-30 al 10 dic. 2026)
- Variables: `cvegeo`, `municipio`, `fecha`, `categoria` (`sin_sequia`, D0 anormalmente seco, D1 moderada, D2 severa, D3 extrema,
  D4 excepcional), `nivel` (0 sin sequía … 5 = D4). D0 no es sequía: es un aviso
- Pendiente: almacenamiento de presas (el SINA de Conagua bloquea descargas automatizadas) y disponibilidad por acuífero (DOF)

## cifras_clave.csv

- Fuente: las tablas de `data/processed/`; se genera con `make analisis` (`src/durango/analisis/cifras.py`)
- Una fila por cifra del reporte: `eje`, `cifra` (texto listo), `valor`, `unidad`, `corte`, `tabla` (de dónde sale)
- Regla: ninguna cifra entra al reporte si no está aquí o en otra tabla procesada
- Eje Productividad: PIB por entidad (precios de 2018) entre la población ocupada de la ENOE (promedio de 4
  trimestres): el último año con PIB publicado contra el anterior (2025 contra 2024) y 2026 estimado con el PIB
  de `pib_estimacion_2026.csv` (escenario plano) entre los ocupados de los trimestres publicados. El país va sin minería petrolera en el PIB; sus ocupados no se restan. Es la medida de
  empleo y productividad para el total del estado; el personal ocupado de los Censos se usa solo por subsector y
  municipio, y no es "empleo" (deja fuera el campo, el gobierno y el trabajo fuera de establecimientos)

## ganaderia_municipal.csv

- Fuente: SIAP (Agricultura), cierre de la producción pecuaria por municipio, datos abiertos (`make siap`, `src/durango/clean/ganaderia.py`).
  El dominio cambió a nube.agricultura.gob.mx
- Corte: anual, 2015-2025 (cierre 2025 publicado el 12 ago. 2026)
- Variables: `anio`, `cvegeo`, `municipio`, `especie`, `producto` (Carne, Ganado en pie, Leche, Miel, Huevo…), `volumen_ton`,
  `precio_mxn_kg`, `valor_miles_mxn`, `animales_sacrificados`
- Cuidado: no mide exportaciones ni inventario de cabezas, así que no sirve para el cierre fronterizo por gusano barrenador.
  Los crecimientos estatales previos a 2025 son casi constantes (1.5-2% anual en casi todos los estados) y 2025 trae saltos
  atípicos (Durango leche +34%, ganado en pie +16%), que parecen un ajuste de serie. El ganado en pie de La Laguna (Tlahualilo,
  ~50% del estado) es de lechería y engorda, no becerro de exportación

## becerros_cruces_mensual.csv

- Fuente: USDA AMS, Mexico to United States Feeder Cattle Import Summary (reporte 3486, sección Report Volume). MyMarketNews
  rechaza clientes que no son navegador: el CSV diario se baja una vez desde el navegador (ver `src/durango/extract/ams.py`)
  y se copia con `make ams-local`; `src/durango/clean/becerros.py` lo agrega por mes
- Corte: diario desde mayo de 2023 (cuando empezó el reporte en PDF) hasta 2026-12-09
- Variables: `mes`, `puerto` (Douglas, Nogales, Columbus, Santa Teresa, Presidio… y `Total`), `cabezas`, `ultimo_dia`.
  Meses sin reporte (frontera cerrada) = 0
- Cuidado: no distingue el estado de origen. Durango cruza junto con Chihuahua, sobre todo por Santa Teresa y Presidio.
  Referencia estatal: Durango exportó 161,363 becerros y vaquillas en 2023 (SENASICA, citado por el gobierno de Nuevo León)

## poblacion_municipal_durango.csv, poblacion_entidad.csv

- Fuente: CONAPO, reconstrucción (1990–2019) y proyecciones (2020–2040) de población a mitad de año por municipio,
  sexo y grupo quinquenal de edad. datos.gob.mx, conjunto `proyecciones-de-poblacion`, archivo `pobproy_quinq1.csv`
  (actualizado el 12 nov. 2026). La descarga automática da 403: se baja a mano a `data/raw/conapo/`. Se genera con
  `make clean` (`src/durango/clean/conapo.py`)
- Corte: 1 de julio de cada año, 1990–2040. Para 2021 en adelante son proyecciones, no conteos
- Municipal: una fila por `cvegeo` × `anio` × `sexo` (`Total`, `Hombres`, `Mujeres`); `pob_total` y 18 grupos
  (`pob_00_04` … `pob_80_84`, `pob_85_mas`). Durango 2025: 1,927,128
- Entidad: `entidad` (32 más `Nacional`), `anio`, `pob_total`; suma de los municipios de cada entidad
- Control: en 2020 cada municipio queda entre 0% y 2.4% arriba del Censo (mediana 1.1%), por la fecha (julio
  contra marzo) y la corrección por omisión censal
- Uso: denominador de los indicadores por habitante (remesas per cápita de 2025)

## imss_ramas_mensual.parquet

- Fuente: IMSS, datos abiertos de asegurados (los mismos archivos de `imss_durango_mensual.parquet`), con la rama de
  actividad a 2 dígitos (`sector_economico_2`) y su nombre del diccionario del IMSS (hoja "sector 2"). Se genera con
  `make clean` (`src/durango/clean/imss_ramas.py`)
- Corte: igual que `imss_durango_mensual.parquet` (2015-01 a 2026-11)
- Llaves: `fecha`, `cvegeo`, `rama` (2 dígitos, con cero a la izquierda: `01` agricultura, `38` autopartes y equipo de
  transporte, `24` confección, `26` madera, `27` muebles, `03` silvicultura)
- Variables: `ta` (puestos de trabajo afiliados) y `ta_ajustada`, que quita el salto de nov. 2026 en Gómez Palacio
  (rama 01, patrones de más de 1,000 trabajadores; 13,750 puestos). Usar `ta_ajustada` para comparar contra años previos

## contexto_mensual.csv

- Fuente: Banxico, SIE (tipo de cambio FIX SF43718, tasa objetivo SF61745, inflación anual del INPC SP30578) y Reserva
  Federal vía FRED (producción industrial de vehículos y autopartes de EE. UU., IPG3361T3S, índice 2017 = 100,
  desestacionalizado). Se genera con `make contexto` y `make clean`
- Corte: mensual desde 2015-01; último dato al 10 dic. 2026 (FRED a 2026-10, INPC a 2026-11)
- Llaves: `mes`, `serie`. Tipo de cambio = promedio del mes; tasa = último dato del mes

## cronologia_externa.csv

- Captura manual (no la genera ningún script). Eventos externos que tocan a ramas de Durango: aranceles de EE. UU.,
  huelgas, cierres de plantas. Columnas: `fecha`, `tipo`, `evento`, `etiqueta`, `ramas_imss` (separadas por `;`),
  `verificacion` (oficial, secundaria o prensa local) y `fuente_url`
- Regla: antes de citar un evento en el reporte, pasar su `verificacion` a "oficial" con la proclamación o el
  comunicado original

## pib_actividad.csv, actividad_industrial_mensual.csv

- Fuente: INEGI, BIE vía API de indicadores (`make inegi_actividad`, `src/durango/extract/inegi_actividad.py`).
  PIB por entidad federativa, base 2018, valores a precios constantes de 2018 (ids 756261 a 756302); actividad
  industrial por entidad federativa, base 2018, series originales, índice 2018 = 100 (ids 739271 a 739280). El mismo
  id da Durango con el área "10" y el nacional con "00"
- Corte: PIB anual 2003–2025 (2025 preliminar, publicado el 7 dic. 2026); actividad industrial mensual hasta 2026-08
- `pib_actividad.csv`: `anio`, `area` (Durango, Nacional), `id`, `actividad`, `nivel` (total, gran_actividad, sector,
  rama), `mdp_2018`. Ojo: "333-336" junta maquinaria, electrónicos, equipo eléctrico y equipo de transporte (autopartes)
- `actividad_industrial_mensual.csv`: `mes`, `area`, `id`, `actividad`, `indice`. Serie original: comparar contra el
  mismo mes del año anterior, no mes contra mes

## enoe_indicadores.csv, enoe_sectores.csv

- Fuente: INEGI, Encuesta Nacional de Ocupación y Empleo (ENOE), microdatos, tabla sociodemográfica (SDEM). `make enoe`
  baja los cuatro trimestres de 2019 y de 2023 en adelante (último: 2026T3) a `data/raw/enoe/`;
  `src/durango/clean/enoe.py` calcula por trimestre (columna `trimestre`, p. ej. 2026T3)
- Población: 15 a 98 años, residentes habituales, entrevista completa; factor `fac_tri` (`fac` en 2019)
- Indicadores: población ocupada, tasa de desocupación (% de la PEA), tasa de informalidad laboral TIL1 (`emp_ppal` = 1,
  % de ocupados), mediana del ingreso mensual (pesos corrientes, ocupados con ingreso > 0), horas promedio. Control: la
  desocupación de Durango en 3T-2026 da 3.8%, igual a la del BIE de INEGI
- Indicadores nuevos (15 dic.): población de 15+, ocupados formales e informales, tasa de participación (total, hombres,
  mujeres), % de asalariados, tasa de subocupación, % con ingreso no especificado, mediana del ingreso por hora y del
  ingreso mensual de formales e informales
- Áreas: `Durango`, `Nacional` y tres regiones de Durango por `cd_a`: `Durango: capital` (26), `Durango: La Laguna` (6:
  Gómez Palacio y Lerdo) y `Durango: resto del estado` (83 a 86). Las regiones tienen de 1,300 a 3,000 ocupados en la
  muestra por trimestre: usarlas en promedio anual
- Sectores: `rama_est2` (12 grandes sectores), ocupados, informales, tasa de informalidad y `n_muestra`
- Cuidado: muestra estatal de ~5,800 ocupados por trimestre; un sector con menos de 300 casos (minería y electricidad,
  gobierno) es poco confiable, y cambios de 1 a 2 puntos de un año a otro pueden ser ruido

## enoe_anual.csv, enoe_cambio_sector.csv

- Fuente: `enoe_indicadores.csv`, `enoe_sectores.csv` e INPC de Banxico (`contexto_mensual.csv`);
  `src/durango/analisis/enoe.py` (`make analisis`)
- `enoe_anual.csv`: `periodo` (años calendario completos desde 2023, más el último año con datos y el anterior en
  ventanas de cuatro trimestres, p. ej. "4T2025–3T2026" y "4T2024–3T2025"), `area`, `indicador`, `valor` (promedio de
  los trimestres), `n_trimestres`. Los ingresos con sufijo `_real` están en pesos de 2025 (INPC promedio del
  trimestre). Agrega `tasa_ocupacion` (ocupados / población 15+). 2019 no se usa aquí: solo donde se cruza con los
  Censos o el PIB
- `enoe_cambio_sector.csv`: por `area` y `sector`, ocupados, formales e informales del año anterior (`_previo`) y del
  último año con datos (`_ultimo`), su cambio, `aportacion_*_pp` (puntos porcentuales del cambio total) y
  `n_muestra_ultimo`; los periodos van en `periodo_previo` y `periodo_ultimo`
- Comparabilidad: los microdatos de 2019 traen el factor `fac` ajustado el 22 nov. 2021 a las estimaciones de
  población del Marco de Muestreo de Viviendas (nota dentro de cada zip), la misma base que la ENOE^N. La población
  de 15+ de la ENOE (Durango +10.6% de 2019 a 2025) no coincide con CONAPO: son estimaciones distintas. Las medianas de ingreso se amontonan en
  cifras redondas (8,600 = 2 × 4,300) y el ingreso no especificado subió de 6% a 11% de los ocupados de Durango en
  2025; para comparar con el país conviene el ingreso por hora

## emec_entidad_variacion.csv

- Fuente: INEGI, Encuesta Mensual sobre Empresas Comerciales (EMEC), serie 2018, Cuadro 2 de los boletines mensuales
  ("Variación de los indicadores de empresas comerciales, por sector de actividad y entidad federativa"). `make emec`
  baja los PDF a `data/raw/emec/boletines/`; `src/durango/clean/emec.py` los lee con `pdftotext -layout` (poppler).
  Los datos abiertos por entidad (`emec_mensual_entidad_federativa_csv.zip`) se quedaron en marzo de 2025
- Corte: enero de 2025 a septiembre de 2026 (el boletín de octubre sale el 17 dic. 2026)
- Variables: `mes` (de los datos), `entidad` (32 y `Nacional`), `sector` (`mayor`, `menor`), `variable` (`ingresos`,
  `personal`, `mercancias`, `remuneraciones_medias`), `variacion_anual` (% contra el mismo mes del año anterior; real
  salvo personal), `boletin`
- NO USAR para comparar a Durango con el país. Según la nota metodológica de los boletines, los dominios de estudio
  son 38 ramas y un subsector a nivel nacional: los estados no son dominio de estudio. Desde noviembre de 2025 la
  variación estatal del comercio al por menor casi copia a la nacional (desviación estándar entre estados de 0.3
  puntos, contra 2 a 6 antes). En 2025 el promedio de Durango da 2.3% (país 2.4%) y el PIB por actividad da 2.7%
  (país 2.2%): no cuadran

## construccion_enec_mensual.csv

- Fuente: INEGI, Encuesta Nacional de Empresas Constructoras (ENEC), serie 2018, datos abiertos mensuales
  (`make enec`; `src/durango/clean/construccion.py`). Deflactor: INPC general de Banxico (SP1, en `contexto_mensual.csv`)
- Corte: ene. 2018 a sep. 2026. Definitivas hasta dic. 2025, revisadas ene–jul 2026, preliminares desde ago. 2026
- Variables: `mes`, `area` (Durango, Nacional), `variable`, `valor_mdp` (millones de pesos corrientes), `valor_mdp_real`
  (millones de pesos de la 2a. quincena de jul. 2018). `variable`: total; tipo de obra (edificacion,
  agua_riego_saneamiento, electricidad_telecom, transporte_urbanizacion, petroleo_petroquimica, otras); sector
  contratante (publico, privado); personal_ocupado (personas, sin valor real). El script verifica que las partes sumen
  el total
- Cuidado: solo empresas constructoras formales (no autoconstrucción); la obra se asigna a la entidad donde se ejecuta

## mineria_mensual.csv

- Fuente: INEGI, Estadística de la industria minerometalúrgica, BIE (`make inegi_mineria`; `src/durango/clean/mineria.py`).
  Ids: 1367 oro, 1418 plata, 1470 plomo, 1512 cobre, 1536 zinc (volumen de producción minera por principales entidades
  federativas y municipios)
- Corte: mensual, 1986 a sep. 2026
- Variables: `mes`, `area` (Nacional, Durango o municipio), `cvegeo` (00, 10 o 10XXX), `metal`, `unidad` (kg para oro y
  plata, t para el resto), `volumen`
- Cuidado: INEGI solo publica a los principales municipios productores de cada metal; la suma municipal es menor que el
  total estatal. El extractor también guarda en raw el valor nacional en pesos (ids 1335–1340), pero no sirve como precio
  porque mide otra cobertura (minerometalúrgica)

## contexto_mensual.csv (adición)

- Se agregó `inpc` (INPC general, Banxico SP1, base 2a. quincena de jul. 2018 = 100) para deflactar

## pib_estimacion_2026.csv

- Fuente: `src/durango/analisis/pib2026.py` (`make analisis`), con `itaee_indice_desest` (Durango) y
  `pib_nacional_desest` (país, id 736181, PIB trimestral desestacionalizado, agregado a `inegi_durango.csv`)
- Método: crecimiento del promedio anual de la serie desestacionalizada de 2026 contra 2025. Los trimestres que faltan se
  completan con tres supuestos de variación trimestral: baja (−1%), plano (0%, escenario central) y tendencia (promedio
  trimestral observado desde el 4T del año anterior)
- Variables: `area`, `escenario`, `supuesto_trimestral` (%), `crec_2026` (%), `trimestres_observados`, `ultimo_trimestre`,
  `crec_2025` (%, misma fuente)
- Cuidado: es una estimación con supuestos, no un pronóstico. El ITAEE no incorpora todavía la revisión del PIB estatal del
  7 dic. 2026 (2025: −2.8% con el ITAEE contra −2.0% con el PIB estatal). El ITAEE del 3T sale a fines de enero de 2027

## agua_saludable_ejercido.csv (captura manual)

- Fuente: informes individuales de la ASF sobre "Agua Saludable para La Laguna" (Conagua), Cuentas Públicas 2021–2024; la
  URL va en cada fila. Gasto ejercido en el año, miles de pesos corrientes, Coahuila y Durango juntos (2021: solo Durango)
- Uso: contrastar con la obra pública de agua, riego y saneamiento de la ENEC. La planta potabilizadora está en
  25.4736, −103.7750 (municipio de Lerdo, Durango), según la ASF. La ENEC no nombra obras: la relación es por coincidencia
  de tiempo, lugar y monto, no un cruce directo
- Para actualizar: la auditoría de la Cuenta Pública 2025 (se publica en 2026)

## ied_revision_durango.csv

- Fuente: `src/durango/analisis/ied_revision.py` (`make analisis`), con `ied_entidad_tipo.csv` e `ied_entidad_sector.csv`
- Variables: `entidad` (Durango, vecinos y Nacional), `anio`, `original_mdd` (IED publicada al cierre del 4T de ese año),
  `actualizada_mdd` (último corte), `revision_mdd`, `pct_nacional`, `mineria_mdd` (SCIAN 21, actualizada)
- Método de la SE (síntesis metodológica): desde 2015 la IED se asigna a la entidad por la presencia operativa de la
  empresa (reporte de la empresa o análisis de la SE), no por su domicilio. Las cifras se revisan en cada informe
  trimestral desde 1999

## censos_economicos.csv

- Fuente: INEGI, Censos Económicos 2024 y 2019, conjuntos de datos abiertos homologados a SCIAN 2023
  (https://www.inegi.org.mx/programas/ce/2024/#datos_abiertos). `make censos` y `make clean`.
- Corte: censo 2024 (año de referencia 2023) y censo 2019 (2018). Durango y sus 39 municipios, y el país.
- Variables: `censo`, `cvegeo` ("00" país, "10" estado, 5 dígitos municipio), `area`, `nivel` (total, sector,
  subsector, rama; los municipios llegan a subsector), `codigo` SCIAN, `actividad`, `ue`, `personal_ocupado`,
  `personal_remunerado`, y en millones de pesos corrientes `remuneraciones`, `produccion_bruta`, `valor_agregado`
  (valor agregado censal bruto), `formacion_capital`, `activos_fijos`. Solo la suma de estratos de tamaño.
- Ojo: las celdas vacías son confidenciales (pocas empresas), no ceros. El sector 11 del censo solo cubre pesca y
  acuicultura. La reforma de subcontratación de 2021 movió personal del sector 56 a los sectores que contratan.

## censos_resumen.csv, censos_sectores.csv, censos_municipios.csv

- Fuente: `src/durango/analisis/censos.py` (`make analisis`). Montos en millones de pesos de 2023 (INPC promedio anual).
- `censos_resumen`: Durango, Nacional y Nacional sin petróleo (sin SCIAN 211), 2018 contra 2023: unidades, personal
  ocupado, valor agregado, formación de capital, valor agregado por ocupado y remuneración media (miles de pesos).
- `censos_sectores`: por sector, peso en Durango, coeficiente de localización (`cl_va`, `cl_po`) y cambio real.
- `censos_municipios`: por municipio, empleo y valor agregado 2018 y 2023, productividad, remuneración media,
  sector principal (o "no publicado" si lo confidencial pesa más), `vigilar` y `motivo`.
- Ojo con la formación de capital: en 2018 un solo renglón (comercio al por mayor de materias primas para la
  industria, SCIAN 4342) registró 7,349 mdp corrientes en Durango; sin él, la caída de 2018 a 2023 es de 14%, no de 71%.

## oportunidades_subsector.csv y censos_shift_share.csv

- Fuente: `src/durango/analisis/oportunidades.py` (`make analisis`), con `censos_economicos.csv`.
- `oportunidades_subsector`: subsectores con 1,000 ocupados o más en Durango. `cl` = coeficiente de localización del
  empleo (>1 = especializado); `ventaja_pp` = crecimiento del empleo 2018–2023 en Durango menos el del país en el mismo
  subsector; `cuadrante` (motor, en_riesgo, emergente, rezagado); `productividad_rel` y `remuneracion_rel` contra el
  subsector nacional; `productividad_rel_rama` y `remuneracion_rel_rama` rama contra rama, ponderadas por el empleo de
  Durango (la medida que se cita; `cobertura_rama` = % del empleo en ramas publicadas); `comerciable`.
- `censos_shift_share`: cambio del empleo 2018–2023 por sector y total = efecto nacional + estructura + competitivo.
  Suma solo subsectores publicados (cobertura en `cobertura_pct`).

## fichas_municipales.csv

- Fuente: `src/durango/analisis/fichas.py` (`make analisis`). Junta, para los 39 municipios, CONAPO (población 2025,
  cambio 2020–2025, % de 65 y más), IMSS (puestos del último mes, cambio anual, tendencia, salario diario y puestos
  por cada 100 personas de 15 a 64), Censos Económicos (`censo_*`), remesas (últimos 4 trimestres y por habitante),
  finanzas municipales (% de ingresos propios, % de inversión), sequía (meses en sequía en 24 meses; contexto) y
  ganadería (valor de producción).
- `alertas` y `n_alertas`: empleo formal debajo de su tendencia; motivos de los censos; remesas −10% o peor en un
  año (solo con 1 mdd o más); menos de 5% de ingresos propios; CONAPO proyecta que pierde población.
- Las láminas están en `figures/fichas/ficha_{cvegeo}_{municipio}.{svg,png}` (`make figures`). Con menos de 50
  puestos IMSS no se dibuja la serie ni se reporta el cambio anual.

## Regiones (constante `REGIONES` en `src/durango/config.py`)

- Fuente: INAFED, *Enciclopedia de los Municipios y Delegaciones de México, Estado de Durango*, sección
  "Regionalización" (http://www.inafed.gob.mx/work/enciclopedia/EMM10durango/regionalizacion.html; consultada el
  21 dic. 2026 en la copia de web.archive.org porque el sitio no responde). Los documentos de regionalización de la
  Secretaría de Planeación estatal no estaban disponibles en línea en esa fecha.
- Tres regiones: Semidesierto (12 municipios, incluye La Laguna), Valles (17) y Sierra (10). El INAFED describe
  también la región de las Quebradas, pero no le asigna ningún municipio completo; los municipios que toca están, al
  menos en parte, en la Sierra, y aquí se cuentan en ella. Durango, Ocampo y San Bernardo tienen parte en la Sierra,
  pero el INAFED los lista completos en los Valles.
- Uso: municipios comparables de la web (`comparables_municipios.csv`).

## comparables_municipios.csv

- Fuente: `src/durango/analisis/comparables.py` (`make analisis`), con la población CONAPO 2025 de
  `fichas_municipales.csv` y las regiones de `REGIONES`.
- Regla: municipios de la misma región con población entre la mitad y el doble; si son menos de tres, se completa
  con los más cercanos en tamaño (|log(pob_j / pob_i)|) de cualquier región. Máximo cinco.
- Variables: `cvegeo`, `comparable_cvegeo`, `orden` (1 = el más parecido), `misma_region`.
- Uso: sección "Desempeño reciente" de las páginas municipales de la web.

## oportunidades_municipio.csv

- Fuente: `src/durango/analisis/oportunidades_municipal.py` (`make analisis`), con `censos_economicos.csv` e
  `imss_ramas_mensual.parquet`.
- Mismo método que `oportunidades_subsector`, con el estado como referencia: `cl` = participación de la actividad en
  el empleo del municipio entre su participación en el estado; `ventaja_pp` = crecimiento del municipio menos el del
  estado en la misma actividad; `cuadrante` (motor, en_riesgo, emergente, rezagado).
- `fuente = "censos"`: subsectores con personal ocupado publicado en 2018 y 2023 y 100 o más en 2023; solo
  municipios con 5 subsectores o más (12 municipios). `periodo = "2018–2023"`.
- `fuente = "imss"`, para el resto: puestos afiliados (`ta_ajustada`), promedio de los últimos 12 meses contra los
  12 anteriores; ramas con 20 puestos o más en promedio; solo municipios con 3 ramas o más (13 municipios). Solo
  empleo formal.
- 14 municipios no tienen datos suficientes con ninguna de las dos fuentes y no aparecen.
- Variables: `cvegeo, fuente, codigo, actividad, empleo, cl, crec_mun_pct, crec_estado_pct, ventaja_pp, cuadrante,
  periodo`.

## durango_municipios.topo.json

- Fuente: INEGI, Marco Geoestadístico (diciembre de 2025), servicio web `wscatgeo`
  (https://gaia.inegi.org.mx/wscatgeo/v2/geo/mgem/10). `make marco-geo` baja el GeoJSON a `data/raw/marco_geo/` y
  `make mapa` lo simplifica con mapshaper (8% de los vértices, sin perder municipios) a TopoJSON.
- Objeto `municipios`, 39 geometrías con `cvegeo` (5 dígitos) y `nombre`. Coordenadas geográficas (WGS84).
- Uso: mapas de la web. No sirve para medir áreas (está simplificado).

## precios_*.csv (precios e inflación)

- Se generan con `make precios` (`src/durango/extract/precios.py`, `clean/precios.py`, `analisis/precios.py`).
  Todas las variaciones son anuales, contra el mismo mes o quincena del año anterior.
- Fuentes: INEGI, INPC (tabulados predefinidos, base 2.ª quincena de julio de 2018 con ponderadores de 2024; sin
  token); INEGI, líneas de pobreza por ingresos (boletín mensual en PDF, cifras nacionales); Banxico, Encuesta sobre
  las Expectativas de los Especialistas en Economía del Sector Privado (dic. 2026); IMSS, puestos afiliados;
  CONASAMI, salario mínimo 2027 (DOF, 21 dic. 2026).
- Corte: INPC de noviembre de 2026 y de la 1.ª quincena de diciembre de 2026; IMSS de noviembre de 2026.
- `precios_inflacion_ciudades.csv`: `periodicidad` (mensual, quincenal), `periodo`, `ciudad` (55 ciudades y
  Nacional), `serie_inegi`, `var_anual_pct`, `var_periodo_pct`, `var_acumulada_pct`, `lugar` (1 = la mayor
  inflación anual), `n_ciudades`.
- `precios_componentes_nacional.csv`: `periodo`, `clasificacion` (componentes u objeto del gasto), `orden`,
  `nivel`, `concepto`, `var_anual_pct`, `incidencia_mensual_pp`. Solo nacional.
- `precios_genericos_nacional.csv`: los diez genéricos de mayor incidencia mensual en cuatro componentes, con
  `var_anual_pct`. Solo nacional.
- `precios_canasta.csv`: `linea` (canasta alimentaria, línea de pobreza por ingresos), `ambito` (urbano, rural),
  pesos por persona al mes de nov. 2025 y nov. 2026, `var_anual_pct`.
- `precios_expectativas.csv`: medianas de la encuesta de Banxico para el cierre de 2026 y de 2027, general y
  subyacente, y las de la encuesta previa.
- `precios_salarios.csv`: salario diario promedio IMSS del estado (sin el alta agrícola de Gómez Palacio de nov.
  2026) y salario mínimo, con cambio nominal y real.
- `precios_salarios_municipio.csv`: salario diario promedio IMSS por municipio, cambio nominal y real, ciudad del
  INPC usada (Durango; Torreón para Gómez Palacio y Lerdo) y `vigilar`. La web muestra solo municipios con al menos
  1,000 puestos.
- Pendiente: desglose por componente de la ciudad de Durango y precios de gasolina y gas LP (CNE).

## web/static/datos/ (datos de la web)

- Fuente: `src/durango/web/exportar.py` (`make web-datos`). Edición congelada: solo se regenera a propósito; la
  construcción de la web no lo llama.
- `municipios.json` (lista de los 39 con `slug`, región y población), `municipio/{slug}.json` (seis indicadores con
  valor estatal, comparables, serie mensual IMSS, alertas, sector principal y matriz), `estado/oportunidades.json`
  (matriz estatal), `estado/precios.json` (precios e inflación), `portada.json` (cifra titular, elegida en `CIFRA_PORTADA`) y `mapa.topo.json`.
- Empleo formal: el total estatal y Gómez Palacio se muestran sin el alta agrícola de nov. 2026 (registro único).
  Municipios con menos de 50 puestos IMSS: sin cambio anual ni serie.
- Valores estatales: puestos por cada 100 y remesas por habitante son la suma de los municipios; valor agregado por
  persona ocupada sale del total estatal de los Censos 2024 (383.7 miles de pesos).

## referencias.csv (captura manual)

- Base de referencias del reporte: datos oficiales, documentos oficiales, reportes, literatura académica y prensa.
- Variables: `id`, `tipo` (dato, oficial, reporte, academica, prensa, secundaria), `autor`, `anio`, `titulo`, `medio`,
  `url`, `secciones` (secciones del índice separadas por `;`; `met` = anexo metodológico) y `estado` (usada, citar, por
  leer, por consultar, por verificar).
- Se actualiza a mano cada vez que se usa una fuente nueva. Alimenta la bibliografía de la nota en LaTeX.
