import type { Indicador } from './datos';

const fmt = (v: number, dec: number) =>
	v.toLocaleString('es-MX', { minimumFractionDigits: dec, maximumFractionDigits: dec });

/** Número con su unidad, en formato es-MX. `signo` antepone + a los positivos (para cambios). */
export function cifra(v: number, unidad: string, signo = false): string {
	const dec = Math.abs(v) >= 1000 ? 0 : 1;
	const s = (signo && v > 0 ? '+' : '') + fmt(v, dec).replace('-', '−');
	return unidad === '%' ? `${s}%` : `${s} ${unidad}`;
}

const SIN_DATO = 'Sin dato suficiente para este indicador.';

/** Oración formal que compara el municipio con el estado. */
export function frase(ind: Indicador, nombre: string): string {
	if (ind.valor === null) return SIN_DATO;
	const v = ind.valor;
	const e = ind.valor_estado;
	const est = (signo = false) => (e === undefined ? '' : cifra(e, ind.unidad, signo));
	switch (ind.clave) {
		case 'crec_imss_anual_pct':
			return `En ${nombre}, el empleo formal cambió ${cifra(v, '%', true)} en el último año; en el estado, ${est(true)}.`;
		case 'puestos_imss_por_100_15a64':
			return `${nombre} tiene ${fmt(v, 1)} puestos formales por cada 100 personas de 15 a 64 años; en el estado, ${e === undefined ? '' : fmt(e, 1)}.`;
		case 'salario_pct_estatal':
			return `El salario diario de cotización en ${nombre} equivale a ${cifra(v, '%')} del promedio estatal.`;
		case 'crec_pob_2020_2025_pct':
			return `La población de ${nombre} cambió ${cifra(v, '%', true)} de 2020 a 2025; la del estado, ${est(true)}.`;
		case 'remesas_usd_por_habitante':
			return `${nombre} recibió ${cifra(v, 'dólares')} de remesas por habitante en los últimos cuatro trimestres; el estado, ${est()}.`;
		case 'censo_va_por_ocupado_miles':
			return `El valor agregado por persona ocupada en ${nombre} es de ${cifra(v, 'miles de pesos')}; en el estado, ${est()}.`;
		default:
			return `${ind.etiqueta}: ${cifra(v, ind.unidad)}.`;
	}
}

/** Notas de los comparables (p. ej. un valor ajustado) que no coinciden con la del municipio, para el pie. */
export function notasDeComparables(
	ficha: { indicadores: Indicador[]; comparables: { nombre: string; indicadores: Indicador[] }[] },
	indice: number
): string[] {
	const propia = ficha.indicadores[indice].nota ?? null;
	return ficha.comparables
		.map((c) => ({ nombre: c.nombre, nota: c.indicadores[indice].nota ?? null }))
		.filter((c) => c.nota && c.nota !== propia)
		.map((c) => `${c.nombre}: ${c.nota}`);
}

/** Número con signo: + en positivos y − tipográfico en negativos. */
export function conSigno(v: number, dec: number): string {
	return (v > 0 ? '+' : '') + fmt(v, dec).replace('-', '−');
}

/** Línea de fuentes de una lista de indicadores, sin repetir fuente y corte. */
export function fuentesDeIndicadores(inds: Indicador[]): string {
	const vistas = [...new Set(inds.map((i) => `${i.fuente}, ${i.corte}`))];
	return `Fuentes: ${vistas.join('; ')}.`;
}
