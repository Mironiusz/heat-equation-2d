/**
 * Film gra tylko w kroku `fromStep` i zostaje na ostatniej klatce. Przed tym krokiem stoi na pierwszej klatce,
 * a po kroku wstecz i po skoku od razu na ostatniej, więc obraz w spoczynku zależy tylko od numeru kroku.
 * Film w pętli gra od swojego kroku bez przerwy, a na zrzutach i w PDF-ach stoi na sekundzie `still`.
 */

import { isSlideVisible } from '../lib/visibility.js';

/** Prostokąt `x, y, w, h` powinien mieć proporcje filmu. `still` jest potrzebne tylko z `loop: true`. */
export function film(source, { x = 0, y = 0, w = 1600, h = 900, fromStep = 0, loop = false, still }) {
  const looped = loop ? `loop data-still="${still}"` : '';
  const attributes = `data-from-step="${fromStep}" ${looped} muted playsinline preload="auto"`;
  const place = `left: ${x}px; top: ${y}px; width: ${w}px; height: ${h}px`;
  return `<video class="film" src="${source}" ${attributes} style="${place}"></video>`;
}

/** Wartość `data[key]` dla klatki, którą film właśnie pokazuje. `data` to plik JSON zapisany razem z filmem. */
export function valueAt(video, data, key) {
  const values = data[key];
  return values[Math.min(values.length - 1, Math.floor(video.currentTime * data.fps))];
}

/** Dopiero z metadanymi wiadomo, ile film trwa, czyli gdzie jest ostatnia klatka. */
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

function start(video) {
  video.currentTime = 0;
  video.play().catch((error) => {
    // Klik, który przyjdzie, zanim film ruszy, przerywa `play`. To zwykła sytuacja, a nie błąd.
    if (error.name !== 'AbortError') throw error;
  });
}

/** Sekunda, na której film stoi w spoczynku w kroku `step`. */
function restingTime(video, step) {
  if (step < Number(video.dataset.fromStep)) return 0;
  return video.loop ? Number(video.dataset.still) : video.duration;
}

/** Czeka na `seeked`, bo dopiero wtedy klatka jest gotowa do zrzutu. */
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

/** `played` w `show` mówi, czy krok się odgrywa, czy wskakuje od razu. Decyduje o tym `bindTimelines`. */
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

    show(section, step, played) {
      steps.set(section, step);
      for (const video of films) {
        if (sectionOf(video) === section) place(video, step, played);
        else video.pause();
      }
    },

    /** Ustawia widoczne filmy na klatkach spoczynku przed zrzutem. */
    settle() {
      const visible = films.filter((video) => isSlideVisible(sectionOf(video)));
      return Promise.all(visible.map((video) => freeze(video, restingTime(video, steps.get(sectionOf(video))))));
    },
  };
}
