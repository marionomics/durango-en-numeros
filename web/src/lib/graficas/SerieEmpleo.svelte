<script lang="ts">
	import { extent, max } from 'd3-array';
	import { scaleLinear, scaleUtc } from 'd3-scale';
	import { line } from 'd3-shape';

	let { serie }: { serie: { fecha: string; puestos: number }[] } = $props();
	let ancho = $state(320);
	const alto = 200;
	const m = { arriba: 12, derecha: 56, abajo: 22, izquierda: 8 };

	const puntos = $derived(serie.map((d) => ({ f: new Date(`${d.fecha}-01T00:00:00Z`), v: d.puestos })));
	const x = $derived(
		scaleUtc()
			.domain(extent(puntos, (d) => d.f) as [Date, Date])
			.range([m.izquierda, ancho - m.derecha])
	);
	const y = $derived(scaleLinear().domain([0, max(puntos, (d) => d.v) ?? 1]).nice().range([alto - m.abajo, m.arriba]));
	const camino = $derived(line<{ f: Date; v: number }>().x((d) => x(d.f)).y((d) => y(d.v))(puntos) ?? '');
	const ultimo = $derived(puntos[puntos.length - 1]);
	const anios = $derived(x.ticks(5));
</script>

<div bind:clientWidth={ancho}>
	<svg width={ancho} height={alto} role="img" aria-label="Puestos de trabajo afiliados al IMSS por mes">
		{#each y.ticks(4) as t (t)}
			<line x1={m.izquierda} x2={ancho - m.derecha} y1={y(t)} y2={y(t)} class="rejilla" />
			<text x={ancho - m.derecha + 4} y={y(t) + 4} class="eje">{t.toLocaleString('es-MX')}</text>
		{/each}
		{#each anios as a (a.getTime())}
			<text x={x(a)} y={alto - 4} text-anchor="middle" class="eje">{a.getUTCFullYear()}</text>
		{/each}
		<path d={camino} />
		{#if ultimo}<circle cx={x(ultimo.f)} cy={y(ultimo.v)} r="3.5" />{/if}
	</svg>
</div>

<style>
	svg { display: block; }
	path { fill: none; stroke: var(--principal); stroke-width: 2; }
	circle { fill: var(--principal); }
	.rejilla { stroke: var(--rejilla); }
	.eje { font-size: 0.72rem; fill: var(--texto-2); }
</style>
