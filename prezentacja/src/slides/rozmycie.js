import { createHeatmap } from '../components/heatmap.js';
import { formula, glyphs, heading, lettering, stage, write } from '../components/ink.js';
import { createPhotoBlur } from '../components/photo.js';
import { layer, paintLayer, strokeFrame } from '../lib/canvas.js';
import { gray } from '../lib/colormap.js';
import { token } from '../lib/theme.js';
import photo from '../zdjecia/rozmycie.jpg';
import { STENCIL } from './wspolne.js';

const TITLE = 'Równanie ciepła to rozmycie zdjęcia';
const FRAME = { x: 520, y: 225, w: 560, h: 560 };

/** Liczba `r` z linijki kodu, poniżej granicy 0,25, więc pętla nie wybucha. */
const RATIO = 0.2;
const SIZE = 420;

/** Postęp rozmycia po pierwszym kliku: szczegóły już miękną, ale zdjęcie jest jeszcze czytelne. */
const SOFT = 0.25;

const blurredAt = await createPhotoBlur(photo, { size: SIZE, ratio: RATIO, steps: 600, stops: 33 });

/** Zdjęcie jako płytka: jasność piksela to temperatura, a rozmycie liczy naprawdę linijka, która stoi nad zdjęciem. */
export default {
  id: 'rozmycie',
  title: TITLE,
  summary: 'uśrednianie sąsiadów puszczone w pętli na zdjęciu',
  html: `${layer()}${stage(heading(TITLE), formula('kod', STENCIL, { x: 800, y: 185, size: 46 }), lettering('podpis', 'Zdjęcie: jasność piksela. Płytka: temperatura', { x: 800, y: 845, size: 40 }))}`,
  notes: `
    <ul>
      <li>dążenie do średniej sąsiadów da się napisać w jednej linijce</li>
      <li>suma czterech sąsiadów minus cztery razy nasz punkt, a kawałek tego dodajemy do obecnej wartości</li>
    </ul>
    <p>[klik] Zamiast płytki zdjęcie, a jasność piksela to temperatura. Puszczamy tę linijkę w pętli.</p>
    <ul>
      <li>wychodzi zwykłe rozmycie Gaussa, jak w każdym programie graficznym</li>
    </ul>
    <p>[klik] Najpierw znikają szczegóły i szum, a duże kształty trzymają się długo.</p>
    <ul>
      <li>z ciepłem tak samo, dlatego na początku wąskie górki zniknęły szybciej niż szerokie</li>
    </ul>`,
  animate(section) {
    const line = token('--line');
    const state = { show: 0, heat: 0, blur: 0 };
    const paint = createHeatmap(SIZE);
    paintLayer(section, (ctx) => {
      const field = blurredAt(state.blur);
      if (state.heat < 1) paint(ctx, field, { ...FRAME, color: gray, alpha: state.show });
      if (state.heat > 0) paint(ctx, field, { ...FRAME, alpha: state.heat });
      strokeFrame(ctx, FRAME, { color: line, alpha: state.show });
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        write(tl, glyphs(section, 'kod'), { at: 0.9, duration: 1.8 });
        tl.to(state, { show: 1, duration: 0.9 }, 1.8);
      },
      (tl) => {
        tl.to(state, { heat: 1, duration: 1.2 });
        write(tl, glyphs(section, 'podpis'), { at: '<0.3', duration: 1.4 });
        tl.to(state, { blur: SOFT, duration: 3, ease: 'none' }, '<0.9');
      },
      (tl) => tl.to(state, { blur: 1, duration: 7, ease: 'none' }),
    ];
  },
};
