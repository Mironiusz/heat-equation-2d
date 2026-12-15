import { gsap } from 'gsap';

/**
 * Animacje slajdów sterowane krokami reveal.js (D-001).
 *
 * Moduł slajdu zwraca z `animate(section)` listę segmentów `[intro, krok1, krok2, ...]`.
 * Każdy segment dopisuje tweeny na koniec wspólnej osi czasu GSAP i dostaje etykietę
 * `s{i}`. Intro (`s0`) gra samo po wejściu na slajd, a każdy kolejny krok to jeden
 * niewidoczny fragment reveal.js, czyli jedno kliknięcie pilota.
 *
 * Stan slajdu wynika zawsze z liczby widocznych fragmentów: krok do przodu jest
 * animowany, a krok wstecz i każdy skok (powrót z następnego slajdu, odświeżenie
 * strony, wybór z przeglądu) ustawiają stan natychmiast.
 */

const MARKER = 'step-marker';

/**
 * Przeglądarka nie rysuje zasłoniętego okna, a GSAP po takiej przerwie domyślnie dogrywa animację od miejsca, w którym stanęła.
 * Prezentacja i okno prezentera rozjeżdżałyby się wtedy o czas zasłonięcia, więc animacje trzymają się zegara.
 */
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

/** Krok, do którego doszedł slajd: 0 to intro, a każde kliknięcie dodaje jeden. */
export function currentStep(section) {
  return section.querySelectorAll(`:scope > .${MARKER}.visible`).length;
}

/**
 * Podpina osie czasu slajdów pod zdarzenia reveal.js. Po każdej zmianie kroku woła `onStep(section, step, played)`,
 * gdzie `played` mówi, czy krok się odgrywa (krok do przodu i wejście na początek slajdu), czy stan wskakuje od razu.
 * Dzięki temu film na slajdzie korzysta z tej samej decyzji, a nie zgaduje jej drugi raz.
 */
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

  /**
   * Odgrywa krok od jego początku. Gdy poprzedni krok jeszcze trwa, jego animacja od razu skacze na koniec.
   * Zegar GSAP jest odświeżany tuż przed startem, bo w zasłoniętym oknie stoi i krok zacząłby się w przeszłości.
   */
  function play(section, step) {
    const entry = timelines.get(section);
    stop();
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

  /**
   * Zdarzenia fragmentów przychodzą też przy zmianie slajdu, w nieustalonej kolejności
   * względem `slidechanged`. Porównanie z ostatnio zastosowanym krokiem robi z nich no-op.
   */
  function onFragmentChange() {
    const section = deck.getCurrentSlide();
    const entry = timelines.get(section);
    const step = currentStep(section);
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
    /** Doprowadza trwającą animację do końca (używane przez skrypt zrzutów ekranu). */
    settle() {
      playhead?.progress(1);
      stop();
    },
  };
}
