/** Kolormapa inferno co piąta próbka z pyqtgraph, czyli ta sama, którą maluje aplikacja i filmy. */
const INFERNO = (
  '000004 02020c 050417 0a0722 10092d 160b39 1e0c45 260c51 2f0a5b 380962 400a67 490b6a 510e6c ' +
  '59106e 61136e 69166e 71196e 781c6d 801f6c 88226a 902568 982766 a02a63 a82e5f b0315b b73557 ' +
  'bf3952 c63d4d cc4248 d34743 d94d3d df5337 e45a31 e9612b ed6925 f1711f f47918 f78212 f98b0b ' +
  'fa9407 fb9d07 fca60c fcb014 fbba1f fac42a f8cd37 f6d746 f4e156 f2ea69 f2f27d f5f992 fcffa4'
)
  .split(' ')
  .map(channels);

/** Skala rozbieżna do drgań własnych: niebieski to minus, czarny to zero, żółty to plus. */
const DIVERGING = ['9fe3ff', '58c4dd', '1c5a73', '000000', '8a5a14', 'f0ac5f', 'ffe94d'].map(channels);

const STEPS = 256;

function channels(hex) {
  return [0, 2, 4].map((i) => parseInt(hex.slice(i, i + 2), 16));
}

/** Rozwija próbki w tablicę `STEPS` kolorów `[r, g, b]` z interpolacją liniową. */
function expand(samples) {
  return Array.from({ length: STEPS }, (_, i) => {
    const at = (i / (STEPS - 1)) * (samples.length - 1);
    const low = Math.min(Math.floor(at), samples.length - 2);
    return samples[low].map((c, k) => Math.round(c + (samples[low + 1][k] - c) * (at - low)));
  });
}

const lookup = (table) => (v) => table[Math.max(0, Math.min(STEPS - 1, Math.round(v * (STEPS - 1))))];

/** Kolor `[r, g, b]` temperatury `v` od 0 (zimno) do 1 (gorąco). */
export const inferno = lookup(expand(INFERNO));

/** Odcień szarości `[r, g, b]` jasności `v` od 0 (czarny) do 1 (biały). */
export const gray = lookup(expand(['000000', 'ffffff'].map(channels)));

/** Kolor `[r, g, b]` odchylenia `v` od -1 do 1, zero jest czarne. */
export const diverging = (() => {
  const color = lookup(expand(DIVERGING));
  return (v) => color((v + 1) / 2);
})();
