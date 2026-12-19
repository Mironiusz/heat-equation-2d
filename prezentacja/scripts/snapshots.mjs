/**
 * Zrzuty ekranu każdego slajdu w każdym kroku animacji, z builda offline (dist/index.html).
 * Użycie: npm run build && npm run snapshots [-- id-slajdu ... --firefox]
 *
 * Wynik: snapshots/NN-id-krokK.png, a z `--firefox` snapshots/firefox/NN-id-krokK.png. Najpierw idzie przez kroki
 * do przodu, a potem wraca od ostatniego do pierwszego i porównuje obrazy, bo krok ma wyglądać tak samo z obu stron.
 * Podane `id` zawężają zrzuty i porównanie treści do tych slajdów, a kolejności i brakujących slajdów wtedy nie sprawdza.
 *
 * Kończy się błędem, jeśli tytuł, czas, notatki, liczba kroków albo kolejność slajdów różnią się od `TRESC.md`, strona
 * zgłosi błąd w konsoli albo sięgnie do sieci, slajd nie ma pola `summary`, napis jest mniejszy niż `MIN_TEXT_PX`,
 * wzór czy napis wychodzi poza slajd lub zachodzi na numer slajdu, krok wygląda inaczej przy powrocie albo filmy lub
 * gotowy plik ważą za dużo.
 */

import { readdirSync, statSync } from 'node:fs';
import { mkdir, rm } from 'node:fs/promises';
import { resolve } from 'node:path';
import { clock } from '../src/slides/timing.js';
import { compareContent, compareSlides, readContent } from './content.mjs';
import { goToStep, launchBrowser, openDeck, reportErrors, root } from './deck.mjs';

/** Najmniejszy napis, który widać z końca sali: około 18 pkt na slajdzie o szerokości 960 pkt. */
const MIN_TEXT_PX = 30;

/** Największa waga wszystkich filmów razem i gotowego pliku, w bajtach. */
const MAX_FILMS_BYTES = 25e6;
const MAX_DECK_BYTES = 40e6;

const args = process.argv.slice(2);
const inFirefox = args.includes('--firefox');
const only = new Set(args.filter((arg) => arg !== '--firefox'));
const outDir = resolve(root, 'snapshots', inFirefox ? 'firefox' : '');

/**
 * Sprawdza napisy bieżącego slajdu i zwraca listę uwag. Działa w przeglądarce, więc nie sięga do niczego
 * spoza własnego ciała. Wygaszone napisy pomija.
 */
function inspectInk(minPx) {
  const section = window.__deck.reveal.getCurrentSlide();
  const bounds = section.querySelector('.slide-frame').getBoundingClientRect();
  const corner = section.querySelector('.slide-no').getBoundingClientRect();
  const problems = [];
  for (const el of section.querySelectorAll('.ink')) {
    if (Number(getComputedStyle(el).opacity) === 0) continue;
    const visible = [...el.querySelectorAll('.glyph')].filter(
      (g) => Number(getComputedStyle(g).opacity) > 0 && Number(getComputedStyle(g).fillOpacity) > 0,
    );
    if (!visible.length) continue;
    const name = el.dataset.ink;
    const r = el.getBoundingClientRect();
    if (r.left < bounds.left || r.right > bounds.right || r.top < bounds.top || r.bottom > bounds.bottom)
      problems.push(`${name}: wychodzi poza slajd`);
    if (r.right > corner.left && r.bottom > corner.top) problems.push(`${name}: zachodzi na numer slajdu`);
    for (const text of el.querySelectorAll('text'))
      if (Number(text.getAttribute('font-size')) < minPx) problems.push(`${name}: napis mniejszy niż ${minPx} px`);
  }
  return problems;
}

/** Sprawdza wagę filmów i gotowego pliku. Zwraca listę przekroczonych limitów. */
function inspectWeight() {
  const filmsDir = resolve(root, 'src/filmy');
  const films = readdirSync(filmsDir).filter((name) => name.endsWith('.webm'));
  const weights = [
    [
      'filmy w src/filmy',
      films.reduce((sum, name) => sum + statSync(resolve(filmsDir, name)).size, 0),
      MAX_FILMS_BYTES,
    ],
    ['dist/index.html', statSync(resolve(root, 'dist/index.html')).size, MAX_DECK_BYTES],
  ];
  const inMegabytes = (bytes) => `${(bytes / 1e6).toFixed(1)} MB`;
  for (const [name, bytes, limit] of weights)
    console.log(`Waga: ${name} ${inMegabytes(bytes)} z ${inMegabytes(limit)}`);
  return weights
    .filter(([, bytes, limit]) => bytes > limit)
    .map(([name, bytes, limit]) => `${name}: ${inMegabytes(bytes)}, a limit to ${inMegabytes(limit)}`);
}

await rm(outDir, { recursive: true, force: true });
await mkdir(outDir, { recursive: true });

const browser = await launchBrowser(inFirefox ? 'firefox' : 'chromium');
const errors = inspectWeight();
const page = await openDeck(browser, errors);

const { slides, totalTime } = await page.evaluate(() => ({
  slides: window.__deck.slides,
  totalTime: window.__deck.totalTime,
}));
const content = readContent();
const chosen = slides.filter(({ id }) => only.has(id));
errors.push(...(only.size ? compareSlides(chosen, content) : compareContent(slides, content)));
for (const { id, summary } of slides)
  if (!summary) errors.push(`${id}: brak pola summary (zapowiedź w notatkach poprzedniego slajdu)`);
for (const id of only)
  if (!slides.some((slide) => slide.id === id)) errors.push(`${id}: nie ma takiego slajdu w prezentacji`);
console.log(`Plan czasu: ${clock(totalTime)}, slajdów: ${slides.length}`);

const stops = slides.flatMap((slide, h) =>
  only.size && !only.has(slide.id)
    ? []
    : Array.from({ length: slide.steps + 1 }, (_, step) => ({ h, id: slide.id, step })),
);
for (const stop of stops) {
  await goToStep(page, stop.h, stop.step);
  stop.shot = await page.screenshot({
    path: resolve(outDir, `${String(stop.h + 1).padStart(2, '0')}-${stop.id}-krok${stop.step}.png`),
  });
  errors.push(
    ...(await page.evaluate(inspectInk, MIN_TEXT_PX)).map((problem) => `${stop.id}, krok ${stop.step}: ${problem}`),
  );
}
for (const stop of stops.toReversed()) {
  await goToStep(page, stop.h, stop.step);
  if (!stop.shot.equals(await page.screenshot()))
    errors.push(`${stop.id}, krok ${stop.step}: inny obraz przy powrocie niż w drodze do przodu`);
}

await browser.close();
console.log(`Zapisano ${stops.length} zrzutów w ${outDir}`);
reportErrors(errors);
