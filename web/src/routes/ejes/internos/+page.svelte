<script lang="ts">
	import { resolve } from '$app/paths';
	import Scrolly from '#lib/Scrolly.svelte';
	import Lineas from '#lib/graficas/Lineas.svelte';
	import { conSigno } from '#lib/textos.js';
	import type { Serie } from '#lib/series.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	const i = $derived(data.eje);
	const k = $derived(i.construccion);
	const f = $derived(i.finanzas);
	let paso = $state(0);
	const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
	const periodo = $derived(`enero a ${MESES[k.meses - 1]}`);
	const ent = (v: number) => v.toLocaleString('es-MX');

	const obra = $derived([
		{ nombre: 'Pública', puntos: k.series.publico, rol: 'principal' },
		{ nombre: 'Privada', puntos: k.series.privado, rol: 'comparacion' }
	] as Serie[]);
	const gasto = $derived([
		{ nombre: 'Intereses', puntos: f.series.intereses, rol: 'principal' },
		{ nombre: 'Inversión', puntos: f.series.inversion, rol: 'comparacion' }
	] as Serie[]);

	const pasos = $derived([
		{
			titulo: 'La construcción explicó casi todo el crecimiento de 2024',
			texto: 'En 2024 el PIB de Durango creció 5.8%, y 4.3 de esos puntos los aportó la construcción, que ese año creció 53.6%, frente a 3.2% en el país.'
		},
		{
			titulo: 'El impulso provino de la obra pública de agua',
			texto: '74% del aumento correspondió a obras de agua, riego y saneamiento. Ese crecimiento coincide en tiempo, lugar y monto con Agua Saludable para La Laguna, una obra federal.'
		},
		{
			titulo: 'Al concluir la obra, la construcción cayó',
			texto: `De ${periodo} de ${k.anio}, el valor de la construcción en Durango cambió ${conSigno(k.total_anual.durango, 0)}% frente al mismo periodo del año anterior; en el país, ${conSigno(k.total_anual.pais, 1)}%.`
		},
		{
			titulo: 'Detrás hay una caída de fondo en la obra privada',
			texto: `La obra privada vale ${Math.abs(k.privado_vs_2018.durango)}% menos que en 2018, contra ${Math.abs(k.privado_vs_2018.pais)}% menos en el país. Con la obra privada a la baja, solo la inversión pública podría compensar.`
		},
		{
			titulo: `Desde ${f.cruce}, el estado paga más intereses que lo que invierte`,
			texto: `En ${f.anio}, los intereses de la deuda estatal sumaron ${ent(f.ultimo.intereses_mdp)} millones de pesos y la inversión pública, ${ent(f.ultimo.inversion_mdp)} millones. La inversión pasó de ${f.ultimo.pct_inversion_2010}% del gasto en 2010 a ${f.ultimo.pct_inversion}% en ${f.anio}.`
		},
		{
			titulo: 'Con poco margen fiscal, los incentivos deben pagarse por tramos',
			texto: 'Conviene entregar los incentivos a nuevas inversiones conforme el IMSS registre los empleos prometidos y recuperarlos si no llegan. Así el estado solo paga por la inversión que efectivamente se materializa.'
		}
	]);
	const enFinanzas = $derived(paso >= 4);
</script>

<svelte:head>
	<title>Factores internos · Durango en Números 2027</title>
	<meta name="description" content="Construcción, inversión, informalidad y finanzas públicas: los factores internos de la economía de Durango." />
</svelte:head>

<article class="contenedor pagina-eje">
	<p class="etiqueta eje">Eje del diagnóstico</p>
	<h1>Factores internos</h1>
	<p class="titular">
		<strong>Construcción, inversión, informalidad y finanzas públicas</strong> muestran un deterioro mayor en
		Durango que en el resto del país. En ellos, el gobierno estatal tiene más margen de acción que frente a los
		choques externos.
	</p>

	<Scrolly {pasos} bind:paso>
		{#snippet grafica()}
			{#if enFinanzas}
				<Lineas series={gasto} titulo="Intereses de la deuda e inversión pública" unidad={f.unidad} alto={240} />
				<p class="fuente">Fuente: {f.fuente}. Corte: {f.anio} (cifras preliminares en los años recientes).</p>
			{:else}
				<Lineas series={obra} titulo="Valor de la construcción por sector contratante" unidad={k.unidad} alto={240} decimales={2} />
				<p class="fuente">Fuente: {k.fuente}. Corte: {periodo} de {k.anio}.</p>
			{/if}
		{/snippet}
	</Scrolly>

	<h2>La inversión anunciada todavía no llega</h2>
	<p>
		En septiembre de 2025, el gobierno estatal anunció 28 inversiones por 4,170 millones de dólares, con 16,373
		empleos directos. La inversión extranjera nueva registrada fue cero en 2024 y cero en 2025. De agosto de 2025 a
		noviembre de 2026, el empleo formal en manufactura creció en 3,787 puestos. En Lerdo se anunciaron 1,350 empleos y
		la manufactura perdió 242 puestos; en Mapimí se anunciaron 600 y hubo 4 nuevos.
	</p>
	<p>
		La caída de la inversión extranjera tiene dos matices: es sobre todo minera y la comparten todos los estados
		mineros, y en 2026 la reinversión de las empresas ya instaladas repunta, con 114 millones de dólares de enero a
		junio, casi el doble que en todo 2025.
	</p>
	<p class="fuente">
		Fuentes: Secretaría de Economía, Registro Nacional de Inversiones Extranjeras (cifras actualizadas, 2026: enero a
		junio); IMSS, puestos de trabajo afiliados (noviembre de 2026); anuncios del gobierno del estado.
	</p>

	<h2>El empleo formal y la informalidad suben</h2>
	<p>
		La informalidad promedió 55.3% en el último año, contra 51.1% un año antes, y ya supera el 55.0% del país. El
		empleo formal también creció, pero el informal crece más rápido. En la manufactura, la informalidad pasó de 29% a
		35%, mientras en el país se mantuvo en 36%. El ingreso laboral mediano real subió 1.2% en Durango y 4.4% en el
		país.
	</p>
	<p class="fuente">
		Fuente: INEGI, Encuesta Nacional de Ocupación y Empleo (ENOE). Promedio del cuarto trimestre de 2025 al tercero de
		2026, contra los cuatro trimestres previos.
	</p>
	<div class="recuadro">
		<p><strong>Gómez Palacio y el 9.9%.</strong></p>
		<p>
			En noviembre de 2026, el empleo formal de Durango creció 9.9% anual, el tercer lugar del país. De los 29,913
			puestos nuevos desde diciembre de 2025, 14,380 son empleos agrícolas en Gómez Palacio, y 13,750 se registraron en
			un solo mes en patrones de más de mil trabajadores. Sin esos puestos, el empleo formal crece 4.5% anual: sigue
			por encima de su tendencia de 1.7%, pero es menos de la mitad del 9.9% oficial.
		</p>
		<p class="fuente">Fuente: IMSS, puestos de trabajo afiliados. Corte: noviembre de 2026.</p>
	</div>

	<section class="cierre">
		<p>
			Estos factores dan lugar a las <a href={resolve('/ejes/propuestas')}>propuestas</a> del reporte. El análisis
			completo estará en el reporte Durango en Números 2027.
		</p>
	</section>
</article>
