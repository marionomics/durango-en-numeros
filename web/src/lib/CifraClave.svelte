<script lang="ts">
	interface Props {
		/** La cifra, ya con formato (p. ej. "4.1%"). */
		cifra: string;
		/** Qué mide, en una frase corta. */
		texto: string;
		/** Fuente y corte, en una línea. */
		fuente: string;
	}
	let { cifra, texto, fuente }: Props = $props();
</script>

<div class="cifra-clave">
	<p class="numero">{cifra}</p>
	<p class="texto">{texto}</p>
	<p class="fuente">{fuente}</p>
</div>

<style>
	.cifra-clave { border-top: 2px solid var(--principal); padding-top: 0.6rem; margin: 1.25rem 0 1rem; }
	.numero { font-size: clamp(2.6rem, 13vw, 3.6rem); font-weight: 700; line-height: 1; margin: 0; letter-spacing: -0.01em; }
	.texto { font-size: 1.05rem; font-weight: 600; margin: 0.35rem 0 0; max-width: 30rem; }
	.fuente { margin-top: 0.3rem; }
</style>
