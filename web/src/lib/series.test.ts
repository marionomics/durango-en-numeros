import { describe, expect, it } from 'vitest';
import { fecha, separar, trimestreTexto } from './series';

describe('fecha', () => {
	it('lee años, meses y trimestres', () => {
		expect(fecha('2026').getUTCFullYear()).toBe(2026);
		expect(fecha('2026-11').getUTCMonth()).toBe(10);
		expect(fecha('2026Q3').getUTCMonth()).toBe(7);
	});
	it('rechaza formatos desconocidos', () => {
		expect(() => fecha('nov-2026')).toThrow();
	});
});

describe('separar', () => {
	it('deja las etiquetas separadas sin cambiar su orden', () => {
		const s = separar([50, 52, 10, 51], 12);
		expect(s[2]).toBe(10);
		const ordenadas = [s[0], s[3], s[1]];
		for (let k = 1; k < ordenadas.length; k++) expect(ordenadas[k] - ordenadas[k - 1]).toBeGreaterThanOrEqual(12);
	});
	it('no mueve etiquetas que ya están separadas', () => {
		expect(separar([0, 30, 60], 12)).toEqual([0, 30, 60]);
	});
});

describe('trimestreTexto', () => {
	it('escribe el trimestre en palabras', () => {
		expect(trimestreTexto('2026Q3')).toBe('tercer trimestre de 2026');
	});
});
