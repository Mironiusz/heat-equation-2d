/** Wartość tokenu koloru z theme.css. Canvas i GSAP nie czytają `var(--...)`, więc biorą kolory tą funkcją. */
export function token(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}
