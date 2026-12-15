import { inferno } from '../lib/colormap.js';

/**
 * Mapa ciepła pola `rows x cols` na canvasie. Pamięta własny mały obrazek, więc jedna mapa to jedno wywołanie
 * `createHeatmap`. Malowanie: `paint(ctx, field, { x, y, w, h, low, high, smooth, color, alpha })`, gdzie
 * `low` i `high` to granice skali, a `smooth: false` pokazuje pojedyncze oczka siatki.
 */
export function createHeatmap(rows, cols = rows) {
  const tile = document.createElement('canvas');
  tile.width = cols;
  tile.height = rows;
  const tileCtx = tile.getContext('2d');
  const image = tileCtx.createImageData(cols, rows);
  return function paint(ctx, field, { x, y, w, h, low = 0, high = 1, smooth = true, color = inferno, alpha = 1 }) {
    for (let k = 0; k < field.length; k++) {
      const [r, g, b] = color((field[k] - low) / (high - low));
      image.data.set([r, g, b, 255], 4 * k);
    }
    tileCtx.putImageData(image, 0, 0);
    ctx.save();
    ctx.globalAlpha *= alpha;
    ctx.imageSmoothingEnabled = smooth;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(tile, x, y, w, h);
    ctx.restore();
  };
}
