import { gray, inferno } from '../lib/colormap.js';
import { createHeatmap } from './heatmap.js';

/** Jasność pikseli od 0 do 1, wierszami od góry. */
async function readBrightness(source, size) {
  const image = new Image();
  image.src = source;
  await image.decode();
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(image, 0, 0, size, size);
  const { data } = ctx.getImageData(0, 0, size, size);
  return Float32Array.from(
    { length: size * size },
    (_, k) => (0.299 * data[4 * k] + 0.587 * data[4 * k + 1] + 0.114 * data[4 * k + 2]) / 255,
  );
}

/** Linijka kodu ze slajdu policzona dla każdego piksela. Przez brzeg nic nie ucieka, jak w izolowanej płytce. */
function blurOnce(u, size, ratio) {
  const next = new Float32Array(u.length);
  for (let row = 0; row < size; row++) {
    const up = row > 0 ? -size : 0;
    const down = row < size - 1 ? size : 0;
    for (let col = 0; col < size; col++) {
      const k = row * size + col;
      const left = col > 0 ? -1 : 0;
      const right = col < size - 1 ? 1 : 0;
      next[k] = u[k] + ratio * (u[k + left] + u[k + right] + u[k + up] + u[k + down] - 4 * u[k]);
    }
  }
  return next;
}

function tileOf(field, size, color) {
  const tile = document.createElement('canvas');
  tile.width = tile.height = size;
  createHeatmap(size)(tile.getContext('2d'), field, { x: 0, y: 0, w: size, h: size, color });
  return tile;
}

/**
 * Stany po drodze są pomalowane raz, na starcie. Okno prezentera rysuje slajd w dwóch dodatkowych kopiach
 * i kolorowanie w każdej klatce zabierało płynność wszystkim trzem. `blur` od 0 do 1 prowadzi od ostrego zdjęcia
 * do stanu po `steps` obrotach pętli. `ratio` musi być poniżej 0,25, bo powyżej pętla wybucha.
 */
export async function createPhotoBlur(source, { size, ratio, steps, stops }) {
  let field = await readBrightness(source, size);
  const states = [field];
  for (let step = 1; step <= steps; step++) {
    field = blurOnce(field, size, ratio);
    // Promień rozmycia rośnie jak pierwiastek z liczby obrotów, a ma rosnąć równo z `blur`.
    while (states.length < stops && Math.round(steps * (states.length / (stops - 1)) ** 2) <= step) states.push(field);
  }
  const sharp = tileOf(states[0], size, gray);
  const tiles = states.map((state) => tileOf(state, size, inferno));
  // `heat` od 0 do 1 to przejście z szarości w skalę temperatury.
  return function paint(ctx, { x, y, w, h, show, heat, blur }) {
    const at = blur * (stops - 1);
    const low = Math.min(Math.floor(at), stops - 2);
    const layers = [
      [sharp, heat < 1 ? show : 0],
      [tiles[low], heat],
      [tiles[low + 1], heat * (at - low)],
    ];
    ctx.save();
    ctx.imageSmoothingQuality = 'high';
    for (const [tile, alpha] of layers) {
      if (!alpha) continue;
      ctx.globalAlpha = alpha;
      ctx.drawImage(tile, x, y, w, h);
    }
    ctx.restore();
  };
}
