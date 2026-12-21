import type { Municipio } from './datos';

export function normalizar(s: string): string {
	return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
}

/** Municipios que contienen el texto; primero los que lo tienen al inicio de una palabra. */
export function buscar(q: string, municipios: Municipio[]): Municipio[] {
	const t = normalizar(q);
	if (!t) return [];
	const puntuados: [number, Municipio][] = [];
	for (const m of municipios) {
		const n = normalizar(m.nombre);
		if (!n.includes(t)) continue;
		const alInicio = n.split(/\s+/).some((p) => p.startsWith(t));
		puntuados.push([n.startsWith(t) ? 0 : alInicio ? 1 : 2, m]);
	}
	return puntuados
		.sort((a, b) => a[0] - b[0] || a[1].nombre.localeCompare(b[1].nombre, 'es'))
		.map(([, m]) => m);
}
