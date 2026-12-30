<script lang="ts">
	import { extent, max } from 'd3-array';
	import { scaleLog, scaleSqrt, scaleSymlog } from 'd3-scale';
	import { duracion } from '../movimiento';
	import { conSigno } from '../textos';
	import { corto } from '../subsectores';
	import type { Punto } from '../datos';

	interface Props {
		puntos: Punto[];
		resaltar?: Punto['cuadrante'] | null;
		alto?: number;
		/** Cuántos subsectores etiquetar: los de más empleo entre los resaltados (0 = ninguno). */
		etiquetas?: number;
	}
	let { puntos, resaltar = null, alto = 320, etiquetas = 0 }: Props = $props();
	let ancho = $state(320);
	let elegido = $state<Punto | null>(null);
	const m = { arriba: 22, derecha: 10, abajo: 30, izquierda: 10 };

	const NOMBRES = { motor: 'Motor', en_riesgo: 'En riesgo', emergente: 'Emergente', rezagado: 'Rezagado' };

	const x = $derived.by(() => {
		const [a, b] = extent(puntos, (p) => p.cl) as [number, number];
		const lim = Math.max(Math.abs(Math.log10(a)), Math.abs(Math.log10(b)), 0.3);
		return scaleLog().domain([10 ** -lim, 10 ** lim]).range([m.izquierda, ancho - m.derecha]);
	});
	// Escala simétrica logarítmica: comprime los subsectores extremos (p. ej. +208 puntos) para que el resto no
	// quede aplastado en el centro. El cero y, por lo tanto, los cuadrantes no cambian.
	const y = $derived.by(() => {
		const lim = Math.max(...puntos.map((p) => Math.abs(p.ventaja_pp)), 5) * 1.1;
		return scaleSymlog().constant(10).domain([-lim, lim]).range([alto - m.abajo, m.arriba]);
	});
	const t = duracion(400);
	const r = $derived(scaleSqrt().domain([0, max(puntos, (p) => p.empleo) ?? 1]).range([2.5, 14]));

	// Etiquetas: se prueban cuatro posiciones alrededor del círculo (hacia afuera del eje, arriba, abajo y hacia
	// adentro) y se usa la primera que no choca con otra etiqueta ni se sale del recuadro. El ancho del texto se estima por caracteres.
	const ALTO_ETIQUETA = 14;
	const ANCHO_CARACTER = 6.3;
	type Caja = { x0: number; x1: number; y0: number; y1: number };
	const choca = (a: Caja, b: Caja) => a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1;
	const rotulos = $derived.by(() => {
		if (!etiquetas) return [];
		const puestas: { codigo: string; texto: string; tx: number; ty: number; ancla: 'start' | 'end' | 'middle'; caja: Caja }[] = [];
		const elegibles = puntos
			.filter((p) => resaltar === null || p.cuadrante === resaltar)
			.sort((a, b) => b.empleo - a.empleo)
			.slice(0, etiquetas);
		for (const p of elegibles) {
			const texto = corto(p.codigo, p.actividad);
			const w = texto.length * ANCHO_CARACTER;
			const cx = x(p.cl);
			const cy = y(p.ventaja_pp);
			const d = r(p.empleo) + 4;
			const opciones: { tx: number; ty: number; ancla: 'start' | 'end' | 'middle'; caja: Caja }[] = [
				{ tx: cx + d, ty: cy + 4, ancla: 'start', caja: { x0: cx + d, x1: cx + d + w, y0: cy - 7, y1: cy + 7 } },
				{ tx: cx - d, ty: cy + 4, ancla: 'end', caja: { x0: cx - d - w, x1: cx - d, y0: cy - 7, y1: cy + 7 } },
				{ tx: cx, ty: cy - d - 2, ancla: 'middle', caja: { x0: cx - w / 2, x1: cx + w / 2, y0: cy - d - 13, y1: cy - d + 1 } },
				{ tx: cx, ty: cy + d + 11, ancla: 'middle', caja: { x0: cx - w / 2, x1: cx + w / 2, y0: cy + d, y1: cy + d + ALTO_ETIQUETA } }
			];
			// Del lado de su cuadrante primero: a la izquierda del eje vertical, la etiqueta va a la izquierda.
			if (cx < x(1)) [opciones[0], opciones[1]] = [opciones[1], opciones[0]];
			// Hacia adentro del eje va al final: antes se prueba arriba y abajo.
			opciones.push(opciones.splice(1, 1)[0]);
			const dentro = (c: Caja) => c.x0 >= 0 && c.x1 <= ancho && c.y0 >= m.arriba && c.y1 <= alto - m.abajo;
			const libre = (c: Caja) => !puestas.some((q) => choca(c, q.caja));
			const elegida = opciones.find((o) => dentro(o.caja) && libre(o.caja)) ?? opciones.find((o) => dentro(o.caja)) ?? opciones[0];
			puestas.push({ codigo: p.codigo, texto, ...elegida });
		}
		return puestas;
	});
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
		{#each rotulos as e (e.codigo)}
			<text
				x={e.tx}
				y={e.ty}
				text-anchor={e.ancla}
				class="rotulo"
				aria-hidden="true">{e.texto}</text
			>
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
	.rotulo { font-size: 0.75rem; font-weight: 600; fill: var(--principal); paint-order: stroke; stroke: var(--fondo); stroke-width: 3px; stroke-linejoin: round; pointer-events: none; }
</style>
