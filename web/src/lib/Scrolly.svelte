<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		pasos: { titulo: string; texto: string }[];
		paso?: number;
		grafica: Snippet;
	}
	let { pasos, paso = $bindable(0), grafica }: Props = $props();
	let contenedor: HTMLElement;

	$effect(() => {
		let destruir = () => {};
		import('scrollama').then(({ default: scrollama }) => {
			const s = scrollama();
			s.setup({ step: contenedor.querySelectorAll('.paso'), offset: 0.6 }).onStepEnter(({ index }) => {
				paso = index;
			});
			const ajustar = () => s.resize();
			window.addEventListener('resize', ajustar);
			destruir = () => {
				window.removeEventListener('resize', ajustar);
				s.destroy();
			};
		});
		return () => destruir();
	});
</script>

<div class="scrolly" bind:this={contenedor}>
	<div class="grafica">{@render grafica()}</div>
	<div class="pasos">
		{#each pasos as p, k (p.titulo)}
			<div class="paso" class:activo={k === paso}>
				<h3>{p.titulo}</h3>
				<p>{p.texto}</p>
			</div>
		{/each}
	</div>
</div>

<style>
	.scrolly { position: relative; }
	.grafica { position: sticky; top: 0; background: var(--fondo); padding: 0.5rem 0; z-index: 0; }
	.pasos { position: relative; z-index: 1; }
	.paso {
		margin: 0 0.5rem 70vh; padding: 0.9rem 1rem; background: var(--fondo);
		border: 1px solid var(--contexto); border-radius: 6px; box-shadow: 0 2px 8px rgb(0 0 0 / 0.12); color: var(--texto-2);
	}
	.paso:last-child { margin-bottom: 40vh; }
	.paso.activo { border-color: var(--principal); color: var(--texto); }
	.paso h3 { margin: 0 0 0.3rem; font-size: 1rem; }
	.paso p { margin: 0; }
	@media (min-width: 900px) {
		.scrolly { display: grid; grid-template-columns: 1fr 22rem; gap: 2rem; }
		.grafica { height: 100vh; display: flex; flex-direction: column; justify-content: center; }
		.pasos { padding-top: 30vh; }
	}
</style>
