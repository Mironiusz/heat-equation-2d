/**
 * Polska typografia napisów na slajdzie. W kodzie stoją zwykłe znaki z klawiatury: dywiz między spacjami zmienia się
 * w półpauzę, a cudzysłów w polski. Notatki prezentera zostają bez zmian, bo widzi je tylko prelegent.
 */

const SKIP = 'code, svg, script, style';
const EN_DASH = '\u2013';
const NBSP = '\u00A0';
const QUOTE_OPEN = '\u201E';
const QUOTE_CLOSE = '\u201D';
const WORD_JOINER = '\u2060';
const SPACED_HYPHEN = / - /g;
// Dostaje niewidoczny znak łączący, żeby przeglądarka nie łamała wyrazu na dywizie, np. Crank-Nicolson.
const WORD_HYPHEN = /(?<=\p{L})-(?=\p{L})/gu;
// Jednoliterowy wyraz dostaje twardą spację, więc nie zostaje na końcu linii. Ta zamiana idzie przed cudzysłowami,
// bo sama szuka zwykłego znaku `"`.
const ORPHAN = /(?<=^|[\s("])([aiouwzAIOUWZ])\s+/g;
// Otwierający jest cudzysłów na początku wyrazu, a każdy inny jest zamykający.
const OPENING_QUOTE = /(?<=^|[\s(])"(?=\S)/g;
const STRAIGHT_QUOTE = /"/g;

export function typesetText(text) {
  return text
    .replace(SPACED_HYPHEN, ` ${EN_DASH} `)
    .replace(WORD_HYPHEN, `-${WORD_JOINER}`)
    .replace(ORPHAN, `$1${NBSP}`)
    .replace(OPENING_QUOTE, QUOTE_OPEN)
    .replace(STRAIGHT_QUOTE, QUOTE_CLOSE);
}

/** Pomija SVG, bo napisy z `ink.js` przechodzą przez `typesetText` już przy składaniu. */
export function typeset(root) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode: (node) => (node.parentElement.closest(SKIP) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
  });
  for (let node = walker.nextNode(); node; node = walker.nextNode()) node.nodeValue = typesetText(node.nodeValue);
}
