/**
 * Płytka i pręt w bazie drgań własnych: ten sam pomysł, którym liczy solver heat2d (D-006).
 *
 * Na równej siatce z izolowanym brzegiem drgania własne to kosinusy, a każde gaśnie niezależnie od reszty.
 * Pole w dowolnej chwili to więc współczynniki startowe razy wzmocnienie każdego drgania. Nie ma tu historii
 * kroków, więc oś czasu slajdu może skakać do przodu i do tyłu, a wynik jest zawsze ten sam.
 *
 * Wzmocnienie dostaje `mu`, czyli wartość własną operatora przewodzenia w jednostkach siatki (od 0 do 4 w 1D
 * i od 0 do 8 w 2D). Przy `r = alpha * dt / dx^2`: dokładnie `exp(-r * mu)`, jawny Euler `1 - r * mu`,
 * Crank-Nicolson `(1 - r * mu / 2) / (1 + r * mu / 2)`.
 */

/** Ortonormalna macierz kosinusów `n x n` (wiersz to drganie, kolumna to węzeł) i wartości własne drgań. */
function cosineBasis(n) {
  const basis = new Float64Array(n * n);
  const values = new Float64Array(n);
  for (let k = 0; k < n; k++) {
    const norm = Math.sqrt((k === 0 ? 1 : 2) / n);
    values[k] = 2 - 2 * Math.cos((Math.PI * k) / n);
    for (let i = 0; i < n; i++) basis[k * n + i] = norm * Math.cos((Math.PI * k * (i + 0.5)) / n);
  }
  return { basis, values };
}

/** Iloczyn macierzy `n x n`: `a * b`, a z `transposeA` `a^T * b`. */
function multiply(a, b, n, transposeA) {
  const out = new Float64Array(n * n);
  for (let i = 0; i < n; i++) {
    for (let k = 0; k < n; k++) {
      const factor = transposeA ? a[k * n + i] : a[i * n + k];
      if (factor === 0) continue;
      for (let j = 0; j < n; j++) out[i * n + j] += factor * b[k * n + j];
    }
  }
  return out;
}

function transpose(a, n) {
  const out = new Float64Array(n * n);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) out[j * n + i] = a[i * n + j];
  return out;
}

/** Kwadratowa płytka `n x n`. Pola to tablice `n * n`, pierwszy indeks to wiersz. */
export function createPlate(n) {
  const { basis, values } = cosineBasis(n);
  const basisT = transpose(basis, n);
  return {
    n,
    basis,
    /** Wartość własna drgania `(p, q)`. */
    mu: (p, q) => values[p] + values[q],
    /** Współczynniki drgań pola. */
    decompose: (field) => multiply(multiply(basis, field, n, false), basisT, n, false),
    /** Pole ze współczynników, każdy pomnożony przez `gain(mu, p, q)`. */
    compose(coefficients, gain = () => 1) {
      const scaled = new Float64Array(n * n);
      for (let p = 0; p < n; p++)
        for (let q = 0; q < n; q++) scaled[p * n + q] = coefficients[p * n + q] * gain(values[p] + values[q], p, q);
      return multiply(multiply(basis, scaled, n, true), basis, n, false);
    },
  };
}

/** Pręt z `n` węzłów: `decompose` i `compose` jak w płytce, na tablicach długości `n`. */
export function createRod(n) {
  const { basis, values } = cosineBasis(n);
  return {
    n,
    decompose: (field) =>
      Float64Array.from({ length: n }, (_, k) => field.reduce((sum, u, i) => sum + u * basis[k * n + i], 0)),
    compose(coefficients, gain = () => 1) {
      const out = new Float64Array(n);
      for (let k = 0; k < n; k++) {
        const c = coefficients[k] * gain(values[k], k);
        for (let i = 0; i < n; i++) out[i] += c * basis[k * n + i];
      }
      return out;
    },
  };
}

/** Pole z funkcji `f(x, y)` na środkach oczek, `x` i `y` od 0 do 1. */
export function sampleField(n, f) {
  return Float64Array.from({ length: n * n }, (_, k) => f(((k % n) + 0.5) / n, (Math.floor(k / n) + 0.5) / n));
}

/** Plama ciepła w kształcie Gaussa o środku `(cx, cy)` i szerokości `sigma`. */
export function hotSpot(cx, cy, sigma, height = 1) {
  return (x, y) => height * Math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * sigma ** 2));
}
