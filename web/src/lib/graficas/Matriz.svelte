<script lang="ts">
	import { extent, max } from 'd3-array';
	import { scaleLog, scaleLinear, scaleSqrt } from 'd3-scale';
	import { duracion } from '../movimiento';
	import { conSigno } from '../textos';
	import type { Punto } from '../datos';

	interface Props {
		puntos: Punto[];
		resaltar?: Punto['cuadrante'] | null;
		alto?: number;
	}
	let { puntos, resaltar = null, alto = 320 }: Props = $props();
	let ancho = $state(320);
	let elegido = $state<Punto | null>(null);
	const m = { arriba: 22, derecha: 10, abajo: 30, izquierda: 10 };

	const NOMBRES = { motor: 'Motor', en_riesgo: 'En riesgo', emergente: 'Emergente', rezagado: 'Rezagado' };

	const x = $derived.by(() => {
		const [a, b] = extent(puntos, (p) => p.cl) as [number, number];
		const lim = Math.max(Math.abs(Math.log10(a)), Math.abs(Math.log10(b)), 0.3);
		return scaleLog().domain([10 ** -lim, 10 ** lim]).range([m.izquierda, ancho - m.derecha]);
	});
	const y = $derived.by(() => {
		const lim = Math.max(...puntos.map((p) => Math.abs(p.ventaja_pp)), 5);
		return scaleLinear().domain([-lim, lim]).nice().range([alto - m.abajo, m.arriba]);
	});
	const t = duracion(400);
	const r = $derived(scaleSqrt().domain([0, max(puntos, (p) => p.empleo) ?? 1]).range([2.5, 14]));
</script>

<div class="matriz" bind:clientWidth={ancho}>
	<svg width={ancho} height={alto} role="img" aria-label="Matriz de oportunidades: especialización contra crecimiento relativo">
		<line x1={x(1)} x2={x(1)} y1={m.arriba} y2={alto - m.abajo} class="eje" />
		<line x1={m.izquierda} x2={ancho - m.derecha} y1={y(0)} y2={y(0)} class="eje" />
		<text x={ancho - m.derecha} y={m.arriba - 6} text-anchor="end" class="cuadrante" class:activo={resaltar === 'motor'}>{NOMBRES.motor}</text>
		<text x={m.izquierda} y={m.arriba - 6} class="cuadrante" class:activo={resaltar === 'emergente'}>{NOMBRES.emergente}</text>
		<text x={ancho - m.derecha} y={alto - 8} text-anchor="end" class="cuadrante" class:activo={resaltar === 'en_riesgo'}>{NOMBRES.en_riesgo}</text>
		<text x={m.izquierda} y={alto - 8} class="cuadrante" class:activo={resaltar === 'rezagado'}>{NOMBRES.rezagado}</text>
		{#each puntos as p (p.codigo)}
			<circle
				cx={x(p.cl)}
				cy={y(p.ventaja_pp)}
				r={r(p.empleo)}
				class:activo={resaltar === null || resaltar === p.cuadrante}
				class:elegido={elegido?.codigo === p.codigo}
				style="transition: fill {t}ms, opacity {t}ms"
				role="button"
				tabindex="0"
				aria-label={p.actividad}
				onclick={() => (elegido = p)}
				onkeydown={(e) => {
					if (e.key === 'Enter' || e.key === ' ') {
						e.preventDefault();
						elegido = p;
					}
				}}
			/>
		{/each}
	</svg>
	<p class="detalle" aria-live="polite">
		{#if elegido}
			<strong>{elegido.actividad}</strong>: {NOMBRES[elegido.cuadrante].toLowerCase()};
			especialización {elegido.cl.toLocaleString('es-MX', { maximumFractionDigits: 2 })};
			crecimiento {conSigno(elegido.ventaja_pp, 1)}
			puntos frente a la referencia.
		{:else}
			Toque un círculo para ver la actividad. Derecha: más especializado que la referencia. Arriba: crece más que la referencia.
		{/if}
	</p>
</div>

<style>
	svg { display: block; overflow: visible; }
	.eje { stroke: var(--cero); }
	.cuadrante { font-size: 0.75rem; letter-spacing: 0.05em; text-transform: uppercase; fill: var(--texto-2); }
	.cuadrante.activo { fill: var(--principal); font-weight: 700; }
	circle { fill: var(--contexto); opacity: 0.55; stroke: var(--fondo); stroke-width: 0.8; cursor: pointer; }
	circle.activo { fill: var(--principal); opacity: 0.85; }
	circle.elegido { stroke: var(--principal); stroke-width: 2.5; }
	.detalle { font-size: 0.85rem; min-height: 2.6em; }
</style>
