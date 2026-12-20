/**
 * Na siatce z izolowanym brzegiem drgania własne to kosinusy i każde gaśnie niezależnie od reszty. Pole w dowolnej
 * chwili to współczynniki startowe razy wzmocnienia, tak jak w solverze `heat2d`. Nie ma tu historii kroków, więc
 * oś czasu slajdu może skakać w obie strony, a wynik jest zawsze ten sam.
 */

/** Ortonormalna macierz `n x n` (wiersz to drganie, kolumna to węzeł) i wartości własne drgań. */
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

/** `a * b`, a z `transposeA` `a^T * b`. */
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

/** Pola i współczynniki to tablice `n * n` zapisane wierszami. */
export function createPlate(n) {
  const { basis, values } = cosineBasis(n);
  const basisT = transpose(basis, n);
  return {
    decompose: (field) => multiply(multiply(basis, field, n, false), basisT, n, false),
    /**
     * `gain(mu)` mówi, przez ile mnoży się drganie o wartości własnej `mu`. Przy `r = alpha * dt / dx^2` rozwiązanie
     * dokładne daje `exp(-r * mu)`, jawny Euler `1 - r * mu`, a Crank-Nicolson `(1 - r * mu / 2) / (1 + r * mu / 2)`.
     */
    compose(coefficients, gain = () => 1) {
      const scaled = new Float64Array(n * n);
      for (let p = 0; p < n; p++)
        for (let q = 0; q < n; q++) scaled[p * n + q] = coefficients[p * n + q] * gain(values[p] + values[q]);
      return multiply(multiply(basis, scaled, n, true), basis, n, false);
    },
  };
}

/** Pole z funkcji `f(x, y)` na środkach oczek, `x` i `y` od 0 do 1. */
export function sampleField(n, f) {
  return Float64Array.from({ length: n * n }, (_, k) => f(((k % n) + 0.5) / n, (Math.floor(k / n) + 0.5) / n));
}
