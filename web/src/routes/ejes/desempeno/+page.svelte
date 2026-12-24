<script lang="ts">
	import { resolve } from '$app/paths';
	import Scrolly from '#lib/Scrolly.svelte';
	import Aportaciones from '#lib/graficas/Aportaciones.svelte';
	import { conSigno } from '#lib/textos.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	const d = $derived(data.eje);
	const g = (nombre: string) => d.grupos.find((x) => x.grupo === nombre)!;
	const pp = (v: number) => `${Math.abs(v).toLocaleString('es-MX', { maximumFractionDigits: 1, minimumFractionDigits: 1 })} puntos`;
	const pct = (v: number) => `${Math.abs(v).toLocaleString('es-MX', { maximumFractionDigits: 1, minimumFractionDigits: 1 })}%`;
	let paso = $state(0);

	const RESALTE: (string[] | null)[] = [
		null,
		['Construcción'],
		['Minería'],
		['Industria alimentaria', 'Industria de la madera', 'Maquinaria y equipo de transporte'],
		['Agropecuario y forestal']
	];
	const pasos = $derived([
		{
			titulo: `En ${d.anio}, el PIB de Durango cayó ${pct(d.total.durango)}`,
			texto: `En el mismo año, el del país creció ${pct(d.total.pais)}. Cada barra indica cuántos puntos porcentuales sumó o restó cada actividad al cambio del PIB de Durango; el círculo indica la aportación de la misma actividad en el país.`
		},
		{
			titulo: 'La construcción explica la mayor parte de la caída',
			texto: `Restó ${pp(g('Construcción').durango)} al PIB de Durango, frente a ${pp(g('Construcción').pais)} en el país. Su caída coincide con el fin de las obras de agua de 2024, que se analizan en el eje de factores internos.`
		},
		{
			titulo: 'La minería también restó',
			texto: `Restó ${pp(g('Minería').durango)} al PIB del estado y ${pp(g('Minería').pais)} al del país. La producción de plata y oro de Durango cae desde 2022.`
		},
		{
			titulo: 'La manufactura cayó, sobre todo en alimentos',
			texto: `La industria alimentaria restó ${pp(g('Industria alimentaria').durango)} en Durango, mientras en el país sumó ${pp(g('Industria alimentaria').pais)}. La madera y el equipo de transporte cayeron, como en todo México.`
		},
		{
			titulo: 'El campo compensó una parte',
			texto: `Las actividades agropecuarias y forestales sumaron ${pp(g('Agropecuario y forestal').durango)}, frente a ${pp(g('Agropecuario y forestal').pais)} en el país.`
		}
	]);
	const e = $derived(d.estimacion_2026);
</script>

<svelte:head>
	<title>Desempeño de la economía · Durango en Números 2027</title>
	<meta name="description" content="Crecimiento del PIB de Durango frente al país y las actividades que explican su caída en 2025." />
</svelte:head>

<article class="contenedor pagina-eje">
	<p class="etiqueta eje">Eje del diagnóstico</p>
	<h1>Desempeño de la economía</h1>
	<p class="titular">
		<strong>Durango gana terreno en empleo y lo pierde en lo que ese empleo produce.</strong> Para 2026 se estima un
		crecimiento de {conSigno(e.durango, 1)}%, frente a {conSigno(e.pais, 1)}% del país: insuficiente para recuperar la
		caída de {d.anio}.
	</p>
	<p class="fuente">
		Estimación propia con el ITAEE y el PIB trimestral del INEGI; con otros supuestos, el rango va de
		{conSigno(e.baja, 1)}% a {conSigno(e.alta, 1)}%.
	</p>

	<Scrolly {pasos} bind:paso>
		{#snippet grafica()}
			<p class="etiqueta">Aportación al cambio del PIB de Durango en {d.anio}, puntos porcentuales</p>
			<Aportaciones grupos={d.grupos} resaltar={RESALTE[paso]} />
			<p class="fuente">Fuente: elaboración propia con datos del INEGI, PIB por entidad federativa. Corte: {d.anio} (cifras preliminares).</p>
		{/snippet}
	</Scrolly>

	<h2>El problema no es la demanda, es el valor</h2>
	<p>
		El comercio al por menor creció 2.7% en 2025, más que el 2.2% del país. Según la ENOE, en 2025 el número de
		personas ocupadas creció 3.3%, contra 0.1% en el país.
	</p>
	<p>
		Con 3.3% más trabajadores y 2.0% menos PIB, cada persona ocupada produjo 5.1% menos en 2025, mientras en el país
		produjo 0.7% más. Cada trabajador de Durango genera unos 356 mil pesos al año a precios de 2018, 90% de lo que
		genera uno en el país sin contar el petróleo; en 2024 era 95%.
	</p>
	<p class="fuente">
		Fuentes: INEGI, PIB por entidad federativa y por actividad (2025, preliminar) y Encuesta Nacional de Ocupación y
		Empleo (ENOE). Corte: 2025.
	</p>

	<p>
		Lo que cae en todo el país responde a <a href={resolve('/ejes/choques')}>choques externos</a>: no puede evitarse
		desde el estado, pero sus efectos pueden amortiguarse. Lo que cae más en Durango depende de
		<a href={resolve('/ejes/internos')}>factores internos</a> y puede corregirse.
	</p>

	<section class="cierre">
		<p>El análisis completo estará en el reporte Durango en Números 2027.</p>
	</section>
</article>
