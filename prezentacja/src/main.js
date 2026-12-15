/**
 * Punkt wejścia: składa slajdy z `src/slides/index.js` w sekcje reveal.js, podpina osie czasu GSAP
 * i filmy pod kroki i uruchamia prezentację.
 */

import Reveal from 'reveal.js';
import Notes from 'reveal.js/plugin/notes';
import 'reveal.js/reset.css';
import 'reveal.js/reveal.css';

import '@fontsource/cmu-serif/500.css';
import '@fontsource/cmu-serif/500-italic.css';
import '@fontsource/cmu-serif/700.css';

import './styles/theme.css';

import { bindFilms } from './components/film.js';
import { holdMotion } from './lib/canvas.js';
import { isRehearsal, startRehearsal } from './lib/rehearsal.js';
import { addStepMarkers, bindTimelines, buildTimeline } from './lib/steps.js';
import { token } from './lib/theme.js';
import { typeset } from './lib/typography.js';
import { slides } from './slides/index.js';
import { clock, TIMING } from './slides/timing.js';

/**
 * Notatki prezentera: na górze czas slajdu i docelowa godzina jego końca, a znaczniki [klik] pogrubione,
 * żeby było je widać przy szybkim zerknięciu. Na dole zapowiedź następnego slajdu z jego pola `summary`.
 */
function renderNotes(slide, endsAt, next) {
  const timing = `<p><small>Czas: ${clock(TIMING[slide.id])} - koniec slajdu: ${clock(endsAt)}</small></p>`;
  const upcoming = next ? `<p><em>Dalej: ${next.summary}</em></p>` : '';
  return timing + slide.notes.replaceAll('[klik]', '<strong>[klik]</strong>') + upcoming;
}

/**
 * Buduje `<section>` jednego slajdu.
 *
 * Tło idzie przez reveal.js (`data-background-color`), a nie tylko przez CSS, bo tylko wtedy trafia
 * do widoku druku (PDF). Treść leży w `.slide-frame` o stałym rozmiarze 1600 x 900, która jest punktem
 * odniesienia dla wszystkich współrzędnych slajdu. `data-timing` zasila zegar tempa w widoku prezentera.
 */
function renderSection(slide, number, endsAt, next) {
  const section = document.createElement('section');
  section.id = slide.id;
  section.dataset.backgroundColor = token('--bg');
  section.dataset.timing = TIMING[slide.id];
  section.innerHTML = `<div class="slide-frame">${slide.html}<div class="slide-no">${number}</div></div><aside class="notes">${renderNotes(slide, endsAt, next)}</aside>`;
  typeset(section.querySelector('.slide-frame'));
  return section;
}

/** Notatki slajdu jako czysty tekst w zapisie z `TRESC.md`, czyli z myślnikiem przed każdym punktem listy. */
function plainText(html) {
  const holder = document.createElement('template');
  holder.innerHTML = html.replaceAll('</p>', '</p>\n').replaceAll('<li>', '<li>- ');
  return holder.content.textContent;
}

/**
 * Składa slajdy, uruchamia reveal.js i wystawia `window.__deck` dla skryptów Playwright
 * (`scripts/snapshots.mjs`, `scripts/pdf.mjs`).
 */
async function main() {
  const container = document.querySelector('.reveal .slides');
  const timelines = new Map();
  let elapsed = 0;
  const sections = slides.map((slide, i) => {
    elapsed += TIMING[slide.id];
    return renderSection(slide, `${i + 1}/${slides.length}`, elapsed, slides[i + 1]);
  });

  for (const [i, slide] of slides.entries()) {
    const section = sections[i];
    container.append(section);
    const entry = buildTimeline(slide.animate(section));
    addStepMarkers(section, entry.stepCount);
    timelines.set(section, entry);
  }

  const deck = new Reveal(document.querySelector('.reveal'), {
    width: 1600,
    height: 900,
    margin: 0,
    center: false,
    hash: true,
    controls: false,
    progress: false,
    slideNumber: false,
    transition: 'fade',
    transitionSpeed: 'default',
    backgroundTransition: 'none',
    pdfSeparateFragments: false,
    totalTime: elapsed,
    plugins: [Notes],
  });

  const films = bindFilms(sections);
  const steps = bindTimelines(deck, timelines, films.show);
  await films.ready;
  await deck.initialize();
  if (isRehearsal() && !deck.isPrintView()) startRehearsal(deck, slides);

  window.__deck = {
    reveal: deck,
    settle() {
      holdMotion();
      steps.settle();
      return films.settle();
    },
    slides: slides.map((s, i) => ({
      id: s.id,
      title: s.title,
      notes: plainText(s.notes),
      steps: timelines.get(sections[i]).stepCount,
      timing: TIMING[s.id],
      summary: s.summary ?? '',
    })),
    totalTime: elapsed,
  };
}

main();
