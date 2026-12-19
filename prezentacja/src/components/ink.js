/**
 * Wzory i napisy pisane piórem, jak w filmach 3Blue1Brown (D-004).
 *
 * `formula` i `lettering` zwracają znaczniki SVG do warstwy `stage`. Każdy znak to osobny element `.glyph`,
 * więc `write` rysuje kontur znak po znaku i wypełnia go kolorem, a `morph` przesuwa wspólne znaki jednego wzoru
 * na ich miejsca w drugim. Wszystkie animacje dopisują się do osi czasu slajdu.
 */

import { gsap } from 'gsap';
import { layoutFormula } from '../lib/formula.js';
import { typesetText } from '../lib/typography.js';

/** Długość kreski, która na pewno zakrywa cały kontur litery, w rozmiarach fontu. */
const LETTER_OUTLINE_EM = 8;

const SHIFT = { start: 0, middle: 0.5, end: 1 };
const TONED = /\{([\w-]+):([^}]*)\}/g;

/** Warstwa SVG na cały slajd: współrzędne to piksele slajdu 1600 x 900. */
export function stage(...parts) {
  return `<svg class="stage" viewBox="0 0 1600 900" aria-hidden="true">${parts.join('')}</svg>`;
}

/** Odstęp ramki od znaków, które otacza, w rozmiarach fontu wzoru. */
const FRAME_GAP_EM = 0.14;

/** Ramka wokół znaków wzoru w kolorze `tone`, jako osobny element o nazwie `name`. */
function frameAround(name, glyphs, tone, toSlide, size) {
  const boxes = glyphs.filter((g) => g.tone.split(' ').includes(tone)).map((g) => g.box);
  if (!boxes.length)
    throw new Error(`We wzorze nie ma fragmentu w klasie ${tone}, więc ramka ${name} nie ma czego otoczyć`);
  const edge = (pick, i) => pick(...boxes.map((box) => box[i]));
  const [left, top] = toSlide(edge(Math.min, 0) - FRAME_GAP_EM, edge(Math.max, 3) + FRAME_GAP_EM);
  const [right, bottom] = toSlide(edge(Math.max, 2) + FRAME_GAP_EM, edge(Math.min, 1) - FRAME_GAP_EM);
  const place = { x: left, y: top, width: right - left, height: bottom - top, rx: size * 0.12 };
  const attributes = Object.entries(place).map(([key, value]) => `${key}="${value.toFixed(1)}"`);
  return `<rect class="trace k-accent" data-ink="${name}" ${attributes.join(' ')} pathLength="1"/>`;
}

/**
 * Wzór LaTeX o linii bazowej `y`. `anchor` mówi, która część wzoru stoi w `x`. Kolor fragmentu: `\class{k-...}{...}`.
 * Wzory, które mają się w siebie zmieniać, powinny mieć te same klasy na tych samych wielkościach. `frame: 'k-...'`
 * dokłada ramkę wokół fragmentu w tej klasie, o nazwie `<name>-ramka`, do obrysowania przez `trace`.
 */
export function formula(name, source, { x, y, size = 64, anchor = 'middle', tone = '', frame }) {
  const { width, glyphs } = layoutFormula(source);
  const left = x - width * size * SHIFT[anchor];
  const toSlide = (gx, gy) => [left + gx * size, y - gy * size];
  const paths = glyphs.map((g) => {
    const [px, py] = toSlide(g.x, g.y);
    const scale = g.s * size;
    const transform = `translate(${px.toFixed(2)} ${py.toFixed(2)}) scale(${scale.toFixed(5)} ${(-scale).toFixed(5)})`;
    return `<path class="glyph ${g.tone}" data-key="${g.tone}|${g.key}" data-dash="1" pathLength="1" d="${g.d}" transform="${transform}"/>`;
  });
  return `<g class="ink ${tone}" data-ink="${name}">${paths.join('')}</g>${frame ? frameAround(`${name}-ramka`, glyphs, frame, toSlide, size) : ''}`;
}

/** Rozbija linię napisu na odcinki `{ tone, text }` z polską typografią. Kolorowy odcinek to `{k-heat:tekst}`. */
function tonedRuns(line) {
  const runs = [];
  let last = 0;
  for (const match of line.matchAll(TONED)) {
    runs.push({ tone: '', text: line.slice(last, match.index) }, { tone: match[1], text: match[2] });
    last = match.index + match[0].length;
  }
  runs.push({ tone: '', text: line.slice(last) });
  return runs.filter((run) => run.text).map((run) => ({ ...run, text: typesetText(run.text) }));
}

/** Jedna linia napisu jako element `<text>`, w którym każdy znak to osobny `.glyph`. */
function textLine(line, { x, y, size, anchor }) {
  const letters = tonedRuns(line).flatMap((run) =>
    [...run.text].map((ch) => `<tspan class="glyph ${run.tone}" data-dash="${size * LETTER_OUTLINE_EM}">${ch}</tspan>`),
  );
  return `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" style="--outline: ${size * LETTER_OUTLINE_EM}px">${letters.join('')}</text>`;
}

