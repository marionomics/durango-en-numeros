<script lang="ts">
	import { extent, max, min } from 'd3-array';
	import { scaleLinear, scaleUtc } from 'd3-scale';
	import { line } from 'd3-shape';
	import { fecha, separar, type Serie } from '../series';

	interface Props {
		series: Serie[];
		titulo?: string;
		unidad: string;
		alto?: number;
		/** Línea de referencia horizontal (p. ej. 100 en un índice). */
		referencia?: number | null;
		/** El eje vertical empieza en cero. */
		desdeCero?: boolean;
		/** Decimales de la etiqueta de fin de línea. */
		decimales?: number;
	}
	let {
		series,
		titulo = '',
		unidad,
		alto = 200,
		referencia = null,
		desdeCero = true,
		decimales = 1
	}: Props = $props();
	let ancho = $state(320);
	const m = { arriba: 10, abajo: 22, izquierda: 30 };
	const derecha = $derived(series.length > 1 ? 104 : 44);

	const datos = $derived(series.map((s) => ({ ...s, p: s.puntos.map((d) => ({ f: fecha(d.x), v: d.v })) })));
	const todos = $derived(datos.flatMap((s) => s.p));
	const x = $derived(
		scaleUtc()
			.domain(extent(todos, (d) => d.f) as [Date, Date])
			.range([m.izquierda, ancho - derecha])
	);
	const y = $derived.by(() => {
		const lo = desdeCero ? 0 : Math.min(min(todos, (d) => d.v) ?? 0, referencia ?? Infinity);
		const hi = Math.max(max(todos, (d) => d.v) ?? 1, referencia ?? -Infinity);
		return scaleLinear().domain([lo, hi]).nice(4).range([alto - m.abajo, m.arriba]);
	});
	const trazo = $derived(line<{ f: Date; v: number }>().x((d) => x(d.f)).y((d) => y(d.v)));
	const finales = $derived.by(() => {
		const ys = separar(
			datos.map((s) => y(s.p[s.p.length - 1].v)),
			13
		);
		return datos.map((s, k) => ({ s, ult: s.p[s.p.length - 1], ey: ys[k] }));
	});
	const anios = $derived(x.ticks(Math.max(2, Math.floor(ancho / 90))));
	const fmt = (v: number) =>
		v.toLocaleString('es-MX', { minimumFractionDigits: decimales, maximumFractionDigits: decimales });
	// Las de contexto se dibujan primero para que la principal quede encima.
	const ORDEN = { contexto: 0, comparacion: 1, principal: 2 };
	const ordenadas = $derived([...finales].sort((a, b) => ORDEN[a.s.rol] - ORDEN[b.s.rol]));
</script>

<figure class="lineas" bind:clientWidth={ancho}>
	{#if titulo}<figcaption>{titulo}</figcaption>{/if}
	<p class="unidad">{unidad}</p>
	<svg width={ancho} height={alto} role="img" aria-label={`${titulo} ${unidad}`.trim()}>
		{#each y.ticks(4) as t (t)}
			<line x1={m.izquierda} x2={ancho - derecha} y1={y(t)} y2={y(t)} class="rejilla" />
			<text x={m.izquierda - 4} y={y(t) + 4} text-anchor="end" class="eje">{t.toLocaleString('es-MX')}</text>
		{/each}
		{#if referencia !== null}
			<line x1={m.izquierda} x2={ancho - derecha} y1={y(referencia)} y2={y(referencia)} class="referencia" />
		{/if}
		{#each anios as a (a.getTime())}
			<text x={x(a)} y={alto - 4} text-anchor="middle" class="eje">{a.getUTCFullYear()}</text>
		{/each}
		{#each ordenadas as { s, ult, ey } (s.nombre)}
			<path d={trazo(s.p) ?? ''} class={s.rol} />
			<circle cx={x(ult.f)} cy={y(ult.v)} r="3" class={s.rol} />
			<text x={x(ult.f) + 6} y={ey + 4} class={`fin ${s.rol}`}>
				{series.length > 1 ? `${s.nombre} ` : ''}{fmt(ult.v)}
			</text>
		{/each}
	</svg>
</figure>

<style>
	figure { margin: 0; }
	figcaption { font-weight: 600; font-size: 0.95rem; }
	.unidad { margin: 0.1rem 0 0.2rem; font-size: 0.75rem; color: var(--texto-2); }
	svg { display: block; overflow: visible; }
	path { fill: none; }
	path.principal { stroke: var(--principal); stroke-width: 2.4; }
	path.comparacion { stroke: var(--comparacion); stroke-width: 1.8; }
	path.contexto { stroke: var(--contexto); stroke-width: 1.2; }
	circle.principal { fill: var(--principal); }
	circle.comparacion { fill: var(--comparacion); }
	circle.contexto { fill: var(--contexto); }
	.rejilla { stroke: var(--rejilla); }
	.referencia { stroke: var(--cero); stroke-dasharray: 3 3; }
	.eje { font-size: 0.7rem; fill: var(--texto-2); }
	.fin { font-size: 0.72rem; fill: var(--texto-2); }
	.fin.principal { fill: var(--principal); font-weight: 600; }
</style>
