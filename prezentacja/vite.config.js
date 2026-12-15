import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';

/**
 * Build daje jeden samowystarczalny plik dist/index.html (kod, fonty i filmy w środku), który działa
 * otwarty z dysku, bez serwera i bez internetu (D-002). Fontsource daje ten sam krój w formatach woff2 i woff,
 * a w jednym pliku każdy waży tyle, ile waży, więc wtyczka zostawia sam woff2.
 */
function keepWoff2() {
  return {
    name: 'keep-woff2',
    enforce: 'pre',
    transform(code, id) {
      if (!id.split('?')[0].endsWith('.css') || !code.includes('@font-face')) return null;
      return { code: code.replace(/,\s*url\([^)]*\.woff\)\s*format\(['"]woff['"]\)/g, ''), map: null };
    },
  };
}

export default defineConfig({
  base: './',
  plugins: [keepWoff2(), viteSingleFile()],
  build: { target: 'es2022' },
});
