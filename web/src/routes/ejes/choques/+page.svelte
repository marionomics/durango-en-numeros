<script lang="ts">
	import { resolve } from '$app/paths';
	import Scrolly from '#lib/Scrolly.svelte';
	import Lineas from '#lib/graficas/Lineas.svelte';
	import { trimestreTexto, type Serie } from '#lib/series.js';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	const c = $derived(data.eje);
	let paso = $state(0);

	const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
	const mes = (x: string) => `${MESES[+x.slice(5, 7) - 1]} de ${x.slice(0, 4)}`;
	const miles = (v: number) => `${v.toLocaleString('es-MX', { minimumFractionDigits: 1, maximumFractionDigits: 1 })} mil`;
	const ROL_REMESAS: Record<string, Serie['rol']> = { Durango: 'principal', Nacional: 'comparacion' };

	const paneles = $derived([
		{
			nombre: 'Autopartes',
			series: [{ nombre: 'Durango', puntos: c.autopartes.serie, rol: 'principal' }] as Serie[],
			unidad: `Empleo formal en equipo de transporte, ${c.autopartes.unidad}`,
			fuente: c.autopartes.fuente,
			referencia: null,
			desdeCero: false
		},
		{
			nombre: 'Confección y madera',
			series: Object.entries(c.ropa_madera.series).map(([n, p], k) => ({
				nombre: n,
				puntos: p,
				rol: k === 0 ? 'principal' : 'comparacion'
			})) as Serie[],
			unidad: `Empleo formal, ${c.ropa_madera.unidad}`,
			fuente: c.ropa_madera.fuente,
			referencia: null,
			desdeCero: true
		},
		{
			nombre: 'Remesas',
			series: Object.entries(c.remesas.series).map(([n, p]) => ({
				nombre: n === 'Nacional' ? 'País' : n,
				puntos: p,
				rol: ROL_REMESAS[n] ?? 'contexto'
			})) as Serie[],
			unidad: `Remesas, ${c.remesas.unidad}`,
			fuente: c.remesas.fuente,
			referencia: 100,
			desdeCero: false
		},
		{
			nombre: 'Ganado',
			series: [{ nombre: 'Cruces', puntos: c.becerros.serie, rol: 'principal' }] as Serie[],
			unidad: `Becerros mexicanos que cruzan a Estados Unidos, ${c.becerros.unidad}`,
			fuente: `${c.becerros.fuente}. Corte: ${c.becerros.corte}`,
			referencia: null,
			desdeCero: true
		}
	]);
	const PANEL = [0, 0, 1, 2, 3, 3];
	const r = $derived(c.remesas.ultimo);
	const anual = $derived(c.becerros.anual);
	const fmtEntero = (v: number) => v.toLocaleString('es-MX');
	const pasos = $derived([
		{
			titulo: 'Cuatro choques al mismo tiempo',
			texto: 'La demanda de Estados Unidos, los aranceles, las remesas y la frontera al ganado afectaron a Durango a la vez. Ninguno se origina en el estado, pero todos pueden amortiguarse.'
		},
		{
			titulo: 'Autopartes: un choque de demanda, no de aranceles',
			texto: `El empleo formal en autopartes bajó de ${miles(c.autopartes.pico.v)} puestos en ${mes(c.autopartes.pico.x)} a ${miles(c.autopartes.piso.v)} en ${mes(c.autopartes.piso.x)}. La caída empezó un año antes de los aranceles y sigue a la producción de autos de Estados Unidos. En ${mes(c.autopartes.ultimo.x)} sumaba ${miles(c.autopartes.ultimo.v)}. El riesgo para 2027 es la revisión del T-MEC.`
		},
		{
			titulo: 'Confección y madera: sectores productivos que se están perdiendo',
			texto: 'La confección perdió casi la mitad de su empleo formal desde 2018; el cierre de dos plantas de Carhartt en la capital, en octubre de 2023, fue el caso más visible. La madera paga desde octubre de 2025 el arancel 232, aunque es 31% más productiva que la del país.'
		},
		{
			titulo: 'Remesas: Durango es de los pocos estados donde caen',
			texto: `En los cuatro trimestres hasta el ${trimestreTexto(c.remesas.trimestre)}, Durango recibió ${r.Durango} de cada 100 dólares que recibió en 2023. Chihuahua recibió ${r.Chihuahua}, Coahuila ${r.Coahuila} y Sinaloa ${r.Sinaloa}, mientras Zacatecas subió a ${r.Zacatecas}. Es un fenómeno del norte del país.`
		},
		{
			titulo: 'Ganado: la frontera cerrada',
			texto: `Por el gusano barrenador, los cruces de becerros mexicanos a Estados Unidos pasaron de ${fmtEntero(anual['2024'])} en 2024 a ${fmtEntero(anual['2026'])} en 2026 (al ${c.becerros.corte}). El reporte no distingue el estado de origen; la Unión Ganadera estima pérdidas de más de 210 millones de dólares para Durango.`
		},
		{
			titulo: 'Los choques se cruzan en el campo',
			texto: 'Los municipios ganaderos que exportan becerro, donde caen las remesas y la formalidad es baja, concentran el principal riesgo rural para 2027. Amortiguar implica atender primero a esos municipios.'
		}
	]);
	const activo = $derived(PANEL[paso]);
