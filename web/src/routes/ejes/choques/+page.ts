import { cargar, type EjeChoques } from '#lib/datos.js';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ fetch }) => ({ eje: await cargar<EjeChoques>('estado/choques.json', fetch) });
