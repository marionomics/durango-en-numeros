/** Duración de una transición: 0 si la persona pidió reducir el movimiento (o si no hay navegador). */
export function duracion(ms: number): number {
	if (typeof globalThis.matchMedia !== 'function') return 0;
	return globalThis.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : ms;
}