</script>

<svelte:head>
	<title>Choques externos · Durango en Números 2027</title>
	<meta name="description" content="Autopartes, aranceles, remesas y la frontera al ganado: los cuatro choques externos que afectaron a Durango." />
</svelte:head>

<article class="contenedor pagina-eje">
	<p class="etiqueta eje">Eje del diagnóstico</p>
	<h1>Choques externos</h1>
	<p class="titular">
		<strong>Cuatro choques externos afectaron a Durango al mismo tiempo</strong> y afectaron a todo el norte del
		país: la producción de autos de Estados Unidos, los aranceles a la madera y los muebles, las remesas y el cierre
		de la frontera al ganado.
	</p>

	<Scrolly {pasos} bind:paso>
		{#snippet grafica()}
			<ol class="indice" aria-label="Choques">
				{#each paneles as p, k (p.nombre)}<li class={{ activo: k === activo }}>{p.nombre}</li>{/each}
			</ol>
			{#each paneles as p, k (p.nombre)}
				{#if k === activo}
					<Lineas series={p.series} unidad={p.unidad} referencia={p.referencia} desdeCero={p.desdeCero} alto={240}
						decimales={p.nombre === 'Remesas' ? 0 : 1} />
					<p class="fuente">Fuente: {p.fuente}.</p>
				{/if}
			{/each}
		{/snippet}
	</Scrolly>

	<h2>Dentro del estado</h2>
	<p>
		Las remesas caen en la capital, que recibe 34% del total, y en La Laguna, y suben en los Valles. En San Juan del
		Río, Vicente Guerrero y Nuevo Ideal superan los 3 mil dólares por habitante, mientras el promedio del estado ronda
		los 680. Para estos municipios, una caída de las remesas tiene más peso que el cierre de cualquier planta. Cada
		municipio puede consultarse en su <a href={resolve('/')}>página municipal</a>.
	</p>
	<p class="fuente">Fuente: Banxico, ingresos por remesas por municipio, y CONAPO. Corte: {trimestreTexto(c.remesas.trimestre)}.</p>

	<section class="cierre">
		<p>
			Lo que cae más en Durango que en el país depende de <a href={resolve('/ejes/internos')}>factores internos</a>.
			El análisis completo estará en el reporte Durango en Números 2027.
		</p>
	</section>
</article>

<style>
	.indice { display: flex; flex-wrap: wrap; gap: 0.2rem 0.9rem; list-style: none; padding: 0; margin: 0 0 0.5rem; font-size: 0.8rem; color: var(--contexto); }
	.indice li.activo { color: var(--principal); font-weight: 600; }
</style>
