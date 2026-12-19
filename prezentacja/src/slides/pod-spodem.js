import { createHeatmap } from '../components/heatmap.js';
import { dim, formula, glyphs, heading, ink, lettering, stage, write } from '../components/ink.js';
import { layer, paintLayer, strokeFrame } from '../lib/canvas.js';
import { createPlate, sampleField } from '../lib/modes.js';
import { token } from '../lib/theme.js';
import { STENCIL } from './wspolne.js';

const TITLE = 'Najprostsza pętla wybucha';

const NODES = 32;

/** Liczba `alpha * dt / dx^2`, ta sama po obu stronach. Prosta pętla jest na płytce stabilna tylko do 0,25. */
const RATIO = 0.35;
const STEPS = 15;

const SIDE = 440;
const [LEFT, RIGHT] = [210, 950].map((x) => ({ x, y: 245, w: SIDE, h: SIDE }));
const NAMES = { y: 745, size: 46 };

const plate = createPlate(NODES);
const start = plate.decompose(
  sampleField(NODES, (x, y) => (Math.abs(x - 0.5) < 0.2 && Math.abs(y - 0.5) < 0.2 ? 0.85 : 0.1)),
);

/** Przez ile każda z metod mnoży drganie w jednym kroku. */
const simpleLoop = (mu) => 1 - RATIO * mu;
const crankNicolson = (mu) => (1 - (RATIO * mu) / 2) / (1 + (RATIO * mu) / 2);

/** Pole po `steps` krokach metody. Między krokami jest mieszane z dwóch sąsiednich, żeby ruch był płynny. */
function fieldAfter(method, steps) {
  const whole = Math.floor(steps);
  const part = steps - whole;
  return plate.compose(start, (mu) => method(mu) ** whole * (1 - part + part * method(mu)));
}

/** Dwie metody od tego samego stanu i z tym samym krokiem czasu. Wybucha tylko prosta pętla. */
export default {
  id: 'pod-spodem',
  title: TITLE,
  summary: 'prosta pętla i nasza metoda obok siebie',
  html: `${layer()}${stage(
    heading(TITLE),
    formula('kod', STENCIL, { x: 800, y: 185, size: 46 }),
    lettering('nazwa-petla', 'Prosta pętla', { x: LEFT.x + SIDE / 2, ...NAMES }),
    lettering('nazwa-program', 'Nasz program', { x: RIGHT.x + SIDE / 2, ...NAMES }),
    lettering('metoda', 'Metoda Cranka-Nicolsona:\n{k-accent:stabilna przy każdym kroku}', {
      x: 460,
      y: 390,
      size: 48,
    }),
    lettering('czas', 'Siatka 700 x 700:\n{k-accent:około 4 ms na krok}', { x: 460, y: 555, size: 48 }),
  )}`,
  notes: `
    <ul>
      <li>jeszcze jeden slajd o tym, co jest pod spodem</li>
      <li>Rafał pokazał linijkę, która uśrednia sąsiadów, więc może wystarczy puścić ją w pętli i gotowe</li>
    </ul>
    <p>[klik] Po lewej taka pętla, a po prawej nasz program. Start i krok czasu są takie same.</p>
    <ul>
      <li>w kodzie po lewej nie ma błędu</li>
      <li>przy za dużym kroku punkt przeskakuje średnią sąsiadów, potem wraca jeszcze dalej i tak w kółko</li>
      <li>dla miedzi i naszej największej siatki pętla potrzebowałaby ponad sześciu tysięcy kroków na sekundę
      symulacji</li>
    </ul>
    <p>[klik] Dlatego używamy metody Cranka-Nicolsona, która nie wybucha przy żadnym kroku.</p>
    <ul>
      <li>duży układ równań do rozwiązania, u nas sprowadzony do czterech mnożeń macierzy w NumPy</li>
      <li>siatka 700 na 700: około 4 milisekund na krok, więc wszystko działa na żywo</li>
    </ul>`,
  animate(section) {
    const line = token('--line');
    const state = { show: 0, left: 1, steps: 0 };
    const [paintLoop, paintProgram] = [createHeatmap(NODES), createHeatmap(NODES)];
    paintLayer(section, (ctx) => {
      const sides = [
        [paintLoop, simpleLoop, LEFT, state.show * state.left],
        [paintProgram, crankNicolson, RIGHT, state.show],
      ];
      for (const [paint, method, place, alpha] of sides) {
        paint(ctx, fieldAfter(method, state.steps), { ...place, smooth: false, alpha });
        strokeFrame(ctx, place, { color: line, alpha });
      }
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        write(tl, glyphs(section, 'kod'), { at: 0.9, duration: 1.8 });
        tl.to(state, { show: 1, duration: 0.9 }, 1.8);
        write(tl, [...glyphs(section, 'nazwa-petla'), ...glyphs(section, 'nazwa-program')], { at: 2.2, duration: 1.2 });
      },
      (tl) => tl.to(state, { steps: STEPS, duration: 7.5, ease: 'none' }),
      (tl) => {
        tl.to(state, { left: 0, duration: 0.8 });
        dim(tl, [ink(section, 'kod'), ink(section, 'nazwa-petla')], { at: '<', duration: 0.8 });
        write(tl, glyphs(section, 'metoda'), { duration: 1.6 });
        write(tl, glyphs(section, 'czas'), { at: '<1', duration: 1.4 });
      },
    ];
  },
};
