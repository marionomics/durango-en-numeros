<script lang="ts">
	import { max } from 'd3-array';
	import { scaleLinear } from 'd3-scale';
	import { conSigno } from '../textos';

	interface Grupo {
		grupo: string;
		durango: number;
		pais: number;
	}
	interface Props {
		grupos: Grupo[];
		/** Grupos que se resaltan; null resalta todos. */
		resaltar?: string[] | null;
	}
	let { grupos, resaltar = null }: Props = $props();
	let ancho = $state(320);
	const fila = 36;
	const m = { arriba: 6, izquierda: 6, derecha: 46 };
	const alto = $derived(m.arriba + grupos.length * fila + 4);
	const x = $derived.by(() => {
		const lim = max(grupos, (g) => Math.max(Math.abs(g.durango), Math.abs(g.pais))) ?? 1;
		return scaleLinear().domain([-lim, lim]).nice().range([m.izquierda, ancho - m.derecha]);
	});
	const activo = (g: Grupo) => resaltar === null || resaltar.includes(g.grupo);
</script>

<div bind:clientWidth={ancho}>
	<svg width={ancho} height={alto} role="img" aria-label="Aportación de cada actividad al cambio del PIB, puntos porcentuales">
		<line x1={x(0)} x2={x(0)} y1={m.arriba} y2={alto} class="cero" />
		{#each grupos as g, k (g.grupo)}
			{@const yb = m.arriba + k * fila + 15}
			<g class={{ apagado: !activo(g) }}>
				<text x={m.izquierda} y={yb - 3} class="nombre">{g.grupo}</text>
				<rect x={Math.min(x(0), x(g.durango))} y={yb} width={Math.max(Math.abs(x(g.durango) - x(0)), 1)} height="11" />
				<circle cx={x(g.pais)} cy={yb + 5.5} r="3.5" class="pais" />
				<text x={Math.max(x(g.durango), x(0)) + 6} y={yb + 10} class="valor">{conSigno(g.durango, 1)}</text>
			</g>
		{/each}
	</svg>
	<p class="clave"><span class="barra"></span> Durango <span class="punto"></span> el país</p>
</div>

<style>
	svg { display: block; }
	rect { fill: var(--principal); transition: fill 0.3s; }
	g.apagado rect { fill: var(--contexto); }
	g.apagado .nombre, g.apagado .valor { fill: var(--contexto); }
	.pais { fill: var(--fondo); stroke: var(--comparacion); stroke-width: 1.5; }
	.cero { stroke: var(--cero); }
	.nombre { font-size: 0.72rem; fill: var(--texto-2); paint-order: stroke; stroke: var(--fondo); stroke-width: 3px; }
	.valor { font-size: 0.72rem; font-weight: 600; fill: var(--principal); }
	.clave { font-size: 0.75rem; color: var(--texto-2); margin: 0.2rem 0 0; }
	.barra { display: inline-block; width: 14px; height: 8px; background: var(--principal); }
	.punto { display: inline-block; width: 8px; height: 8px; border: 1.5px solid var(--comparacion); border-radius: 50%; margin-left: 0.6rem; }
	@media (prefers-reduced-motion: reduce) { rect { transition: none; } }
</style>
