/**
 * Kolejność slajdów w prezentacji, ta sama co w `TRESC.md`. Nowy slajd: plik w `src/slides`, import tutaj i czas
 * w `timing.js` (docs/conventions.md).
 */

import aplikacja from './aplikacja.js';
import bilans from './bilans.js';
import dwaWymiary from './dwa-wymiary.js';
import fourier from './fourier.js';
import koniec from './koniec.js';
import laminat from './laminat.js';
import materialy from './materialy.js';
import odleglosc from './odleglosc.js';
import pisanie from './pisanie.js';
import plytka from './plytka.js';
import podSpodem from './pod-spodem.js';
import pytanie from './pytanie.js';
import rozmycie from './rozmycie.js';
import sasiedzi from './sasiedzi.js';
import tytul from './tytul.js';
import wentylator from './wentylator.js';

const phenomenon = [tytul, pytanie, fourier, sasiedzi, dwaWymiary, rozmycie, odleglosc, materialy, plytka, bilans];
const application = [aplikacja, wentylator, pisanie, laminat, podSpodem, koniec];

export const slides = [...phenomenon, ...application];
