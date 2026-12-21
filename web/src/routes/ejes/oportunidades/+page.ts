import { cargar, type Punto } from '#lib/datos.js';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ fetch }) => {
	const op = await cargar<{ corte: string; min_po: number; conteo: Record<Punto['cuadrante'], number>; puntos: Punto[] }>(
		'estado/oportunidades.json',
		fetch
	);
	return { op };
};
