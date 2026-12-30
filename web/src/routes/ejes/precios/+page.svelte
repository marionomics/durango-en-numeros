<script lang="ts">
	import { resolve } from '$app/paths';
	import CifraClave from '#lib/CifraClave.svelte';
	import Franja from '#lib/graficas/Franja.svelte';
	import BarrasSimples from '#lib/graficas/BarrasSimples.svelte';
	import { conSigno } from '#lib/textos.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	const p = $derived(data.eje);
	const men = $derived(p.mensual);
	const qui = $derived(p.quincenal);
	const s = $derived(p.salarios);
	const e = $derived(p.expectativas);
	const d = $derived(p.destacados);

	const num = (v: number, dec = 1) => v.toLocaleString('es-MX', { minimumFractionDigits: dec, maximumFractionDigits: dec });
	const pesos = (v: number, dec = 2) => `$${num(v, dec)}`;
	const canasta = (linea: string, ambito: string) => p.canasta.find((c) => c.linea === linea && c.ambito === ambito)!;
	const urbana = $derived(canasta('Canasta alimentaria', 'Urbano'));
	const rural = $derived(canasta('Canasta alimentaria', 'Rural'));
	const pobrezaUrbana = $derived(canasta('Línea de pobreza por ingresos', 'Urbano'));

	const ciudades = $derived(p.ciudades.map((c) => ({ nombre: c.ciudad, v: c.v })));
	const municipios = $derived(p.municipios.map((m) => ({ nombre: m.municipio, v: m.real })));
	const vigilar = $derived(p.municipios.filter((m) => m.vigilar));
	const masAlto = $derived(p.municipios[p.municipios.length - 1]);
</script>

<svelte:head>
	<title>Precios e inflación en Durango · Durango en Números 2027</title>
	<meta
		name="description"
		content="Cuánto subieron los precios en Durango, cómo afecta a las familias y qué se espera para 2027."
	/>
</svelte:head>

