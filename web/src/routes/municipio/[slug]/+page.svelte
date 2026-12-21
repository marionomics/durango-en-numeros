<script lang="ts">
	import { resolve } from '$app/paths';
	import MapaDurango from '#lib/MapaDurango.svelte';
	import BarrasComparables from '#lib/graficas/BarrasComparables.svelte';
	import SerieEmpleo from '#lib/graficas/SerieEmpleo.svelte';
	import Matriz from '#lib/graficas/Matriz.svelte';
	import { frase, fuentesDeIndicadores } from '#lib/textos.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	const f = $derived(data.ficha);
	const FUENTE_MATRIZ = {
		censos: 'INEGI, Censos Económicos 2019 y 2024. Referencia: el estado de Durango.',
		imss: 'IMSS, puestos de trabajo afiliados (solo empleo formal). Referencia: el estado de Durango.'
	};
</script>

<svelte:head>
	<title>{f.nombre} · Durango en Números 2027</title>
	<meta name="description" content="Indicadores económicos del municipio de {f.nombre}, Durango." />
</svelte:head>

<article class="contenedor">
	<p class="volver"><a href={resolve('/')}>← Todos los municipios</a></p>
	<header class="cabeza">
		<div>
			<p class="etiqueta">Región {f.region}</p>
			<h1>{f.nombre}</h1>
			<p class="dato">{f.poblacion.toLocaleString('es-MX')} habitantes (CONAPO, 2025)</p>
			{#if f.alertas.length}<p class="dato">{f.alertas.length} {f.alertas.length === 1 ? 'alerta' : 'alertas'}</p>{/if}
		</div>
		<div class="mini"><MapaDurango topo={data.topo} resaltar={f.cvegeo} ancho={160} /></div>
	</header>

	<section>
		<h2>Desempeño reciente</h2>
		<ul class="frases">
			{#each f.indicadores as ind (ind.clave)}<li>{frase(ind, f.nombre)}</li>{/each}
		</ul>
		<p class="fuente">{fuentesDeIndicadores(f.indicadores)}</p>
		<BarrasComparables ficha={f} />
	</section>

	<section>
		<h2>Dinámica económica</h2>
		{#if f.serie_imss.length}
			<h3>Puestos de trabajo afiliados al IMSS</h3>
			<SerieEmpleo serie={f.serie_imss} />
			<p class="fuente">Fuente: IMSS, puestos de trabajo afiliados por mes. Corte: {f.indicadores[0].corte}.{#if f.nota_serie}{' '}{f.nota_serie}{/if}</p>
		{:else}
			<p>Sin dato suficiente: el municipio tiene menos de 50 puestos afiliados al IMSS.</p>
		{/if}
		{#if f.sector_principal}
			<p>Sector con más personas ocupadas: <strong>{f.sector_principal}</strong> (INEGI, Censos Económicos 2024).</p>
		{/if}
		{#if f.alertas.length}
			<h3>Alertas</h3>
			<ul class="alertas">{#each f.alertas as a (a)}<li>{a}</li>{/each}</ul>
		{/if}
	</section>

	<section>
		<h2>Oportunidades de crecimiento</h2>
		{#if f.matriz}
			<p>
				Cada círculo es una actividad económica. Su tamaño indica el empleo. Las actividades en el cuadrante
				<strong>Motor</strong> son aquellas en que {f.nombre} está especializado y que crecen más que en el estado.
			</p>
			<Matriz puntos={f.matriz.puntos} />
			<p class="fuente">Fuente: {FUENTE_MATRIZ[f.matriz.fuente]} Periodo: {f.matriz.periodo}.</p>
		{:else}
			<p>
				Sin dato suficiente. {f.nombre} no tiene suficientes actividades con información publicada en los Censos
				Económicos ni en el IMSS para construir la matriz.
			</p>
		{/if}
	</section>
</article>

<style>
	.volver { margin: 1rem 0 0; font-size: 0.9rem; }
	.cabeza { display: flex; gap: 1rem; justify-content: space-between; align-items: flex-start; margin: 0.5rem 0 1rem; }
	h1 { font-size: clamp(2rem, 9vw, 2.8rem); margin: 0.1rem 0; }
	.dato { margin: 0; color: var(--texto-2); }
	.mini { width: 110px; flex: none; }
	section { margin-top: 2rem; }
	h2 { font-size: 1.25rem; border-top: 2px solid var(--principal); padding-top: 0.6rem; }
	h3 { font-size: 1rem; margin-bottom: 0.25rem; }
	.frases { padding-left: 1.1rem; }
	.frases li { margin-bottom: 0.4rem; }
	.alertas { padding-left: 1.1rem; }
</style>
