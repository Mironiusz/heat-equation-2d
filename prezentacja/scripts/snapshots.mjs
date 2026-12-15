/**
 * Zrzuty ekranu każdego slajdu w każdym kroku animacji, z builda offline (dist/index.html).
 * Użycie: npm run build && npm run snapshots [-- id-slajdu ...]
 *
 * Wynik: snapshots/NN-id-krokK.png. Kończy się błędem, jeśli strona zgłosi błąd w konsoli, sięgnie do sieci,
 * liczba znaczników [klik] w notatkach różni się od liczby kroków, slajd nie ma czasu albo pola `summary`,
 * napis jest mniejszy niż `MIN_TEXT_PX` albo wzór czy napis wychodzi poza slajd lub zachodzi na numer slajdu.
 */

import { mkdir, rm } from 'node:fs/promises';
import { resolve } from 'node:path';
import { chromium } from 'playwright';
import { clock } from '../src/slides/timing.js';
import { goToStep, openDeck, reportErrors, root } from './deck.mjs';

/** Najmniejszy napis, który widać z końca sali: około 18 pkt na slajdzie o szerokości 960 pkt. */
const MIN_TEXT_PX = 30;

const outDir = resolve(root, 'snapshots');
const only = new Set(process.argv.slice(2));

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
    const visible = [...el.querySelectorAll('.glyph')].filter((g) => Number(getComputedStyle(g).opacity) > 0 && Number(getComputedStyle(g).fillOpacity) > 0);
    if (!visible.length) continue;
    const name = el.dataset.ink;
    const r = el.getBoundingClientRect();
    if (r.left < bounds.left || r.right > bounds.right || r.top < bounds.top || r.bottom > bounds.bottom) problems.push(`${name}: wychodzi poza slajd`);
    if (r.right > corner.left && r.bottom > corner.top) problems.push(`${name}: zachodzi na numer slajdu`);
    for (const text of el.querySelectorAll('text')) if (Number(text.getAttribute('font-size')) < minPx) problems.push(`${name}: napis mniejszy niż ${minPx} px`);
  }
  return problems;
}

await rm(outDir, { recursive: true, force: true });
await mkdir(outDir, { recursive: true });

const browser = await chromium.launch();
const errors = [];
const page = await openDeck(browser, errors);

const { slides, totalTime } = await page.evaluate(() => ({ slides: window.__deck.slides, totalTime: window.__deck.totalTime }));
for (const slide of slides) {
  if (slide.clicks !== slide.steps) errors.push(`${slide.id}: ${slide.clicks} x [klik] w notatkach, a kroków animacji ${slide.steps}`);
  if (!slide.timing) errors.push(`${slide.id}: brak czasu w src/slides/timing.js`);
  if (!slide.summary) errors.push(`${slide.id}: brak pola summary (zapowiedź w notatkach poprzedniego slajdu)`);
}
console.log(`Plan czasu: ${clock(totalTime)}, slajdów: ${slides.length}`);
let count = 0;

for (const [h, slide] of slides.entries()) {
  if (only.size && !only.has(slide.id)) continue;
  for (let step = 0; step <= slide.steps; step++) {
    await goToStep(page, h, step);
    await page.screenshot({ path: resolve(outDir, `${String(h + 1).padStart(2, '0')}-${slide.id}-krok${step}.png`) });
    errors.push(...(await page.evaluate(inspectInk, MIN_TEXT_PX)).map((problem) => `${slide.id}, krok ${step}: ${problem}`));
    count++;
  }
}

await browser.close();
console.log(`Zapisano ${count} zrzutów w ${outDir}`);
reportErrors(errors);
