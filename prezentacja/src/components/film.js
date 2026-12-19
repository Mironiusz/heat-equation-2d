/**
 * Film na slajdzie (D-005, D-009). Plik leży w `src/filmy`, importuje go moduł slajdu, a build wkleja go do jednego HTML-a.
 *
 * Film gra tylko w swoim kroku `fromStep`: rusza od początku, a po końcu zostaje na ostatniej klatce. Przed tym krokiem
 * stoi na pierwszej klatce, a po nim, po kroku wstecz i po skoku od razu na ostatniej, więc obraz w spoczynku zależy
 * tylko od numeru kroku. Film w pętli gra od swojego kroku bez przerwy, a na zrzutach i w PDF-ach stoi na sekundzie `still`.
 */

import { isSlideVisible } from '../lib/visibility.js';

/**
 * Znacznik filmu w prostokącie `x, y, w, h` slajdu. Proporcje prostokąta powinny być takie jak filmu.
 * `still` jest potrzebne tylko z `loop: true`, bo każdy inny film w spoczynku stoi na ostatniej klatce.
 */
export function film(source, { x = 0, y = 0, w = 1600, h = 900, fromStep = 0, loop = false, still }) {
  const looped = loop ? `loop data-still="${still}"` : '';
  return `<video class="film" src="${source}" data-from-step="${fromStep}" ${looped} muted playsinline preload="auto" style="left: ${x}px; top: ${y}px; width: ${w}px; height: ${h}px"></video>`;
}

/** Wartość `data[key]` dla klatki, którą film właśnie pokazuje. `data` to plik JSON zapisany razem z filmem. */
export function valueAt(video, data, key) {
  const values = data[key];
  return values[Math.min(values.length - 1, Math.floor(video.currentTime * data.fps))];
}

/** Czeka na metadane filmu, bo dopiero z nimi wiadomo, ile trwa i gdzie jest ostatnia klatka. */
function metadataOf(video) {
  if (video.readyState >= HTMLMediaElement.HAVE_METADATA) return Promise.resolve();
  return new Promise((resolve, reject) => {
    video.addEventListener('loadedmetadata', resolve, { once: true });
    video.addEventListener(
      'error',
      () => reject(new Error(`Nie udało się wczytać filmu na slajdzie ${video.closest('section').id}`)),
      { once: true },
    );
  });
}

/** Puszcza film od początku. Klik, który przyjdzie, zanim film ruszy, przerywa `play` i jest to zwykła sytuacja, a nie błąd. */
function start(video) {
  video.currentTime = 0;
  video.play().catch((error) => {
    if (error.name !== 'AbortError') throw error;
  });
}

/** Sekunda, na której film stoi w spoczynku, gdy slajd jest w kroku `step`. */
function restingTime(video, step) {
  if (step < Number(video.dataset.fromStep)) return 0;
  return video.loop ? Number(video.dataset.still) : video.duration;
}

/** Zatrzymuje film na sekundzie `time` i czeka, aż klatka będzie gotowa do zrzutu. */
function freeze(video, time) {
  video.pause();
  return new Promise((resolve, reject) => {
    video.addEventListener('seeked', resolve, { once: true });
    video.addEventListener('error', () => reject(new Error(`Nie udało się przewinąć filmu na ${time} s`)), {
      once: true,
    });
    video.currentTime = time;
  });
}

/**
 * Obsługa filmów na slajdach `sections`. O tym, czy krok się odgrywa, czy wskakuje od razu, decyduje `bindTimelines`
 * i podaje to do `show`. `ready` to obietnica wczytania metadanych wszystkich filmów.
 */
export function bindFilms(sections) {
  const films = sections.flatMap((section) => [...section.querySelectorAll('video.film')]);
  const steps = new Map();
  const sectionOf = (video) => video.closest('section');

  function place(video, step, played) {
    const fromStep = Number(video.dataset.fromStep);
    const looping = video.loop && step >= fromStep;
    if (looping && !video.paused) return;
    if (looping || (played && step === fromStep)) {
      start(video);
      return;
    }
    video.pause();
    video.currentTime = restingTime(video, step);
  }

  return {
    ready: Promise.all(films.map(metadataOf)),

    /** Ustawia filmy slajdu `section` w kroku `step`, a filmy innych slajdów zatrzymuje. */
    show(section, step, played) {
      steps.set(section, step);
      for (const video of films) {
        if (sectionOf(video) === section) place(video, step, played);
        else video.pause();
      }
    },

    /** Zatrzymuje filmy widocznych slajdów na klatkach spoczynku i czeka, aż będą gotowe do zrzutu. */
    settle() {
      const visible = films.filter((video) => isSlideVisible(sectionOf(video)));
      return Promise.all(visible.map((video) => freeze(video, restingTime(video, steps.get(sectionOf(video))))));
    },
  };
}