/** Napis o linii bazowej `y`. Znak nowej linii zaczyna kolejny wiersz, a `{k-heat:tekst}` koloruje fragment. */
export function lettering(name, text, { x, y, size = 44, anchor = 'middle', tone = '', leading = 1.3 }) {
  const lines = text.split('\n').map((line, i) => textLine(line, { x, y: y + i * size * leading, size, anchor }));
  return `<g class="ink ${tone}" data-ink="${name}">${lines.join('')}</g>`;
}

/** Tytuł slajdu: napis `tytul` w tym samym miejscu na każdym slajdzie. */
export function heading(text) {
  return lettering('tytul', text, { x: 800, y: 90, size: 52 });
}

/** Wiersz tabeli: komórka `cells[i]` stoi w `xs[i]`, a cały wiersz jest jednym napisem, więc pisze się i gaśnie razem. */
export function row(name, cells, { xs, y, size = 44, tone = '', anchor = 'middle' }) {
  return `<g class="ink ${tone}" data-ink="${name}">${cells.map((cell, i) => textLine(cell, { x: xs[i], y, size, anchor })).join('')}</g>`;
}

/** Znaki wzoru albo napisu `name`, a z `tone` tylko te w danym kolorze. */
export function glyphs(section, name, tone) {
  const found = [...section.querySelectorAll(`[data-ink="${name}"] .glyph`)].filter(
    (el) => !tone || el.classList.contains(tone),
  );
  if (!found.length) throw new Error(`Na slajdzie ${section.id} nie ma znaków: ${name} ${tone ?? ''}`);
  return found;
}

/** Cały napis albo wzór `name` jako jeden element, np. do wygaszenia. */
export function ink(section, name) {
  const found = section.querySelector(`[data-ink="${name}"]`);
  if (!found) throw new Error(`Na slajdzie ${section.id} nie ma napisu: ${name}`);
  return found;
}

/** Pisze znaki po kolei: pióro prowadzi kontur, a wypełnienie dochodzi chwilę za nim. `duration` to czas całości. */
export function write(tl, targets, { at, duration = 1.4 } = {}) {
  const outline = Math.min(0.7, duration * 0.6);
  const stagger = { amount: Math.max(0.01, duration - outline) };
  const pen = gsap.timeline();
  pen.fromTo(targets, { strokeOpacity: 0 }, { strokeOpacity: 1, duration: 0.05, stagger }, 0);
  pen.fromTo(
    targets,
    { strokeDashoffset: (_, el) => Number(el.dataset.dash) },
    { strokeDashoffset: 0, duration: outline, stagger, ease: 'power1.inOut' },
    0,
  );
  pen.fromTo(
    targets,
    { fillOpacity: 0 },
    { fillOpacity: 1, duration: outline, stagger, ease: 'power1.in' },
    outline * 0.5,
  );
  pen.to(targets, { strokeOpacity: 0, duration: outline * 0.5, stagger }, outline);
  return tl.add(pen, at);
}

/** Pokazuje elementy płynnym rozjaśnieniem. Do pierwszego pokazania są niewidoczne. */
export function appear(tl, targets, { at, duration = 0.7, opacity = 1 } = {}) {
  return tl.fromTo(targets, { opacity: 0 }, { opacity, duration }, at);
}

/** Wygasza elementy do `opacity`. */
export function dim(tl, targets, { at, duration = 0.5, opacity = 0 } = {}) {
  return tl.to(targets, { opacity, duration }, at);
}

/**
 * Zamienia wzór `from` we wzór `to`: znaki o tym samym kształcie i kolorze jadą na nowe miejsca, reszta starego
 * wzoru gaśnie, a nowe znaki się rozjaśniają. Wzór `to` do tej chwili jest niewidoczny.
 */
export function morph(tl, section, from, to, { at, duration = 1.2 } = {}) {
  const pool = new Map();
  for (const el of glyphs(section, from)) pool.set(el.dataset.key, [...(pool.get(el.dataset.key) ?? []), el]);
  const targets = glyphs(section, to);
  gsap.set(targets, { opacity: 0 });
  const move = gsap.timeline();
  for (const target of targets) {
    const source = pool.get(target.dataset.key)?.shift();
    if (!source) {
      move.to(target, { opacity: 1, duration: duration * 0.5 }, duration * 0.5);
      continue;
    }
    const [start, end] = [source, target].map((el) => ({ attr: { transform: el.getAttribute('transform') } }));
    move.set(source, { opacity: 0 }, 0).set(target, { opacity: 1 }, 0);
    move.fromTo(target, start, { ...end, duration, ease: 'power2.inOut', immediateRender: false }, 0);
  }
  for (const rest of [...pool.values()].flat()) move.to(rest, { opacity: 0, duration: duration * 0.35 }, 0);
  return tl.add(move, at);
}

/** Obrysowuje ramkę wzoru (opcja `frame`) od początku do końca. Do tej chwili ramki nie widać. */
export function trace(tl, target, { at, duration = 0.9 } = {}) {
  return tl.fromTo(
    target,
    { strokeDashoffset: 1, opacity: 0 },
    { strokeDashoffset: 0, opacity: 1, duration, ease: 'power2.inOut' },
    at,
  );
}
