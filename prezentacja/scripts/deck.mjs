import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { chromium, firefox } from 'playwright';

export const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');

// Trafia do nazw plików PDF.
export const deckName = JSON.parse(readFileSync(resolve(root, 'package.json'), 'utf8')).name;

// Przejście reveal.js między slajdami trwa 800 ms.
const TRANSITION_MS = 900;

const BROWSERS = { chromium, firefox };

export function launchBrowser(name) {
  return BROWSERS[name].launch();
}

/** Błędy strony trafiają do `errors`. */
export async function openDeck(browser, errors, query = '') {
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
  page.on('pageerror', (err) => errors.push(err.message));
  page.on('console', (msg) => msg.type() === 'error' && errors.push(msg.text()));
  // Gotowy plik ma działać bez internetu, więc każde zapytanie do sieci to błąd.
  await page.route(/^(?!file:|data:|blob:)/, (route) => {
    errors.push(`Zapytanie do sieci: ${route.request().url()}`);
    route.abort();
  });

  await page.goto(pathToFileURL(resolve(root, 'dist/index.html')).href + query);
  await page.waitForFunction(() => window.__deck);
  await page.evaluate(() => document.fonts.ready);
  return page;
}

/** Krok 0 to stan po intro. Czeka, aż animacja, film i przejście między slajdami się skończą. */
export async function goToStep(page, h, step) {
  await page.evaluate(([hh, f]) => window.__deck.reveal.slide(hh, 0, f), [h, step - 1]);
  await page.waitForTimeout(TRANSITION_MS);
  await page.evaluate(() => window.__deck.settle());
  await page.waitForTimeout(150);
}

export function reportErrors(errors) {
  if (!errors.length) return;
  console.error('Błędy:\n' + errors.join('\n'));
  process.exit(1);
}
