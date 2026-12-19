import { appear, formula, glyphs, heading, ink, morph, stage, write } from '../components/ink.js';
import { drawDot, drawGrid, layer, paintLayer, strokePath } from '../lib/canvas.js';
import { token } from '../lib/theme.js';

const TITLE = 'W dwóch wymiarach działa ta sama zasada';
const [CENTER_X, CENTER_Y, STEP] = [430, 490, 120];

/** Siatka ma tyle punktów od środka w każdą stronę. */
const REACH = 2;
const OFFSETS = Array.from({ length: 2 * REACH + 1 }, (_, i) => i - REACH);
const FORMULA = { x: 1150, y: 510, size: 66 };

const pointAt = (column, row) => [CENTER_X + STEP * column, CENTER_Y + STEP * row];

/** Siatka punktów z góry. Środkowy punkt ma najpierw dwóch sąsiadów, a potem czterech, i tak samo rośnie równanie obok. */
export default {
  id: 'dwa-wymiary',
  title: TITLE,
  summary: 'sąsiedzi z czterech stron i laplasjan',
  html: `${layer()}${stage(
    heading(TITLE),
    formula('os-x', 'x', { x: CENTER_X + STEP * REACH + 42, y: CENTER_Y + 12, size: 52, tone: 'k-space' }),
    formula('os-y', 'y', { x: CENTER_X, y: CENTER_Y - STEP * REACH - 28, size: 52, tone: 'k-space' }),
    formula(
      'jeden',
      String.raw`\class{k-accent}{\frac{\partial u}{\partial t}} = \alpha \, \class{k-space}{\frac{\partial^2 u}{\partial x^2}}`,
      FORMULA,
    ),
    formula(
      'dwa',
      String.raw`\class{k-accent}{\frac{\partial u}{\partial t}} = \alpha \, \Big( \class{k-space}{\frac{\partial^2 u}{\partial x^2}} + \class{k-space}{\frac{\partial^2 u}{\partial y^2}} \Big)`,
      FORMULA,
    ),
    formula(
      'laplasjan',
      String.raw`\class{k-accent}{\frac{\partial u}{\partial t}} = \alpha \, \class{k-space}{\nabla^2 u}`,
      { ...FORMULA, size: 84 },
    ),
  )}`,
  notes: `
    <ul>
      <li>płytka ma dwa wymiary, ale zasada jest ta sama</li>
    </ul>
    <p>[klik] Dochodzą sąsiedzi z góry i z dołu, więc dodajemy drugą pochodną w drugim kierunku.</p>
    <p>[klik] Taka suma nazywa się laplasjan i ma swój własny symbol.</p>
    <ul>
      <li>to on był wypisany na pierwszym slajdzie</li>
      <li>dalej mówi, jak bardzo punkt różni się od średniej sąsiadów</li>
    </ul>`,
  animate(section) {
    const [white, yellow, blue, line] = ['--text', '--accent', '--blue', '--line'].map(token);
    const state = { show: 0, middle: 0, alongX: 0, alongY: 0 };

    /** Sąsiedzi po obu stronach środka w kierunku `(column, row)`. `shown` od 0 do 1 wysuwa ich ze środka. */
    function paintNeighbours(ctx, column, row, shown) {
      if (!shown) return;
      const ends = [-1, 1].map((side) => pointAt(side * column * shown, side * row * shown));
      strokePath(ctx, ends, { color: blue, width: 6 });
      for (const end of ends) drawDot(ctx, end, { color: blue, radius: 16, glow: 2.6 });
    }

    paintLayer(section, (ctx) => {
      const [left, top] = pointAt(-REACH, -REACH);
      const side = 2 * REACH * STEP;
      drawGrid(ctx, { x: left, y: top, w: side, h: side, step: STEP, color: line, alpha: state.show });
      for (const row of OFFSETS)
        for (const column of OFFSETS)
          drawDot(ctx, pointAt(column, row), { color: white, radius: 8, glow: 0, alpha: 0.55 * state.show });
      paintNeighbours(ctx, 1, 0, state.alongX);
      paintNeighbours(ctx, 0, 1, state.alongY);
      drawDot(ctx, pointAt(0, 0), { color: yellow, radius: 19, glow: 2.6, alpha: state.middle });
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { show: 1, duration: 0.9 }, 0.5);
        tl.to(state, { middle: 1, duration: 0.5 }, 1.2);
        tl.to(state, { alongX: 1, duration: 0.9, ease: 'power2.out' }, 1.6);
        appear(tl, ink(section, 'os-x'), { at: 1.9 });
        write(tl, glyphs(section, 'jeden'), { at: 1.6 });
      },
      (tl) => {
        tl.to(state, { alongY: 1, duration: 0.9, ease: 'power2.out' });
        appear(tl, ink(section, 'os-y'), { at: '<0.3' });
        morph(tl, section, 'jeden', 'dwa', { at: '<' });
      },
      (tl) => morph(tl, section, 'dwa', 'laplasjan', { duration: 1.4 }),
    ];
  },
};
