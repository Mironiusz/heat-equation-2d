/**
 * `TRESC.md` jest jedynym źródłem treści, więc slajdy muszą się z nim zgadzać. Napisów na samym slajdzie skrypt
 * nie porównuje, te sprawdza się na zrzutach.
 */

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { root } from './deck.mjs';

const SLIDE_START = '### Slajd ';
const HEADING = /^### Slajd (\d+): (.+) \((\d+):(\d{2})\)$/;
const SPEECH_START = '#### Treść do powiedzenia';
const SPEECH_END = '---';

const joinSpaces = (text) => text.replace(/\s+/g, ' ').trim();
const countClicks = (text) => text.split('[klik]').length - 1;

function parseSlide(lines) {
  const heading = HEADING.exec(lines[0]);
  if (!heading) throw new Error(`TRESC.md: nagłówek "${lines[0]}" nie ma postaci "${SLIDE_START}N: Tytuł (m:ss)"`);
  const [, number, title, minutes, seconds] = heading;
  const id = lines.map((line) => /^`id: ([\w-]+)`$/.exec(line)?.[1]).find(Boolean);
  const [start, end] = [lines.indexOf(SPEECH_START), lines.indexOf(SPEECH_END)];
  if (!id || start < 0 || end < start)
    throw new Error(
      `TRESC.md, slajd ${number}: brak linii z id, sekcji "Treść do powiedzenia" albo linii ${SPEECH_END} po niej`,
    );
  const notes = joinSpaces(lines.slice(start + 1, end).join(' '));
  return { id, title, seconds: Number(minutes) * 60 + Number(seconds), notes, clicks: countClicks(notes) };
}

export function readContent() {
  const lines = readFileSync(resolve(root, 'TRESC.md'), 'utf8').split(/\r?\n/);
  const starts = lines.flatMap((line, i) => (line.startsWith(SLIDE_START) ? [i] : []));
  return starts.map((start, i) => parseSlide(lines.slice(start, starts[i + 1])));
}

/** Pierwsze miejsce, w którym dwa teksty się rozjeżdżają, z kawałkiem tekstu dookoła. */
function describeDifference(actual, expected) {
  const at = [...expected].findIndex((ch, i) => ch !== actual[i]);
  const from = Math.max(0, (at < 0 ? expected.length : at) - 20);
  return `jest "${actual.slice(from, from + 60)}", a w TRESC.md "${expected.slice(from, from + 60)}"`;
}

/** Rozbieżności slajdów z wpisami o tym samym `id`, bez kolejności i brakujących slajdów. */
export function compareSlides(slides, content) {
  return slides.flatMap((slide) => {
    const entry = content.find(({ id }) => id === slide.id);
    if (!entry) return [`${slide.id}: nie ma takiego slajdu w TRESC.md`];
    const notes = joinSpaces(slide.notes);
    const problems = [];
    if (slide.title !== entry.title) problems.push(`tytuł: ${describeDifference(slide.title ?? '', entry.title)}`);
    if (slide.timing !== entry.seconds) problems.push(`czas: jest ${slide.timing} s, a w TRESC.md ${entry.seconds} s`);
    if (notes !== entry.notes) problems.push(`notatki: ${describeDifference(notes, entry.notes)}`);
    if (slide.steps !== entry.clicks)
      problems.push(`kroki: jest ${slide.steps}, a w TRESC.md ${entry.clicks} x [klik]`);
    return problems.map((problem) => `${slide.id}, ${problem}`);
  });
}

/** To samo co `compareSlides`, a do tego brakujące slajdy i kolejność. */
export function compareContent(slides, content) {
  const [built, planned] = [slides, content].map((list) => list.map(({ id }) => id));
  const missing = planned.filter((id) => !built.includes(id));
  const problems = [
    ...missing.map((id) => `${id}: jest w TRESC.md, a nie ma go w prezentacji`),
    ...compareSlides(slides, content),
  ];
  const expected = planned.filter((id) => built.includes(id));
  const actual = built.filter((id) => planned.includes(id));
  if (expected.join() !== actual.join())
    problems.push(`kolejność: jest ${actual.join(', ')}, a w TRESC.md ${expected.join(', ')}`);
  return problems;
}
