/** Zdjęcie jako pole temperatury: jasność piksela to temperatura, a rozmycie liczy ta sama pętla, którą widać na slajdzie. */

/** Wczytuje zdjęcie jako kwadrat `size x size` jasności od 0 do 1, wierszami od góry. */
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
  return Float32Array.from({ length: size * size }, (_, k) => (0.299 * data[4 * k] + 0.587 * data[4 * k + 1] + 0.114 * data[4 * k + 2]) / 255);
}

/** Jeden obrót pętli `u += ratio * (lewy + prawy + gora + dol - 4 * u)`. Przez brzeg nic nie ucieka, tak jak w izolowanej płytce. */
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

/**
 * Wczytuje kwadratowe zdjęcie, puszcza na nim `steps` obrotów pętli i pamięta `stops` stanów po drodze.
 *
 * Zwraca `fieldAt(progress)`: pole od ostrego zdjęcia (0) do stanu po wszystkich obrotach (1). Promień rozmycia rośnie
 * jak pierwiastek z liczby obrotów, więc stany są rozłożone tak, żeby równo z `progress` rósł promień, a nie liczba obrotów.
 * `ratio` musi być poniżej 0,25, bo powyżej pętla wybucha.
 */
export async function createPhotoBlur(source, { size, ratio, steps, stops }) {
  let field = await readBrightness(source, size);
  const states = [field];
  for (let step = 1; step <= steps; step++) {
    field = blurOnce(field, size, ratio);
    while (states.length < stops && Math.round(steps * (states.length / (stops - 1)) ** 2) <= step) states.push(field);
  }
  return function fieldAt(progress) {
    const at = progress * (stops - 1);
    const low = Math.min(Math.floor(at), stops - 2);
    const part = at - low;
    return states[low].map((value, k) => value + (states[low + 1][k] - value) * part);
  };
}
