import { afterEach, describe, expect, it, vi } from 'vitest';
import { duracion } from './movimiento';

const simular = (reduce: boolean) =>
	vi.stubGlobal('matchMedia', (q: string) => ({ matches: reduce && q.includes('reduce'), media: q }));

describe('duracion', () => {
	afterEach(() => vi.unstubAllGlobals());
	it('es 0 con movimiento reducido', () => {
		simular(true);
		expect(duracion(400)).toBe(0);
	});
	it('respeta la duración sin preferencia', () => {
		simular(false);
		expect(duracion(400)).toBe(400);
	});
});
