<script lang="ts">
	import { scaleLinear } from 'd3-scale';
	import { conSigno } from '../textos';

	interface Props {
		filas: { nombre: string; v: number }[];
		/** Valor de referencia (p. ej. la inflación general), como línea punteada. */
		referencia?: { nombre: string; v: number } | null;
		unidad?: string;
		descripcion: string;
	}
	let { filas, referencia = null, unidad = '%', descripcion }: Props = $props();
	let ancho = $state(320);
	const fila = 40;
	const m = { arriba: 4, izquierda: 4, derecha: 52 };
	const alto = $derived(m.arriba + filas.length * fila + 6);
	const x = $derived.by(() => {
		const vs = [0, ...filas.map((f) => f.v), referencia?.v ?? 0];
		return scaleLinear()
			.domain([Math.min(...vs), Math.max(...vs)])
			.nice()
			.range([m.izquierda, ancho - m.derecha]);
	});
</script>

<div bind:clientWidth={ancho}>
	<svg width={ancho} height={alto} role="img" aria-label={descripcion}>
		<line x1={x(0)} x2={x(0)} y1={m.arriba} y2={alto} class="cero" />
		{#if referencia}
			<line x1={x(referencia.v)} x2={x(referencia.v)} y1={m.arriba} y2={alto} class="ref" />
		{/if}
		{#each filas as f, k (f.nombre)}
			{@const y = m.arriba + k * fila + 18}
			<text x={m.izquierda} y={y - 4} class="nombre">{f.nombre}</text>
			<rect x={Math.min(x(0), x(f.v))} y={y} width={Math.max(Math.abs(x(f.v) - x(0)), 1)} height="12" />
			<text x={Math.max(x(f.v), x(0)) + 6} y={y + 11} class="valor">{conSigno(f.v, 1)}{unidad}</text>
		{/each}
	</svg>
	{#if referencia}<p class="clave"><span class="linea"></span> {referencia.nombre}</p>{/if}
</div>

<style>
	svg { display: block; }
	rect { fill: var(--principal); }
	.cero { stroke: var(--cero); }
	.ref { stroke: var(--comparacion); stroke-dasharray: 3 3; }
	.nombre { font-size: 0.8rem; fill: var(--texto-2); paint-order: stroke; stroke: var(--fondo); stroke-width: 3px; }
	.valor { font-size: 0.8rem; font-weight: 600; fill: var(--principal); paint-order: stroke; stroke: var(--fondo); stroke-width: 3px; }
	.clave { font-size: 0.75rem; color: var(--texto-2); margin: 0.2rem 0 0; }
	.linea { display: inline-block; width: 16px; border-top: 1.5px dashed var(--comparacion); vertical-align: middle; }
</style>
