<script lang="ts">
	import { extent } from 'd3-array';
	import { scaleLinear } from 'd3-scale';

	interface Props {
		/** Una marca por elemento (p. ej. las 55 ciudades del INPC). */
		valores: { nombre: string; v: number }[];
		/** Elemento que se resalta con su etiqueta. */
		resaltado: string;
		/** Etiqueta visible del elemento resaltado. */
		etiquetaResaltado: string;
		/** Valor de referencia (p. ej. el país), como línea punteada con su etiqueta. */
		referencia: { nombre: string; v: number };
		unidad: string;
		descripcion: string;
		/** Decimales de las etiquetas; deben coincidir con los del texto. */
		decimales?: number;
	}
	let { valores, resaltado, etiquetaResaltado, referencia, unidad, descripcion, decimales = 1 }: Props = $props();
	let ancho = $state(320);
	const alto = 96;
	const m = { izquierda: 8, derecha: 8, arriba: 30, abajo: 22 };
	const fmt = (v: number, dec = decimales) =>
		v.toLocaleString('es-MX', { minimumFractionDigits: dec, maximumFractionDigits: dec });
	const x = $derived.by(() => {
		const [lo, hi] = extent([...valores.map((d) => d.v), referencia.v]) as [number, number];
		return scaleLinear().domain([lo, hi]).nice().range([m.izquierda, ancho - m.derecha]);
	});
	const marca = $derived(valores.find((d) => d.nombre === resaltado));
	// La etiqueta se ancla a la izquierda o a la derecha para no salirse del recuadro.
	const ancla = (px: number) => (px < ancho * 0.25 ? 'start' : px > ancho * 0.75 ? 'end' : 'middle');
</script>

<div bind:clientWidth={ancho}>
	<svg width={ancho} height={alto} role="img" aria-label={descripcion}>
		{#each valores as d (d.nombre)}
			{#if d.nombre !== resaltado}
				<line x1={x(d.v)} x2={x(d.v)} y1={m.arriba + 8} y2={alto - m.abajo - 8} class="otra" />
			{/if}
		{/each}
		<line x1={x(referencia.v)} x2={x(referencia.v)} y1={m.arriba - 4} y2={alto - m.abajo} class="ref" />
		<text x={x(referencia.v)} y={alto - 6} text-anchor={ancla(x(referencia.v))} class="eref">
			{referencia.nombre} {fmt(referencia.v)}{unidad}
		</text>
		{#if marca}
			<line x1={x(marca.v)} x2={x(marca.v)} y1={m.arriba} y2={alto - m.abajo} class="propia" />
			<text x={x(marca.v)} y={m.arriba - 8} text-anchor={ancla(x(marca.v))} class="epropia">
				{etiquetaResaltado} {fmt(marca.v)}{unidad}
			</text>
		{/if}
	</svg>
	<p class="escala">
		<span>Menor inflación {fmt(x.domain()[0], 1)}{unidad}</span><span>Mayor {fmt(x.domain()[1], 1)}{unidad}</span>
	</p>
</div>

<style>
	svg { display: block; overflow: visible; }
	.otra { stroke: var(--contexto); stroke-width: 2; }
	.ref { stroke: var(--comparacion); stroke-width: 1.5; stroke-dasharray: 3 3; }
	.propia { stroke: var(--principal); stroke-width: 4; }
	.epropia { font-size: 0.85rem; font-weight: 700; fill: var(--principal); }
	.eref { font-size: 0.75rem; fill: var(--texto-2); }
	.escala { display: flex; justify-content: space-between; font-size: 0.72rem; color: var(--texto-2); margin: 0.1rem 0 0; }
</style>
