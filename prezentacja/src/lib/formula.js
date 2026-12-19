/**
 * Wzór LaTeX jako lista konturów (D-004). MathJax składa wzór w SVG, a ten moduł spłaszcza wynik do listy znaków:
 * kontur, położenie, skala i klasa koloru. Dzięki temu każdy znak wzoru można osobno narysować piórem
 * i przesunąć do innego wzoru, czego nie da się zrobić ze wzorem złożonym z tekstu i fontu.
 *
 * Wszystko liczy się z tekstu wyniku MathJaxa, bez pomiarów DOM, więc działa też na ukrytym slajdzie.
 */

import { mathjax } from 'mathjax-full/js/mathjax.js';
import { TeX } from 'mathjax-full/js/input/tex.js';
import { SVG } from 'mathjax-full/js/output/svg.js';
import { liteAdaptor } from 'mathjax-full/js/adaptors/liteAdaptor.js';
import { RegisterHTMLHandler } from 'mathjax-full/js/handlers/html.js';
import 'mathjax-full/js/input/tex/base/BaseConfiguration.js';
import 'mathjax-full/js/input/tex/ams/AmsConfiguration.js';
import 'mathjax-full/js/input/tex/html/HtmlConfiguration.js';

/** Jednostki MathJaxa na jeden rozmiar fontu. */
const UNITS_PER_EM = 1000;

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
const jax = mathjax.document('', {
  InputJax: new TeX({ packages: ['base', 'ams', 'html'] }),
  OutputJax: new SVG({ fontCache: 'none' }),
});

/** Odczytuje przesunięcie i skalę z atrybutu `transform` zapisanego przez MathJaxa. */
function readTransform(value) {
  const shift = /translate\(([-\d.]+)[ ,]+([-\d.]+)\)/.exec(value ?? '');
  const scale = /scale\(([-\d.]+)\)/.exec(value ?? '');
  return { dx: shift ? Number(shift[1]) : 0, dy: shift ? Number(shift[2]) : 0, s: scale ? Number(scale[1]) : 1 };
}

/** Kontur kreski ułamkowej albo pierwiastka, którą MathJax daje jako prostokąt. */
function ruleOutline(rect) {
  const [w, h] = ['width', 'height'].map((name) => Number(rect.getAttribute(name)));
  return { d: `M0 0H${w}V${h}H0Z`, key: `rule-${Math.round(w)}` };
}

/**
 * Prostokąt `[x0, y0, x1, y1]` konturu w jego własnych jednostkach. MathJax zapisuje kontury tylko bezwzględnymi
 * komendami M, L, H, V, Q, T i Z, a punkt sterujący krzywej leży najwyżej odrobinę poza nią, więc wystarczą skrajne liczby.
 */
function outlineBox(d) {
  const [xs, ys] = [[], []];
  for (const [, command, numbers] of d.matchAll(/([A-Z])([^A-Z]*)/g)) {
    const values = (numbers.match(/-?[\d.]+/g) ?? []).map(Number);
    if (command === 'H') xs.push(...values);
    else if (command === 'V') ys.push(...values);
    else values.forEach((v, i) => (i % 2 ? ys : xs).push(v));
  }
  return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
}

/** Przechodzi drzewo SVG od góry, sumując przesunięcia i skale, i dopisuje napotkane znaki do `glyphs`. */
function collect(node, { x, y, s, tone }, glyphs) {
  for (const child of node.children) {
    const t = readTransform(child.getAttribute('transform'));
    const own = child.getAttribute('class')?.trim();
    const here = { x: x + s * t.dx, y: y + s * t.dy, s: s * t.s, tone: own || tone };
    if (child.tagName === 'path')
      glyphs.push({ d: child.getAttribute('d'), key: child.getAttribute('data-c'), ...here });
    else if (child.tagName === 'rect') {
      const { d, key } = ruleOutline(child);
      const [rx, ry] = ['x', 'y'].map((name) => Number(child.getAttribute(name)));
      glyphs.push({ d, key, ...here, x: here.x + here.s * rx, y: here.y + here.s * ry });
    } else if (child.tagName === 'g') collect(child, here, glyphs);
    else
      throw new Error(
        `Nieobsługiwany element wzoru: <${child.tagName}>. Użyj nawiasów \\big zamiast \\left i \\right.`,
      );
  }
}

/**
 * Składa wzór i zwraca `{ width, glyphs }` w jednostkach em. Znak ma kontur `d`, klucz `key` (kod znaku albo kreska
 * o danej szerokości), położenie `x`, `y` (oś y w górę od linii bazowej), skalę `s`, klasę koloru `tone`
 * z `\class{nazwa}{...}` i prostokąt konturu `box`.
 */
export function layoutFormula(source) {
  const html = adaptor.innerHTML(jax.convert(source, { display: true }));
  if (html.includes('data-mjx-error')) throw new Error(`Błąd we wzorze: ${source}`);
  const svg = new DOMParser().parseFromString(html, 'image/svg+xml').documentElement;
  const width = Number(svg.getAttribute('viewBox').split(' ')[2]) / UNITS_PER_EM;
  const glyphs = [];
  collect(svg.firstElementChild, { x: 0, y: 0, s: 1, tone: '' }, glyphs);
  return {
    width,
    glyphs: glyphs.map((g) => {
      const [x, y, s] = [g.x, g.y, g.s].map((v) => v / UNITS_PER_EM);
      const [x0, y0, x1, y1] = outlineBox(g.d);
      return { ...g, x, y, s, box: [x + s * x0, y + s * y0, x + s * x1, y + s * y1] };
    }),
  };
}
