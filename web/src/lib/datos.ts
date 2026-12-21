import { asset } from '$app/paths';
import type { AssetPath } from '$app/types';

/** Carga un JSON de web/static/datos/ respetando la ruta base del sitio. */
export async function cargar<T>(ruta: string, fetch: typeof globalThis.fetch): Promise<T> {
	const r = await fetch(asset(`datos/${ruta}` as AssetPath));
	if (!r.ok) throw new Error(`No se pudo cargar ${ruta}: ${r.status}`);
	return (await r.json()) as T;
}

export interface Indicador {
	clave: string;
	etiqueta: string;
	valor: number | null;
	unidad: string;
	fuente: string;
	corte: string;
	valor_estado?: number;
	nota?: string | null;
}

export interface Municipio {
	cvegeo: string;
	slug: string;
	nombre: string;
	region: string;
	poblacion: number;
}

export interface Punto {
	codigo: string;
	actividad: string;
	empleo: number;
	cl: number;
	ventaja_pp: number;
	cuadrante: 'motor' | 'en_riesgo' | 'emergente' | 'rezagado';
}

export interface FichaMunicipal extends Municipio {
	indicadores: Indicador[];
	comparables: (Municipio & { indicadores: Indicador[] })[];
	serie_imss: { fecha: string; puestos: number }[];
	nota_serie: string | null;
	alertas: string[];
	sector_principal: string | null;
	matriz: { fuente: 'censos' | 'imss'; periodo: string; puntos: Punto[] } | null;
	corte: string;
}
