import { describe, expect, it } from 'vitest';
import { corto } from './subsectores';

describe('corto', () => {
	it('usa el nombre del catálogo', () => {
		expect(corto('336', 'Fabricación de equipo de transporte')).toBe('Equipo de transporte');
	});
	it('sin catálogo, corta en la primera coma o punto y coma', () => {
		expect(corto('999', 'Comercio al por menor de algo, y más')).toBe('Comercio al por menor de algo');
		expect(corto('998', 'Extracción de carbón; excepto sal')).toBe('Extracción de carbón');
	});
});
