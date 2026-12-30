import { cargar, type EjePrecios } from '#lib/datos.js';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ fetch }) => ({ eje: await cargar<EjePrecios>('estado/precios.json', fetch) });
