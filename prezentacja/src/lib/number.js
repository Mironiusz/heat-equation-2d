const MINUS = '\u2212';

/**
 * Liczba po polsku: przecinek dziesiętny i prawdziwy znak minus (U+2212), np. `decimal(-1.1)` daje "-1,1"
 * z typograficznym minusem. Zero po zaokrągleniu nie dostaje minusa.
 */
export function decimal(v, digits = 1) {
  const s = Math.abs(v).toFixed(digits).replace('.', ',');
  return v < 0 && Number(s.replace(',', '.')) !== 0 ? `${MINUS}${s}` : s;
}

/** Liczba całkowita z odstępami co trzy cyfry, np. `grouped(562500)` daje "562 500". */
export function grouped(v) {
  return String(Math.round(v)).replace(/\B(?=(\d{3})+$)/g, '\u00A0');
}
