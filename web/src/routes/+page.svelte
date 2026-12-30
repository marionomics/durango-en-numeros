<script lang="ts">
	import Buscador from '#lib/Buscador.svelte';
	import MapaDurango from '#lib/MapaDurango.svelte';
	import { resolve } from '$app/paths';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	const ejes = [
		{ titulo: 'Desempeño de la economía', ruta: resolve('/ejes/desempeno') },
		{ titulo: 'Choques externos', ruta: resolve('/ejes/choques') },
		{ titulo: 'Factores internos', ruta: resolve('/ejes/internos') },
		{ titulo: 'Precios e inflación', ruta: resolve('/ejes/precios') },
		{ titulo: 'Oportunidades de crecimiento', ruta: resolve('/ejes/oportunidades') },
		{ titulo: 'Propuestas', ruta: resolve('/ejes/propuestas') }
	];
</script>

<svelte:head>
	<title>Durango en Números 2027</title>
	<meta name="description" content="Diagnóstico económico de Durango y sus 39 municipios, con datos públicos." />
</svelte:head>

<section class="contenedor portada">
	<p class="etiqueta">{data.portada.etiqueta}</p>
	<p class="cifra">{data.portada.cifra}</p>
	<h1>{data.portada.texto}</h1>
	<p class="fuente">{data.portada.nota} Fuente: {data.portada.fuente}. Datos observados: {data.portada.corte}.</p>
	<p class="bajada">Diagnóstico económico de Durango y sus 39 municipios, con datos públicos.</p>

	<Buscador municipios={data.municipios} />

	<div class="mapa">
		<MapaDurango topo={data.topo} municipios={data.municipios} enlaces />
		<p class="fuente">Seleccione un municipio en el mapa. Fuente: INEGI, Marco Geoestadístico, diciembre de 2025.</p>
	</div>

	<h2>Ejes del diagnóstico</h2>
	<ul class="ejes">
		{#each ejes as eje (eje.titulo)}
			<li class:pendiente={!eje.ruta}>
				{#if eje.ruta}<a href={eje.ruta}>{eje.titulo} →</a>{:else}<span>{eje.titulo}</span>{/if}
				{#if !eje.ruta}<span class="etiqueta">Próximamente</span>{/if}
			</li>
		{/each}
	</ul>
</section>

<style>
	.portada { padding-top: 2rem; }
	.cifra { font-size: clamp(3rem, 14vw, 5rem); font-weight: 700; line-height: 1; margin: 0; }
	h1 { font-size: clamp(1.35rem, 5vw, 1.9rem); margin: 0.5rem 0 0.25rem; }
	.bajada { color: var(--texto-2); margin-top: 1rem; }
	.mapa { max-width: 26rem; margin: 1rem auto 2rem; }
	h2 { font-size: 1.1rem; border-top: 2px solid var(--principal); padding-top: 0.6rem; }
	.ejes { list-style: none; padding: 0; margin: 0; }
	.ejes li { display: flex; justify-content: space-between; align-items: baseline; padding: 0.7rem 0; border-bottom: 1px solid var(--rejilla); font-weight: 600; }
	.ejes li.pendiente { color: var(--texto-2); font-weight: 400; }
</style>
