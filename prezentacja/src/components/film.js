/**
 * Film na slajdzie (D-005). Plik leży w `src/filmy`, importuje go moduł slajdu, a build wkleja go do jednego HTML-a.
 *
 * Film rusza od początku, gdy slajd jest na ekranie i doszedł do kroku `fromStep`, a po wyjściu ze slajdu albo
 * cofnięciu przed ten krok wraca na początek. Na zrzutach i w PDF-ach stoi na sekundzie `still`, a przed swoim
 * krokiem na pierwszej klatce.
 */

import { currentStep } from '../lib/steps.js';

/** Znacznik filmu w prostokącie `x, y, w, h` slajdu. Proporcje prostokąta powinny być takie jak filmu. */
export function film(source, { x = 0, y = 0, w = 1600, h = 900, fromStep = 0, still, loop = true }) {
  const attributes = `data-from-step="${fromStep}" data-still="${still}" ${loop ? 'loop' : ''}`;
  return `<video class="film" src="${source}" ${attributes} muted playsinline preload="auto" style="left: ${x}px; top: ${y}px; width: ${w}px; height: ${h}px"></video>`;
}

/** Zatrzymuje film na sekundzie `time` i czeka, aż klatka będzie gotowa do zrzutu. */
function freeze(video, time) {
  video.pause();
  return new Promise((resolve, reject) => {
    video.addEventListener('seeked', resolve, { once: true });
    video.addEventListener('error', () => reject(new Error(`Nie udało się przewinąć filmu na ${time} s`)), { once: true });
    video.currentTime = time;
  });
}

/** Podpina filmy pod slajdy i kroki. Zwraca `settle`, które ustawia filmy bieżącego slajdu na ich klatkach `still`. */
export function bindFilms(deck) {
  const films = [...deck.getRevealElement().querySelectorAll('video.film')];

  function sync() {
    const current = deck.getCurrentSlide();
    for (const video of films) {
      const section = video.closest('section');
      const due = section === current && currentStep(section) >= Number(video.dataset.fromStep);
      if (due && video.paused) video.play();
      if (!due && !video.paused) video.pause();
      if (!due && section === current) video.currentTime = 0;
    }
  }

  /** Zatrzymuje filmy slajdów `sections`. W widoku druku każdy slajd jest w stanie końcowym, więc film też. */
  function settle(sections) {
    const stillOf = (video) => (deck.isPrintView() || currentStep(video.closest('section')) >= Number(video.dataset.fromStep) ? Number(video.dataset.still) : 0);
    return Promise.all(films.filter((video) => sections.includes(video.closest('section'))).map((video) => freeze(video, stillOf(video))));
  }

  if (deck.isPrintView()) return { settle: () => settle(deck.getSlides()) };
  deck.on('slidechanged', (event) => {
    for (const video of films) if (event.currentSlide.contains(video)) video.currentTime = 0;
    sync();
  });
  deck.on('fragmentshown', sync);
  deck.on('fragmenthidden', sync);
  sync();
  return { settle: () => settle([deck.getCurrentSlide()]) };
}
