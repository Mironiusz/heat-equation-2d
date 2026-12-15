import { formula, glyphs, lettering, stage, write } from '../../components/ink.js';
import { drawArrow, drawAxes, drawDot, drawGrid, drawText, layer, paintLayer, strokePath } from '../../lib/canvas.js';
import { decimal } from '../../lib/number.js';
import { token } from '../../lib/theme.js';

const [ORIGIN_X, ORIGIN_Y] = [240, 740];
const [UNIT_X, UNIT_Y] = [220, 440];
const SAMPLES = 160;

const curve = (x) => 0.5 + 0.42 * Math.sin(1.35 * x + 0.4) * Math.exp(-0.12 * x);
const at = (x) => [ORIGIN_X + UNIT_X * x, ORIGIN_Y - UNIT_Y * curve(x)];
const slope = (x) => (curve(x + 1e-3) - curve(x - 1e-3)) / 2e-3;

/** Przykład: wykres na canvasie. Oś czasu slajdu zmienia tylko obiekt `state`, a `paintLayer` rysuje to, co w nim jest. */
export default {
  id: 'przyklad-wykres',
  summary: 'wykres na canvasie z liczbą na żywo',
  html: `${layer()}${stage(
    lettering('tytul', 'Wykres, punkt i styczna z liczbą na żywo', { x: 800, y: 90, size: 52 }),
    formula('os-x', 'x', { x: ORIGIN_X + 1180, y: ORIGIN_Y + 50, size: 50 }),
    formula('os-y', 'u', { x: ORIGIN_X - 44, y: ORIGIN_Y - 520, size: 50 }),
  )}`,
  notes: `
    <p>Krzywa rysuje się po wejściu na slajd.</p>
    <p>[klik] Punkt jedzie po krzywej, a styczna, strzałka i liczba idą za nim.</p>`,
  animate(section) {
    const [white, yellow, blue, line, muted] = ['--text', '--accent', '--blue', '--line', '--text-muted'].map(token);
    const state = { axes: 0, curve: 0, marker: 0, x: 0.35 };
    paintLayer(section, (ctx) => {
      drawGrid(ctx, { x: ORIGIN_X, y: ORIGIN_Y - 440, w: 1100, h: 440, step: 110, color: line, alpha: 0.5 * state.axes });
      drawAxes(ctx, [ORIGIN_X, ORIGIN_Y], { w: 1160 * state.axes, h: 510 * state.axes, color: muted });
      const shown = Math.round(SAMPLES * state.curve);
      const points = Array.from({ length: shown + 1 }, (_, i) => at((5 * i) / SAMPLES));
      strokePath(ctx, points, { color: blue, width: 6 });
      const [x, y] = at(state.x);
      const tilt = (-slope(state.x) * UNIT_Y) / UNIT_X;
      const reach = 150 / Math.hypot(1, tilt);
      const tangent = [
        [x - reach, y - reach * tilt],
        [x + reach, y + reach * tilt],
      ];
      strokePath(ctx, tangent, { color: yellow, width: 5, alpha: state.marker });
      drawDot(ctx, [x, y], { color: yellow, radius: 12, alpha: state.marker });
      drawArrow(ctx, [x, ORIGIN_Y + 46], [x + 190 * slope(state.x), ORIGIN_Y + 46], { color: yellow, width: 8, alpha: state.marker });
      drawText(ctx, `nachylenie ${decimal(slope(state.x), 2)}`, [1180, 250], { size: 50, color: white, alpha: state.marker });
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { axes: 1, duration: 1, ease: 'power2.out' }, 0.6);
        write(tl, [...glyphs(section, 'os-x'), ...glyphs(section, 'os-y')], { at: 1.1, duration: 0.6 });
        tl.to(state, { curve: 1, duration: 1.8, ease: 'power2.inOut' }, 1.3);
      },
      (tl) => {
        tl.to(state, { marker: 1, duration: 0.5 });
        tl.to(state, { x: 4.4, duration: 5, ease: 'power1.inOut' }, '<0.3');
      },
    ];
  },
};
