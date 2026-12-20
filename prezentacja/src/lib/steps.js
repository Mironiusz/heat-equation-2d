/**
 * `animate(section)` slajdu zwraca segmenty `[intro, krok1, krok2, ...]`, które dopisują się po kolei do jednej osi
 * czasu GSAP. Krok to jeden niewidoczny fragment reveal.js, czyli jedno kliknięcie. Krok do przodu jest animowany,
 * a krok wstecz i każdy skok ustawiają stan natychmiast.
 *
 * Segment nie może zaczynać się od `tl.set`. Taka zmiana leży dokładnie na granicy kroków, więc działa już
 * w poprzednim. Zamiast niej jest krótkie `tl.to`.
 */

import { gsap } from 'gsap';

const MARKER = 'step-marker';

// Przeglądarka nie rysuje zasłoniętego okna, a GSAP domyślnie dogrywa potem animację od miejsca, w którym stanęła.
// Prezentacja i okno prezentera rozjeżdżałyby się o ten czas, więc animacje trzymają się zegara.
gsap.ticker.lagSmoothing(0);

export function buildTimeline(segments) {
  const tl = gsap.timeline({ paused: true });
  segments.forEach((segment, i) => {
    segment?.(tl);
    tl.addLabel(`s${i}`);
  });
  return { tl, stepCount: segments.length - 1, step: null };
}

export function addStepMarkers(section, count) {
  for (let i = 0; i < count; i++) {
    const marker = document.createElement('span');
    marker.className = `fragment ${MARKER}`;
    marker.setAttribute('aria-hidden', 'true');
    section.append(marker);
  }
}

/** 0 to intro, a każde kliknięcie dodaje jeden. */
export function currentStep(section) {
  return section.querySelectorAll(`:scope > .${MARKER}.visible`).length;
}

/** `played` w `onStep` mówi, czy krok się odgrywa, czy stan wskakuje od razu. Z tej samej decyzji korzystają filmy. */
export function bindTimelines(deck, timelines, onStep) {
  let playhead = null;

  function stop() {
    playhead?.kill();
    playhead = null;
  }

  function jump(section, step) {
    const entry = timelines.get(section);
    stop();
    entry.tl.pause().seek(`s${step}`);
    entry.step = step;
    onStep(section, step, false);
  }

  /** Odgrywa krok od jego początku. Gdy poprzedni jeszcze trwa, jego animacja od razu skacze na koniec. */
  function play(section, step) {
    const entry = timelines.get(section);
    stop();
    // W zasłoniętym oknie zegar GSAP stoi i bez odświeżenia krok zacząłby się w przeszłości.
    gsap.ticker.tick();
    entry.tl.pause().seek(step ? `s${step - 1}` : 0);
    playhead = entry.tl.tweenTo(`s${step}`);
    entry.step = step;
    onStep(section, step, true);
  }

  function enter(section) {
    const step = currentStep(section);
    if (step === 0) play(section, 0);
    else jump(section, step);
  }

  function onFragmentChange() {
    const section = deck.getCurrentSlide();
    const entry = timelines.get(section);
    const step = currentStep(section);
    // Te zdarzenia przychodzą też przy zmianie slajdu, przed `slidechanged` albo po nim. Krok jest wtedy ten sam.
    if (step === entry.step) return;
    if (entry.step !== null && step === entry.step + 1) play(section, step);
    else jump(section, step);
  }

  deck.on('ready', (event) => {
    if (deck.isPrintView()) for (const [section, entry] of timelines) jump(section, entry.stepCount);
    else enter(event.currentSlide);
  });
  deck.on('slidechanged', (event) => enter(event.currentSlide));
  deck.on('fragmentshown', onFragmentChange);
  deck.on('fragmenthidden', onFragmentChange);

  return {
    /** Kończy trwającą animację przed zrzutem. */
    settle() {
      playhead?.progress(1);
      stop();
    },
  };
}
