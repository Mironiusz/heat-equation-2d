/**
 * Zapasowe PDF-y z `dist/index.html`. NAZWA-kroki.pdf ma stronę na każde kliknięcie, do prowadzenia prezentacji,
 * gdy plik HTML zawiedzie. NAZWA.pdf ma stronę na slajd i tekst wektorowy, do rozesłania, a NAZWA-notatki.pdf
 * także notatki.
 */

import { resolve } from 'node:path';
import { deckName, goToStep, launchBrowser, openDeck, reportErrors, root } from './deck.mjs';

// Canvasy rysuje pętla requestAnimationFrame, więc dostają chwilę po ułożeniu stron.
const SETTLE_MS = 1500;

const browser = await launchBrowser('chromium');
const errors = [];

/** `query` wybiera wariant widoku druku reveal.js, np. z notatkami. */
async function printView(query, file) {
  const page = await openDeck(browser, errors, query);
  await page.waitForFunction(() => document.querySelectorAll('.pdf-page').length === window.__deck.slides.length);
  await page.evaluate(() => window.__deck.settle());
  await page.waitForTimeout(SETTLE_MS);
  const path = resolve(root, 'dist', file);
  await page.pdf({ path, preferCSSPageSize: true, printBackground: true });
  await page.close();
  console.log(`Zapisano ${path}`);
}

async function stepsPdf(file) {
  const page = await openDeck(browser, errors);
  const slides = await page.evaluate(() => window.__deck.slides);
  const shots = [];
  for (const [h, slide] of slides.entries()) {
    for (let step = 0; step <= slide.steps; step++) {
      await goToStep(page, h, step);
      shots.push((await page.screenshot({ type: 'jpeg', quality: 90 })).toString('base64'));
    }
  }
  await page.close();

  const sheet = await browser.newPage();
  await sheet.setContent(`<!doctype html>
    <style>
      @page { size: 1600px 900px; margin: 0; }
      body { margin: 0; }
      img { display: block; width: 1600px; height: 900px; break-after: page; }
      img:last-child { break-after: auto; }
    </style>
    ${shots.map((s) => `<img src="data:image/jpeg;base64,${s}">`).join('')}`);
  await sheet.evaluate(() => Promise.all([...document.images].map((img) => img.decode())));
  const path = resolve(root, 'dist', file);
  await sheet.pdf({ path, preferCSSPageSize: true, printBackground: true });
  await sheet.close();
  console.log(`Zapisano ${path} (${shots.length} stron)`);
}

await stepsPdf(`${deckName}-kroki.pdf`);
await printView('?print-pdf', `${deckName}.pdf`);
await printView('?print-pdf&showNotes=separate-page', `${deckName}-notatki.pdf`);

await browser.close();
reportErrors(errors);
