/** Wartość tokenu koloru z theme.css. Canvas i GSAP nie czytają `var(--...)`, więc biorą kolory tą funkcją. */
export function token(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

/** Kolor tokenu z przezroczystością `alpha` od 0 do 1, do rysowania na canvasie. */
export function faded(name, alpha) {
  return `color-mix(in srgb, ${token(name)} ${Math.round(alpha * 100)}%, transparent)`;
}
