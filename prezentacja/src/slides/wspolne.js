/**
 * Części wspólne kilku slajdów: miejsce filmu z mapą ciepła i wykresem oraz zegar symulacji pod nim (`odleglosc`, `bilans`)
 * i linijka kodu (`rozmycie`, `pod-spodem`).
 */

import { lettering } from '../components/ink.js';
import { drawText } from '../lib/canvas.js';

/** Linijka, która uśrednia sąsiadów. Idzie przez wzór, bo napis zamieniłby minus na półpauzę. */
export const STENCIL = String.raw`\texttt{u += r * (lewy + prawy + gora + dol - 4 * u)}`;

/** Film, na którym po lewej stoi mapa ciepła, a po prawej wykres w czasie. */
export const MAP_AND_PLOT = { x: 60, y: 130, w: 1480, h: 480 };

const CLOCK_X = 290;

/** Podpis zegara, napis o nazwie `zegar`. */
export function clockCaption() {
  return lettering('zegar', 'Czas symulacji', { x: CLOCK_X, y: 700, size: 36, tone: 'k-dim' });
}

/** Maluje czas symulacji z bieżącej klatki filmu. Film jest przyspieszony, więc bez zegara nie widać, ile to trwa naprawdę. */
export function paintClock(ctx, text, { color, alpha }) {
  drawText(ctx, text, [CLOCK_X, 785], { size: 76, color, alpha });
}
