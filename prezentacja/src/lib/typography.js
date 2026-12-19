/**
 * Polska typografia tekstu na slajdzie (D-007), nakładana na napisy i na gotowy DOM slajdu przy starcie.
 *
 * - Myślnik: w źródle piszemy zwykły dywiz otoczony spacjami (" - "), bo znaki typograficzne są w kodzie
 *   zakazane, a na slajdzie stoi półpauza.
 * - Cudzysłów: w źródle piszemy zwykły znak `"`, a na slajdzie stoi polski cudzysłów, dolny otwierający
 *   i górny zamykający. Otwierający jest ten na początku wyrazu, każdy inny jest zamykający.
 * - Zwisające spójniki: po jednoliterowym wyrazie (a, i, o, u, w, z) stoi twarda spacja, więc taki wyraz
 *   nigdy nie zostaje na końcu linii. Ta zamiana idzie przed zamianą cudzysłowów, więc widzi jeszcze zwykły znak `"`.
 * - Wyraz z dywizem (Crank-Nicolson): po dywizie między literami stoi niewidoczny znak łączący, więc przeglądarka
 *   nie łamie wyrazu na dywizie.
 *
 * Notatki prezentera nie przechodzą przez tę funkcję, bo widzi je tylko prelegent.
 */

const SKIP = 'code, svg, script, style';
const EN_DASH = '\u2013';
const NBSP = '\u00A0';
const QUOTE_OPEN = '\u201E';
const QUOTE_CLOSE = '\u201D';
const WORD_JOINER = '\u2060';
const SPACED_HYPHEN = / - /g;
const WORD_HYPHEN = /(?<=\p{L})-(?=\p{L})/gu;
const ORPHAN = /(?<=^|[\s("])([aiouwzAIOUWZ])\s+/g;
const OPENING_QUOTE = /(?<=^|[\s(])"(?=\S)/g;
const STRAIGHT_QUOTE = /"/g;

/** Tekst z polską typografią. */
export function typesetText(text) {
  return text
    .replace(SPACED_HYPHEN, ` ${EN_DASH} `)
    .replace(WORD_HYPHEN, `-${WORD_JOINER}`)
    .replace(ORPHAN, `$1${NBSP}`)
    .replace(OPENING_QUOTE, QUOTE_OPEN)
    .replace(STRAIGHT_QUOTE, QUOTE_CLOSE);
}

/** Poprawia typografię tekstu HTML w `root`. Napisy SVG z `ink.js` przechodzą przez `typesetText` już przy składaniu. */
export function typeset(root) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode: (node) => (node.parentElement.closest(SKIP) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
  });
  for (let node = walker.nextNode(); node; node = walker.nextNode()) node.nodeValue = typesetText(node.nodeValue);
}
