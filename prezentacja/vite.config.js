import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';

/** Fontsource daje ten sam krój w woff2 i woff. W jednym pliku oba by ważyły, więc zostaje sam woff2. */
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
