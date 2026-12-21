<script lang="ts">
	import type { PageProps } from './$types';
	let { data }: PageProps = $props();
</script>

<section class="contenedor"><h1>{data.ficha.nombre}</h1></section>
