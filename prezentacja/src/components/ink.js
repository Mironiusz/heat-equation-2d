/**
 * Wzory i napisy pisane piórem. Każdy znak to osobny element `.glyph`, więc `write` rysuje jego kontur i wypełnia
 * go kolorem, a `morph` przesuwa wspólne znaki jednego wzoru na ich miejsca w drugim.
 */

import { gsap } from 'gsap';
import { layoutFormula } from '../lib/formula.js';
import { typesetText } from '../lib/typography.js';

// Długość kreski, która na pewno zakrywa cały kontur litery, w rozmiarach fontu.
const LETTER_OUTLINE_EM = 8;

const SHIFT = { start: 0, middle: 0.5, end: 1 };
const TONED = /\{([\w-]+):([^}]*)\}/g;

export function stage(...parts) {
  return `<svg class="stage" viewBox="0 0 1600 900" aria-hidden="true">${parts.join('')}</svg>`;
}

/**
 * `y` to linia bazowa, a `anchor` mówi, która część wzoru stoi w `x`. Fragment koloruje `\class{k-...}{...}`.
 * Wzory, które mają się w siebie zmieniać, muszą mieć te same klasy na tych samych wielkościach.
 */
export function formula(name, source, { x, y, size = 64, anchor = 'middle', tone = '' }) {
  const { width, glyphs } = layoutFormula(source);
  const left = x - width * size * SHIFT[anchor];
  const toSlide = (gx, gy) => [left + gx * size, y - gy * size];
  const paths = glyphs.map((g) => {
    const [px, py] = toSlide(g.x, g.y);
    const scale = g.s * size;
    const transform = `translate(${px.toFixed(2)} ${py.toFixed(2)}) scale(${scale.toFixed(5)} ${(-scale).toFixed(5)})`;
    const attributes = `data-key="${g.tone}|${g.key}" data-dash="1" pathLength="1"`;
    return `<path class="glyph ${g.tone}" ${attributes} d="${g.d}" transform="${transform}"/>`;
  });
  return `<g class="ink ${tone}" data-ink="${name}">${paths.join('')}</g>`;
}

/** Dzieli linię na odcinki `{ tone, text }` z polską typografią. Kolorowy odcinek to `{k-heat:tekst}`. */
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

function textLine(line, { x, y, size, anchor }) {
  const outline = size * LETTER_OUTLINE_EM;
  const letters = tonedRuns(line).flatMap(({ tone, text }) =>
    [...text].map((ch) => `<tspan class="glyph ${tone}" data-dash="${outline}">${ch}</tspan>`),
  );
  const attributes = `x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}"`;
  return `<text ${attributes} style="--outline: ${outline}px">${letters.join('')}</text>`;
}

/** `y` to linia bazowa pierwszego wiersza. `\n` zaczyna kolejny, a `{k-heat:tekst}` koloruje fragment. */
export function lettering(name, text, { x, y, size = 44, anchor = 'middle', tone = '', leading = 1.3 }) {
  const lines = text.split('\n').map((line, i) => textLine(line, { x, y: y + i * size * leading, size, anchor }));
  return `<g class="ink ${tone}" data-ink="${name}">${lines.join('')}</g>`;
}

export function heading(text) {
  return lettering('tytul', text, { x: 800, y: 90, size: 52 });
}

/** Cały wiersz tabeli jest jednym napisem, więc pisze się i gaśnie razem. */
export function row(name, cells, { xs, y, size = 44, tone = '', anchor = 'middle' }) {
  const texts = cells.map((cell, i) => textLine(cell, { x: xs[i], y, size, anchor }));
  return `<g class="ink ${tone}" data-ink="${name}">${texts.join('')}</g>`;
}

export function glyphs(section, name, tone) {
  const found = [...section.querySelectorAll(`[data-ink="${name}"] .glyph`)].filter(
    (el) => !tone || el.classList.contains(tone),
  );
  if (!found.length) throw new Error(`Na slajdzie ${section.id} nie ma znaków: ${name} ${tone ?? ''}`);
  return found;
}

export function ink(section, name) {
  const found = section.querySelector(`[data-ink="${name}"]`);
  if (!found) throw new Error(`Na slajdzie ${section.id} nie ma napisu: ${name}`);
  return found;
}

/** Pióro prowadzi kontur, a wypełnienie dochodzi chwilę za nim. `duration` to czas całości, a nie jednego znaku. */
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

/** Do tej chwili elementy są niewidoczne, bo `fromTo` od razu ustawia stan początkowy. */
export function appear(tl, targets, { at, duration = 0.7, opacity = 1 } = {}) {
  return tl.fromTo(targets, { opacity: 0 }, { opacity, duration }, at);
}

export function dim(tl, targets, { at, duration = 0.5, opacity = 0 } = {}) {
  return tl.to(targets, { opacity, duration }, at);
}

/**
 * Znaki o tym samym kształcie i kolorze jadą na nowe miejsca, reszta starego wzoru gaśnie, a nowe się rozjaśniają.
 * Wzór `to` do tej chwili jest niewidoczny.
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
