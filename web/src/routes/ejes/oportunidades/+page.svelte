<script lang="ts">
	import { resolve } from '$app/paths';
	import Scrolly from '#lib/Scrolly.svelte';
	import Matriz from '#lib/graficas/Matriz.svelte';
	import type { Punto } from '#lib/datos.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	const c = $derived(data.op.conteo);
	let paso = $state(0);
	const RESALTE: (Punto['cuadrante'] | null)[] = [null, 'motor', 'en_riesgo', 'emergente', 'rezagado'];
	const pasos = $derived([
		{
			titulo: 'Cómo se lee la matriz',
			texto: `Cada círculo es un subsector con ${data.op.min_po.toLocaleString('es-MX')} personas ocupadas o más en Durango; su tamaño indica el empleo. Hacia la derecha, Durango está más especializado que el país en ese subsector. Hacia arriba, su empleo creció más que en el país entre 2018 y 2023.`
		},
		{
			titulo: `Motores: ${c.motor} subsectores`,
			texto: 'Durango está especializado en ellos y su empleo crece más que en el país. Son la base sobre la cual conviene construir.'
		},
		{
			titulo: `En riesgo: ${c.en_riesgo} subsectores`,
			texto: 'Durango está especializado en ellos, pero su empleo crece menos que en el país. Es donde el estado puede perder terreno.'
		},
		{
			titulo: `Emergentes: ${c.emergente} subsectores`,
			texto: 'Durango todavía no está especializado en ellos, pero su empleo crece más que en el país. Son las apuestas posibles.'
		},
		{
			titulo: `Rezagados: ${c.rezagado} subsectores`,
			texto: 'Durango no está especializado en ellos y su empleo crece menos que en el país.'
		}
	]);
</script>

<svelte:head>
	<title>Oportunidades de crecimiento · Durango en Números 2027</title>
	<meta name="description" content="Matriz de oportunidades por subsector de la economía de Durango." />
</svelte:head>

<article class="contenedor">
	<p class="etiqueta eje">Eje del diagnóstico</p>
	<h1>Oportunidades de crecimiento</h1>
	<p class="titular">
		<strong>{c.motor} subsectores son motores de crecimiento:</strong> Durango está especializado en ellos y su
		empleo crece más que en el país.
	</p>

	<Scrolly {pasos} bind:paso>
		{#snippet grafica()}
			<Matriz puntos={data.op.puntos} resaltar={RESALTE[paso]} alto={340} etiquetas={3} />
			<p class="fuente">Fuente: INEGI, Censos Económicos 2019 y 2024. Periodo: 2018–2023. Referencia: el país.</p>
		{/snippet}
	</Scrolly>

	<section class="cierre">
		<p>El análisis completo estará en el reporte Durango en Números 2027.</p>
		<p>
			La misma matriz, calculada para cada municipio frente al estado, está en las
			<a href={resolve('/')}>páginas municipales</a>.
		</p>
	</section>
</article>

<style>
	.eje { margin-top: 1.5rem; }
	h1 { font-size: clamp(1.8rem, 8vw, 2.6rem); margin: 0.2rem 0 0.5rem; }
	.titular { font-size: 1.1rem; }
	.cierre { border-top: 2px solid var(--principal); padding-top: 0.75rem; }
</style>
