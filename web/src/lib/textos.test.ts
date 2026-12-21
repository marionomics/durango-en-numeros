import { describe, expect, it } from 'vitest';
import { cifra, frase } from './textos';
import type { Indicador } from './datos';

const base: Indicador = {
	clave: 'crec_imss_anual_pct', etiqueta: 'Empleo formal, cambio anual', valor: 5.2, unidad: '%',
	fuente: 'IMSS', corte: '2026-11', valor_estado: 3.1
};

describe('frase', () => {
	it('da una oración formal con las dos cifras', () => {
		const t = frase(base, 'Lerdo');
		expect(t).toContain('Lerdo');
		expect(t).toContain('+5.2%');
		expect(t).toContain('+3.1%');
		expect(t).toMatch(/\.$/);
	});
	it('sin valor dice que no hay dato suficiente', () => {
		expect(frase({ ...base, valor: null }, 'San Bernardo')).toBe('Sin dato suficiente para este indicador.');
	});
	it('usa formato es-MX', () => {
		expect(cifra(12345.6, 'dólares')).toBe('12,346 dólares');
		expect(cifra(383.71, 'miles de pesos')).toBe('383.7 miles de pesos');
	});
});

describe('notasDeComparables', () => {
	it('devuelve las notas de los comparables distintas a la del municipio', async () => {
		const { notasDeComparables } = await import('./textos');
		const ind = (nota: string | null): Indicador => ({ ...base, nota });
		const ficha = {
			indicadores: [ind('estado')],
			comparables: [
				{ nombre: 'Gómez Palacio', indicadores: [ind('ajustado')] },
				{ nombre: 'Mezquital', indicadores: [ind('estado')] }
			]
		};
		expect(notasDeComparables(ficha, 0)).toEqual(['Gómez Palacio: ajustado']);
	});
});

describe('fuentesDeIndicadores', () => {
	it('junta fuente y corte sin repetir', async () => {
		const { fuentesDeIndicadores } = await import('./textos');
		const i = (fuente: string, corte: string): Indicador => ({ ...base, fuente, corte });
		expect(
			fuentesDeIndicadores([i('IMSS', 'noviembre de 2026'), i('IMSS', 'noviembre de 2026'), i('CONAPO', '2025')])
		).toBe('Fuentes: IMSS, noviembre de 2026; CONAPO, 2025.');
	});
});

describe('conSigno', () => {
	it('usa el signo menos tipográfico y + en positivos', async () => {
		const { conSigno } = await import('./textos');
		expect(conSigno(-3.25, 1)).toBe('−3.3');
		expect(conSigno(2, 1)).toBe('+2.0');
	});
});
