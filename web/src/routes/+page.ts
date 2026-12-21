import { cargar, type Municipio } from '#lib/datos.js';
import type { Topology } from 'topojson-specification';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ fetch }) => {
	const [portada, lista, topo] = await Promise.all([
		cargar<{ etiqueta: string; cifra: string; texto: string; nota: string; fuente: string; corte: string }>(
			'portada.json',
			fetch
		),
		cargar<{ municipios: Municipio[] }>('municipios.json', fetch),
		cargar<Topology>('mapa.topo.json', fetch)
	]);
	return { portada, municipios: lista.municipios, topo };
};
