import { cargar, type EjeInternos } from '#lib/datos.js';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ fetch }) => ({ eje: await cargar<EjeInternos>('estado/internos.json', fetch) });
