/**
 * Kolejność slajdów w prezentacji. Nowy slajd: plik w `src/slides`, import tutaj i czas w `timing.js`
 * (docs/conventions.md). Na razie stoją tu tylko przykłady, po jednym na każdą część silnika.
 */

import filmNaKlik from './przyklady/film-na-klik.js';
import filmWTle from './przyklady/film-w-tle.js';
import powierzchnia from './przyklady/powierzchnia.js';
import wykres from './przyklady/wykres.js';
import wzory from './przyklady/wzory.js';

export const slides = [filmWTle, wzory, wykres, powierzchnia, filmNaKlik];
