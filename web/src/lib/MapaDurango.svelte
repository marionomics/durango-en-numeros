<script lang="ts">
	import { geoMercator, geoPath } from 'd3-geo';
	import { feature } from 'topojson-client';
	import { resolve } from '$app/paths';
	import type { Topology, GeometryCollection } from 'topojson-specification';
	import type { Municipio } from './datos';

	interface Props {
		topo: Topology;
		municipios?: Municipio[];
		resaltar?: string | null;
		enlaces?: boolean;
		ancho?: number;
	}
	let { topo, municipios = [], resaltar = null, enlaces = false, ancho = 400 }: Props = $props();

	const geo = $derived(
		feature(topo, topo.objects.municipios as GeometryCollection<{ cvegeo: string; nombre: string }>)
	);
	const alto = $derived(Math.round(ancho * 1.05));
	const camino = $derived(geoPath(geoMercator().fitSize([ancho, alto], geo)));
	const slugs = $derived(new Map(municipios.map((m) => [m.cvegeo, m.slug])));
</script>

<svg viewBox="0 0 {ancho} {alto}" role="img" aria-label="Mapa de los 39 municipios de Durango">
	{#each geo.features as f (f.properties.cvegeo)}
		{@const d = camino(f) ?? ''}
		{@const activo = f.properties.cvegeo === resaltar}
		{#if enlaces && slugs.has(f.properties.cvegeo)}
			<a href={resolve('/municipio/[slug]', { slug: slugs.get(f.properties.cvegeo)! })}>
				<path {d} class:activo><title>{f.properties.nombre}</title></path>
			</a>
		{:else}
			<path {d} class:activo><title>{f.properties.nombre}</title></path>
		{/if}
	{/each}
</svg>

<style>
	svg { width: 100%; height: auto; display: block; }
	path { fill: var(--contexto); stroke: var(--fondo); stroke-width: 0.8; }
	path.activo { fill: var(--principal); }
	a:hover path, a:focus path { fill: var(--comparacion); }
</style>
