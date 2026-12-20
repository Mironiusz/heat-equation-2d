/** Liczba całkowita z odstępami co trzy cyfry, np. `grouped(562500)` daje "562 500". */
export function grouped(v) {
  return String(Math.round(v)).replace(/\B(?=(\d{3})+$)/g, '\u00A0');
}