<article class="contenedor pagina-eje">
	<p class="etiqueta eje">Eje del diagnóstico</p>
	<h1>Precios e inflación en Durango</h1>
	<p class="titular">
		<strong>Los precios en la ciudad de Durango subieron {num(men.durango, 2)}% en un año</strong>, casi lo mismo que
		en el país. Los alimentos frescos subieron mucho más. Los salarios formales crecieron por encima de la inflación,
		pero no en todos los municipios.
	</p>

	<h2>La inflación en Durango está cerca del promedio nacional</h2>
	<CifraClave
		cifra="{num(men.durango, 2)}%"
		texto="Inflación anual en la ciudad de Durango, {men.periodo}"
		fuente="INEGI, Índice Nacional de Precios al Consumidor (INPC). En el país: {num(men.pais, 2)}%."
	/>
	<p>
		El INEGI mide los precios en {men.n_ciudades} ciudades. Durango ocupa el lugar {men.lugar_durango}, ordenadas de
		mayor a menor inflación. La ciudad con la inflación más alta registró {num(ciudades[ciudades.length - 1].v)}% y la
		más baja {num(ciudades[0].v)}%.
	</p>
	<Franja
		valores={ciudades}
		resaltado="Durango, Dgo."
		etiquetaResaltado="Durango"
		referencia={{ nombre: 'País', v: men.pais }}
		unidad="%"
		decimales={2}
		descripcion="Inflación anual de {men.n_ciudades} ciudades en {men.periodo}. Durango registra {num(men.durango, 2)}% y el país {num(men.pais, 2)}%."
	/>
	<p class="fuente">
		Cada línea es una ciudad. Fuente: INEGI, INPC por ciudad. Corte: {men.periodo}.
	</p>
	<p>
		El dato más reciente es de la {qui.periodo}. En esa quincena, la inflación anual fue de {num(qui.durango, 2)}% en
		Durango y de {num(qui.pais, 2)}% en el país. Durango quedó en el lugar {qui.lugar_durango} de {qui.n_ciudades}.
	</p>
	<p>
		El INEGI no mide por separado a Gómez Palacio ni a Lerdo. La ciudad más cercana con índice propio es Torreón, con
		{num(men.torreon, 2)}% en {men.periodo}.
	</p>
	<p class="fuente">Fuente: INEGI, INPC quincenal y mensual por ciudad. Corte: {p.corte.replace('INPC, ', '')}.</p>

	<h2>Los alimentos frescos fueron lo que más subió</h2>
	<CifraClave
		cifra="{conSigno(p.componentes[0].v, 1)}%"
		texto="Cambio anual del precio de las frutas y verduras en el país, {men.periodo}"
		fuente="INEGI, INPC por componentes. Inflación general: {num(men.pais, 2)}%."
	/>
	<p>
		El jitomate subió {num(d['Jitomate'])}%, el tomate verde {num(d['Tomate verde'])}% y el chile poblano
		{num(d['Chile poblano'])}%.
	</p>
	<p>
		Otros bajaron o casi no cambiaron. El huevo bajó {num(Math.abs(d['Huevo']))}%. El pollo subió
		{num(d['Pollo'])}% y la carne de res {num(d['Carne de res'])}%.
	</p>
	<p>
		Fuera de los alimentos, los energéticos subieron {num(p.componentes.find((c) => c.nombre === 'Energéticos')!.v)}%,
		menos que la inflación general. Los servicios subieron
		{num(p.componentes.find((c) => c.nombre === 'Servicios')!.v)}%. Entre ellos destacan las fondas y taquerías, con
		{num(d['Loncherías, fondas, torterías y taquerías'])}%, y el seguro de automóvil, con
		{num(d['Seguro de automóvil'])}%.
	</p>
	<BarrasSimples
		filas={p.componentes}
		referencia={{ nombre: `Inflación general del país, ${num(men.pais, 2)}%`, v: men.pais }}
		descripcion="Cambio anual de precios por grupo en el país, {men.periodo}. Frutas y verduras {num(p.componentes[0].v)}%, carnes, huevo y leche {num(p.componentes[p.componentes.length - 1].v)}%."
	/>
	<p class="fuente">
		Cifras nacionales. El INEGI publica el desglose por ciudad en otra serie, que se incorporará en una actualización.
		Fuente: INEGI, INPC por componentes y por producto. Corte: {men.periodo}.
	</p>

	<h2>La comida subió más que el resto de los precios</h2>
	<CifraClave
		cifra="{conSigno(urbana.var, 1)}%"
		texto="Cambio anual del costo de la canasta alimentaria urbana, {men.periodo}"
		fuente="INEGI, líneas de pobreza por ingresos. Cifra nacional, por persona al mes."
	/>
	<p>
		La canasta alimentaria es el costo de los alimentos básicos que necesita una persona en un mes. En las ciudades
		cuesta {pesos(urbana.pesos)}. Hace un año costaba {pesos(urbana.pesos_hace_un_anio)}.
	</p>
	<p>
		En las zonas rurales cuesta {pesos(rural.pesos)} y subió {num(rural.var)}%. En ambos casos subió más que la
		inflación general.
	</p>
	<p>
		Para una familia urbana de {p.familia.personas} personas, la canasta alimentaria cuesta
		{pesos(p.familia.canasta)} al mes. Esa cantidad equivale a {num(p.familia.pct_minimo, 0)}% del salario mínimo
		mensual de 2027, de {pesos(s.minimo.mensual)}. Si en el hogar solo trabaja una persona con salario mínimo, casi
		todo su ingreso se destina a comer.
	</p>
	<p>
		La línea de pobreza urbana, que suma la comida y otros gastos básicos como transporte, salud y vivienda, es de
		{pesos(pobrezaUrbana.pesos)} por persona al mes y subió {num(pobrezaUrbana.var)}%.
	</p>
	<p class="fuente">
		Fuente: INEGI, valor mensual de las líneas de pobreza por ingresos (cifras nacionales, sin desglose por estado).
		Corte: {men.periodo}. Salario mínimo: Comisión Nacional de los Salarios Mínimos, vigente desde el 1 de enero de 2027.
	</p>

	<h2>Los salarios formales crecieron más que los precios</h2>
	<CifraClave
		cifra="{conSigno(s.imss.real, 1)}%"
		texto="Aumento del salario promedio de los trabajadores formales de Durango, descontada la inflación"
		fuente="IMSS, salario diario de cotización, e INEGI, INPC. Corte: {s.mes}."
	/>
	<p>
		El salario diario promedio de los trabajadores afiliados al IMSS en Durango pasó de {pesos(s.imss.ini, 0)} a
		{pesos(s.imss.fin, 0)} en un año. Es un aumento de {num(s.imss.nominal)}%. Descontada la inflación de
		{num(s.imss.inflacion, 2)}%, el aumento real es de {num(s.imss.real)}%.
	</p>
	<p>
		El salario mínimo sube {num(s.minimo.var)}% en 2027, de {pesos(s.minimo.anterior)} a {pesos(s.minimo.nuevo)}
		diarios. Si la inflación de 2027 resulta como esperan los analistas, el aumento real sería de
		{num(s.minimo.real_esperado)}%.
	</p>
	<p>
		Estas cifras corresponden al empleo formal. Más de la mitad de los trabajadores de Durango son informales. Si se
		cuenta a todos los trabajadores, formales e informales, el ingreso laboral mediano creció 1.2% real en el último
		año. En el país creció 4.4%.
	</p>
	<p class="fuente">
		Se excluye el alta agrícola de Gómez Palacio de noviembre de 2026, un registro atípico. Fuentes: IMSS, puestos
		de trabajo afiliados (promedio del estado, {s.mes}). Comisión Nacional de los Salarios
		Mínimos. INEGI, Encuesta Nacional de Ocupación y Empleo (ENOE), promedio del cuarto trimestre de 2025 al tercero
		de 2026.
	</p>

	<h3>Por municipio</h3>
	<p>
		El salario real no creció igual en todo el estado. En {masAlto.municipio} subió {num(masAlto.real)}%.
		{#if vigilar.length}
			En {vigilar.map((m) => m.municipio).join(' y ')} bajó
			{vigilar.map((m) => `${num(Math.abs(m.real))}%`).join(' y ')}, por lo que {vigilar.length > 1
				? 'son municipios a vigilar'
				: 'es un municipio a vigilar'}.
		{/if}
	</p>
	<BarrasSimples
		filas={municipios}
		referencia={{ nombre: `Promedio del estado, ${conSigno(s.imss.real, 1)}%`, v: s.imss.real }}
		descripcion="Cambio anual real del salario diario promedio de los trabajadores formales, por municipio, {s.mes}."
	/>
	<p class="fuente">
		Municipios con al menos 1,000 puestos afiliados. En municipios con menos puestos, el promedio cambia mucho de un
		mes a otro. Se descuenta la inflación de la ciudad de Durango, y la de Torreón para Gómez Palacio y Lerdo. Fuera
		de esas ciudades es una aproximación, porque el INEGI no mide los precios en otros municipios. Fuente: IMSS, puestos de trabajo afiliados, e INEGI,
		INPC. Corte: {s.mes}.
	</p>

	<h2>Qué esperar en 2027</h2>
	<CifraClave
		cifra="{num(e.general_2027, 2)}%"
		texto="Inflación que esperan los analistas para el cierre de 2027"
		fuente="Banco de México, Encuesta sobre las Expectativas de los Especialistas en Economía del Sector Privado, {e.encuesta}."
	/>
	<p>
		Los analistas que consulta el Banco de México esperan que la inflación de 2026 cierre en {num(e.general_2026, 2)}%
		y que baje un poco en 2027, a {num(e.general_2027, 2)}%. Esa cifra sigue por encima de la meta del Banco de México,
		de 3%.
	</p>
	<p>
		La inflación de los alimentos frescos cambia mucho de un mes a otro y depende del clima y de las cosechas. Por eso,
		para las familias de menores ingresos el riesgo es mayor que lo que indica el promedio.
	</p>
	<p class="fuente">Fuente: Banco de México, encuesta de {e.encuesta} (mediana de las respuestas).</p>

	<h2>Cómo proteger el ingreso de las familias</h2>
	<ul class="propuestas">
		<li>
			<strong>Formalizar el empleo.</strong> Los salarios formales crecieron {num(s.imss.real)}% por encima de la
			inflación. El ingreso mediano de todos los trabajadores, incluidos los informales, creció solo 1.2%. El empleo
			formal protege mejor el ingreso frente a los precios.
		</li>
		<li>
			<strong>Acercar la producción local a los mercados.</strong> Los alimentos frescos explican buena parte del alza.
			Mejorar el abasto y la venta directa de productores de Durango en mercados y centrales de abasto puede reducir el
			costo para las familias.
		</li>
		<li>
			<strong>Atender a los municipios donde el salario real bajó.</strong>
			{#if vigilar.length}{vigilar.map((m) => m.municipio).join(' y ')} requiere seguimiento.{/if} Los programas
			de empleo y capacitación deben llegar primero ahí.
		</li>
		<li>
			<strong>Medir los precios en La Laguna.</strong> El INEGI no tiene un índice propio para Gómez Palacio y Lerdo.
			Conviene pedir que se incorporen o, mientras tanto, dar seguimiento local a los precios de la canasta.
		</li>
	</ul>
	<p class="fuente">
		Los precios de la gasolina y del gas LP en Durango se incorporarán con datos de la Comisión Nacional de Energía.
	</p>

	<section class="cierre">
		<p>
			Este tema se integra a las <a href={resolve('/ejes/propuestas')}>propuestas</a> del reporte. El análisis
			completo estará en el reporte Durango en Números 2027.
		</p>
	</section>
</article>

<style>
	h3 { font-size: 1.05rem; margin: 2rem 0 0.4rem; }
	.propuestas { padding-left: 1.1rem; }
	.propuestas li { margin-bottom: 0.8rem; }
</style>
