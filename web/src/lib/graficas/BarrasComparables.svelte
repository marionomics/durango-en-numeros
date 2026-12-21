<script lang="ts">
	import { scaleLinear } from 'd3-scale';
	import { cifra, notasDeComparables } from '../textos';
	import type { FichaMunicipal } from '../datos';

	let { ficha }: { ficha: FichaMunicipal } = $props();
	let indice = $state(0);
	let ancho = $state(320);

	const ind = $derived(ficha.indicadores[indice]);
	const signo = $derived(ind.clave.startsWith('crec_'));
	const filas = $derived([
		{ nombre: ficha.nombre, valor: ind.valor, propio: true },
		...ficha.comparables.map((c) => ({ nombre: c.nombre, valor: c.indicadores[indice].valor, propio: false }))
	]);
	const valores = $derived(
		[...filas.map((f) => f.valor), ind.valor_estado ?? null, 0].filter((v): v is number => v !== null)
	);
	const etiquetaAncho = 104;
	const x = $derived(
		scaleLinear()
			.domain([Math.min(0, ...valores), Math.max(0, ...valores)])
			.nice()
			.range([etiquetaAncho, ancho - 64])
	);
	const alto = $derived(filas.length * 34 + 28);
</script>

<label class="etiqueta" for="indicador-{ficha.slug}">Indicador</label>
<select id="indicador-{ficha.slug}" bind:value={indice}>
	{#each ficha.indicadores as i, k (i.clave)}<option value={k}>{i.etiqueta}</option>{/each}
</select>

<div class="grafica" bind:clientWidth={ancho}>
	<svg width={ancho} height={alto} role="img" aria-label="{ind.etiqueta}: {ficha.nombre} y municipios comparables">
		{#each filas as f, k (f.nombre)}
			{@const y = k * 34 + 6}
			<text x="0" y={y + 15} class:propio={f.propio}>{f.nombre}</text>
			{#if f.valor === null}
				<text x={x(0) + 4} y={y + 15} class="sin">Sin dato</text>
			{:else}
				<rect
					x={Math.min(x(0), x(f.valor))}
					y={y + 2}
					width={Math.abs(x(f.valor) - x(0))}
					height="20"
					class:propio={f.propio}
				/>
				<text x={Math.max(x(0), x(f.valor)) + 4} y={y + 17} class="valor">{cifra(f.valor, ind.unidad, signo)}</text>
			{/if}
		{/each}
		<line x1={x(0)} x2={x(0)} y1="0" y2={alto - 24} class="cero" />
		{#if ind.valor_estado !== undefined}
			<line x1={x(ind.valor_estado)} x2={x(ind.valor_estado)} y1="0" y2={alto - 24} class="estado" />
			<text x={x(ind.valor_estado)} y={alto - 8} text-anchor="middle" class="valor">
				Estado: {cifra(ind.valor_estado, ind.unidad, signo)}
			</text>
		{/if}
	</svg>
</div>
<p class="fuente">
	Fuente: {ind.fuente}. Corte: {ind.corte}. Se compara con municipios de su región y tamaño de población similar; si son menos de tres, se completa con los de tamaño más cercano.
	{#if ind.nota}{ind.nota}{/if}
	{#each notasDeComparables(ficha, indice) as n (n)}{' '}{n}{/each}
</p>

<style>
	select { font: inherit; width: 100%; padding: 0.5rem; margin: 0.25rem 0 0.75rem; border: 1px solid var(--cero); border-radius: 4px; background: var(--fondo); }
	.grafica { width: 100%; }
	svg { display: block; overflow: visible; }
	text { font-size: 0.8rem; fill: var(--texto-2); }
	text.propio { fill: var(--principal); font-weight: 700; }
	text.valor { fill: var(--texto); }
	text.sin { font-style: italic; }
	rect { fill: var(--contexto); }
	rect.propio { fill: var(--principal); }
	.cero { stroke: var(--cero); }
	.estado { stroke: var(--comparacion); stroke-dasharray: 3 3; }
</style>
