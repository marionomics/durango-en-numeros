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

export interface PuntoX {
	x: string;
	v: number;
}

export interface EjeDesempeno {
	corte: string;
	anio: number;
	total: { durango: number; pais: number };
	estimacion_2026: { durango: number; pais: number; baja: number; alta: number };
	grupos: { grupo: string; durango: number; pais: number }[];
}

export interface EjeChoques {
	corte: string;
	autopartes: {
		serie: PuntoX[];
		unidad: string;
		pico: PuntoX;
		piso: PuntoX;
		ultimo: PuntoX;
		fuente: string;
	};
	ropa_madera: { series: Record<string, PuntoX[]>; unidad: string; fuente: string };
	remesas: {
		series: Record<string, PuntoX[]>;
		unidad: string;
		ultimo: Record<string, number>;
		trimestre: string;
		fuente: string;
	};
	becerros: { serie: PuntoX[]; unidad: string; anual: Record<string, number>; corte: string; fuente: string };
}

export interface EjeInternos {
	corte: string;
	construccion: {
		series: Record<'publico' | 'privado' | 'agua_riego_saneamiento', PuntoX[]>;
		meses: number;
		anio: number;
		unidad: string;
		privado_vs_2018: { durango: number; pais: number };
		total_anual: { durango: number; pais: number };
		fuente: string;
	};
	finanzas: {
		series: Record<'inversion' | 'intereses', PuntoX[]>;
		unidad: string;
		cruce: number;
		anio: number;
		ultimo: { inversion_mdp: number; intereses_mdp: number; pct_inversion: number; pct_inversion_2010: number };
		fuente: string;
	};
}

interface InflacionArea {
	periodo: string;
	durango: number;
	pais: number;
	torreon: number;
	lugar_durango: number;
	n_ciudades: number;
}

export interface EjePrecios {
	corte: string;
	mensual: InflacionArea;
	quincenal: InflacionArea;
	ciudades: { ciudad: string; v: number }[];
	pais: { subyacente: number; no_subyacente: number };
	componentes: { nombre: string; v: number }[];
	destacados: Record<string, number>;
	canasta: { linea: string; ambito: string; pesos: number; pesos_hace_un_anio: number; var: number }[];
	salarios: {
		mes: string;
		imss: { ini: number; fin: number; nominal: number; real: number; inflacion: number };
		minimo: { anterior: number; nuevo: number; var: number; mensual: number; real_esperado: number };
	};
	familia: { personas: number; canasta: number; pct_minimo: number };
	municipios: { municipio: string; puestos: number; salario: number; nominal: number; real: number; vigilar: boolean }[];
	expectativas: { general_2027: number; subyacente_2027: number; general_2026: number; encuesta: string };
}
