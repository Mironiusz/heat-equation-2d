/** Canvas i GSAP nie czytają `var(--...)`, więc biorą kolory z theme.css tą funkcją. */
export function token(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}
