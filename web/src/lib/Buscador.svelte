<script lang="ts">
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { buscar } from './buscar';
	import type { Municipio } from './datos';

	let { municipios }: { municipios: Municipio[] } = $props();
	let q = $state('');
	const resultados = $derived(buscar(q, municipios).slice(0, 8));
	const ir = (m: Municipio) => goto(resolve('/municipio/[slug]', { slug: m.slug }));
</script>

<form
	role="search"
	onsubmit={(e) => {
		e.preventDefault();
		if (resultados[0]) ir(resultados[0]);
	}}
>
	<label for="buscar-municipio" class="etiqueta">Consultar un municipio</label>
	<input
		id="buscar-municipio"
		type="search"
		autocomplete="off"
		placeholder="Escriba el nombre del municipio"
		bind:value={q}
	/>
	{#if resultados.length}
		<ul>
			{#each resultados as m (m.slug)}
				<li><a href={resolve('/municipio/[slug]', { slug: m.slug })}>{m.nombre}</a> <span>{m.region}</span></li>
			{/each}
		</ul>
	{/if}
</form>

<style>
	form { margin: 1.5rem 0; }
	label { display: block; margin-bottom: 0.35rem; }
	input {
		width: 100%; font: inherit; font-size: 1.05rem; padding: 0.7rem 0.8rem;
		border: 2px solid var(--principal); border-radius: 6px; background: var(--fondo); color: var(--texto);
	}
	ul { list-style: none; margin: 0; padding: 0; border: 1px solid var(--rejilla); border-top: 0; }
	li { padding: 0.6rem 0.8rem; border-top: 1px solid var(--rejilla); display: flex; justify-content: space-between; }
	li a { font-weight: 600; text-decoration: none; }
	li span { color: var(--texto-2); font-size: 0.85rem; }
</style>
