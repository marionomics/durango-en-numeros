<script lang="ts">
	import { resolve } from '$app/paths';

	interface Propuesta {
		titulo: string;
		plazo: 'Corto plazo' | 'Mediano plazo' | 'Largo plazo';
		texto: string;
		responsables?: string;
		eje?: { nombre: string; ruta: string };
	}

	const internos = resolve('/ejes/internos');
	const choques = resolve('/ejes/choques');
	const oportunidades = resolve('/ejes/oportunidades');

	const lineas: { titulo: string; propuestas: Propuesta[] }[] = [
		{
			titulo: 'Corregir los factores internos',
			propuestas: [
				{
					titulo: 'Un registro público de inversiones anunciadas, con avance trimestral',
					plazo: 'Corto plazo',
					texto: 'Para cada proyecto: monto, empleos prometidos, empleos registrados en el IMSS, tamaño en el DENUE y trámites ambientales. Frente a 16,373 empleos anunciados, el empleo formal en manufactura creció en 3,787 puestos.',
					responsables: 'Secretaría de Desarrollo Económico, con el Colegio de Economistas como verificador externo.',
					eje: { nombre: 'Factores internos', ruta: internos }
				},
				{
					titulo: 'Evaluar los incentivos por lo que dejan',
					plazo: 'Corto plazo',
					texto: 'Un tablero que mida, por cada inversión con incentivo, el empleo por millón de dólares, el salario, la proveeduría local y el agua y la electricidad que consume por empleo.',
					responsables: 'Gobierno estatal y Congreso local.'
				},
				{
					titulo: 'Recuperar el margen fiscal',
					plazo: 'Mediano plazo',
					texto: 'Recomponer la deuda hacia el largo plazo, publicar un tablero de deuda y proteger la inversión pública antes de comprometer nuevos incentivos. Desde 2023, los intereses de la deuda superan a la inversión pública.',
					responsables: 'Secretaría de Finanzas y Congreso local.',
					eje: { nombre: 'Factores internos', ruta: internos }
				},
				{
					titulo: 'Ingresos propios en los municipios más dependientes',
					plazo: 'Mediano plazo',
					texto: 'Nueve de los 39 municipios recaudan menos de 5% de sus ingresos. Modernizar el catastro elevó la recaudación del predial en los municipios mexicanos que lo hicieron.',
					responsables: 'Ayuntamientos, con apoyo del gobierno estatal para catastro y predial.'
				}
			]
		},
		{
			titulo: 'Amortiguar los choques externos',
			propuestas: [
				{
					titulo: 'Atender primero a los municipios donde coinciden los choques',
					plazo: 'Corto plazo',
					texto: 'Ganado, remesas e informalidad coinciden en los mismos municipios rurales. Se mide con el empleo y las remesas municipales de cada trimestre.',
					responsables: 'Gobierno estatal, SADER y Unión Ganadera.',
					eje: { nombre: 'Choques externos', ruta: choques }
				},
				{
					titulo: 'Las remesas como ahorro e inversión',
					plazo: 'Mediano plazo',
					texto: 'Inclusión financiera de quienes las reciben y la diáspora como canal de inversión, empezando por los Valles, donde las remesas superan los 3 mil dólares por habitante.',
					eje: { nombre: 'Choques externos', ruta: choques }
				},
				{
					titulo: 'Un balance hídrico y eléctrico público para las inversiones grandes',
					plazo: 'Corto plazo',
					texto: 'Antes de aprobar proyectos como el centro de datos de 250 MW, conocer de qué fuentes se abastecerán de agua y electricidad, y reducir las pérdidas de la red antes de buscar nuevas fuentes.',
					responsables: 'Conagua, gobierno estatal y organismos operadores.'
				},
				{
					titulo: 'Preparar a los municipios mineros para cuando baje la producción',
					plazo: 'Mediano plazo',
					texto: 'Un plan para cada municipio minero, con proveeduría local mientras haya producción y otras actividades para después del cierre. Se mide con la producción mensual por municipio y el empleo formal fuera de la minería.',
					responsables: 'Gobierno estatal, ayuntamientos y empresas mineras.'
				}
			]
		},
		{
			titulo: 'Impulsar los sectores en los que Durango ya es competitivo',
			propuestas: [
				{
					titulo: 'Subir de valor en autopartes',
					plazo: 'Mediano plazo',
					texto: 'Programas de desarrollo de proveedores locales, ingeniería y pruebas, para que cada empleo genere más que el 42% del valor que genera en el país.',
					responsables: 'Clúster automotriz, universidades y gobierno estatal.',
					eje: { nombre: 'Oportunidades de crecimiento', ruta: oportunidades }
				},
				{
					titulo: 'Defender la madera y la confección',
					plazo: 'Corto plazo',
					texto: 'Capacitación sectorial para los trabajadores desplazados y acompañamiento a las empresas ante el arancel 232 y la revisión del T-MEC.',
					responsables: 'Gobierno estatal y cámaras del sector.',
					eje: { nombre: 'Choques externos', ruta: choques }
				},
				{
					titulo: 'Procesar en el estado el ganado que hoy se exporta en pie',
					plazo: 'Largo plazo',
					texto: 'Evaluar si conviene procesar en el estado la carne y la leche, dentro de la industria de alimentos, donde Durango ya es 52% más productivo que el país. Falta un estudio de costos antes de invertir.',
					responsables: 'Gobierno estatal, SADER y productores.',
					eje: { nombre: 'Oportunidades de crecimiento', ruta: oportunidades }
				}
			]
		}
	];
	const total = lineas.reduce((s, l) => s + l.propuestas.length, 0);
</script>

<svelte:head>
	<title>Propuestas · Durango en Números 2027</title>
	<meta name="description" content="Propuestas para amortiguar los choques externos, corregir los factores internos e impulsar los sectores competitivos de Durango." />
</svelte:head>

<article class="contenedor pagina-eje">
	<p class="etiqueta eje">Qué proponemos</p>
	<h1>Propuestas</h1>
	<p class="titular">
		<strong>{total} propuestas en tres líneas:</strong> corregir los factores internos, amortiguar los choques
		externos e impulsar los sectores en los que Durango ya es competitivo.
	</p>
	<p>
		Son puntos de partida para discutirse con las instancias responsables de ejecutarlas, no recetas cerradas. Cada una indica su plazo y, cuando ya están definidos, sus responsables.
	</p>

	{#each lineas as l (l.titulo)}
		<h2>{l.titulo}</h2>
		<ol class="propuestas">
			{#each l.propuestas as p (p.titulo)}
				<li>
					<p class="etiqueta">{p.plazo}</p>
					<h3>{p.titulo}</h3>
					<p>{p.texto}</p>
					<p class="fuente">
						{#if p.responsables}Responsables: {p.responsables}{/if}
						{#if p.eje}Diagnóstico: <a href={p.eje.ruta}>{p.eje.nombre}</a>.{/if}
					</p>
				</li>
			{/each}
		</ol>
	{/each}

	<section class="cierre">
		<p>Las referencias y la evidencia de cada propuesta estarán en el reporte Durango en Números 2027.</p>
	</section>
</article>

<style>
	.propuestas { list-style: none; padding: 0; margin: 0; }
	.propuestas li { border-top: 1px solid var(--rejilla); padding: 0.8rem 0; }
	.propuestas h3 { font-size: 1.05rem; margin: 0.15rem 0 0.35rem; }
	.propuestas p { margin: 0.3rem 0; }
</style>
