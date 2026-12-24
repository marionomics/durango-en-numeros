import { cargar, type EjeDesempeno } from '#lib/datos.js';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ fetch }) => ({ eje: await cargar<EjeDesempeno>('estado/desempeno.json', fetch) });
