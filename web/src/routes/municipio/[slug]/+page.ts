import { cargar, type FichaMunicipal, type Municipio } from '#lib/datos.js';
import type { Topology } from 'topojson-specification';
import type { EntryGenerator, PageLoad } from './$types';

export const entries: EntryGenerator = async () => {
	const { readFile } = await import('node:fs/promises');
	const lista = JSON.parse(await readFile('static/datos/municipios.json', 'utf8')) as { municipios: Municipio[] };
	return lista.municipios.map((m) => ({ slug: m.slug }));
};

export const load: PageLoad = async ({ params, fetch }) => {
	const [ficha, topo] = await Promise.all([
		cargar<FichaMunicipal>(`municipio/${params.slug}.json`, fetch),
		cargar<Topology>('mapa.topo.json', fetch)
	]);
	return { ficha, topo };
};
