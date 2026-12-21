import { describe, expect, it } from 'vitest';
import { buscar, normalizar } from './buscar';
import type { Municipio } from './datos';

const m = (nombre: string, slug: string): Municipio => ({ cvegeo: '', slug, nombre, region: '', poblacion: 0 });
const lista = [
	m('Durango', 'durango'),
	m('Gómez Palacio', 'gomez-palacio'),
	m('Peñón Blanco', 'penon-blanco'),
	m('San Juan del Río', 'san-juan-del-rio'),
	m('Santiago Papasquiaro', 'santiago-papasquiaro'),
	m('Lerdo', 'lerdo')
];

describe('buscar', () => {
	it('ignora acentos y ñ', () => {
		expect(normalizar('Peñón')).toBe('penon');
		expect(buscar('penon', lista)[0].slug).toBe('penon-blanco');
		expect(buscar('Peñón', lista)[0].slug).toBe('penon-blanco');
	});
	it('encuentra Gómez Palacio primero con "gomez"', () => {
		expect(buscar('gomez', lista)[0].slug).toBe('gomez-palacio');
	});
	it('devuelve vacío sin texto', () => {
		expect(buscar('', lista)).toEqual([]);
		expect(buscar('   ', lista)).toEqual([]);
	});
	it('prefiere coincidencia al inicio de palabra', () => {
		// "rio" está al inicio de palabra en San Juan del Río; "do" en medio de Durango y Lerdo
		expect(buscar('rio', lista)[0].slug).toBe('san-juan-del-rio');
		const r = buscar('pa', lista).map((x) => x.slug);
		expect(r.indexOf('gomez-palacio')).toBeLessThan(r.length);
		expect(r[0]).not.toBe('durango');
	});
});
