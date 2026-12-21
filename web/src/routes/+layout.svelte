<script lang="ts">
	import '../app.css';
	import { resolve } from '$app/paths';
	import AvisoPreliminar from '#lib/AvisoPreliminar.svelte';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
</script>

<AvisoPreliminar />
<header class="contenedor encabezado">
	<a href={resolve('/')} class="marca">
		<span class="etiqueta">Colegio de Economistas</span>
		<span class="titulo">Durango en Números 2027</span>
	</a>
</header>

<main>
	{@render children()}
</main>

<footer class="contenedor pie">
	<p>
		Durango en Números 2027. Datos públicos y código reproducible en
		<a href="https://github.com/marionomics/durango-en-numeros">el repositorio del proyecto</a>.
	</p>
</footer>

<style>
	.encabezado { padding-top: 0.75rem; padding-bottom: 0.75rem; border-bottom: 1px solid var(--rejilla); }
	.marca { display: flex; flex-direction: column; text-decoration: none; }
	.titulo { font-weight: 700; font-size: 1.05rem; }
	main { min-height: 60vh; }
	.pie { border-top: 1px solid var(--rejilla); margin-top: 3rem; padding-top: 1rem; padding-bottom: 2rem; font-size: 0.85rem; color: var(--texto-2); }
</style>
