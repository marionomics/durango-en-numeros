/** Utilidades de las gráficas de línea de las páginas de eje. */

export interface PuntoSerie {
	x: string;
	v: number;
}

export interface Serie {
	nombre: string;
	puntos: PuntoSerie[];
	rol: 'principal' | 'comparacion' | 'contexto';
}

/** '2026' → 1 jul. 2026; '2026-11' → 1 nov. 2026; '2026Q3' → mitad del tercer trimestre. Siempre en UTC. */
export function fecha(x: string): Date {
	if (/^\d{4}$/.test(x)) return new Date(Date.UTC(+x, 6, 1));
	const q = /^(\d{4})Q([1-4])$/.exec(x);
	if (q) return new Date(Date.UTC(+q[1], (+q[2] - 1) * 3 + 1, 15));
	const m = /^(\d{4})-(\d{2})$/.exec(x);
	if (m) return new Date(Date.UTC(+m[1], +m[2] - 1, 1));
	throw new Error(`Fecha no reconocida: ${x}`);
}

/**
 * Separa verticalmente las etiquetas de fin de línea (en píxeles) para que no se encimen, conservando el orden.
 * `ys` son las posiciones deseadas; devuelve posiciones con al menos `minimo` píxeles entre vecinas.
 */
export function separar(ys: number[], minimo: number): number[] {
	const orden = ys.map((y, i) => ({ y, i })).sort((a, b) => a.y - b.y);
	const salida = new Array<number>(ys.length);
	let previo = -Infinity;
	for (const { y, i } of orden) {
		const nuevo = Math.max(y, previo + minimo);
		salida[i] = nuevo;
		previo = nuevo;
	}
	return salida;
}

const ORDINALES = ['primer', 'segundo', 'tercer', 'cuarto'];

/** '2026Q3' → 'tercer trimestre de 2026'. */
export function trimestreTexto(t: string): string {
	return `${ORDINALES[+t.slice(-1) - 1]} trimestre de ${t.slice(0, 4)}`;
}
