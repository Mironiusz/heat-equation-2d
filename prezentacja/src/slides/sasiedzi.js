import { formula, glyphs, heading, lettering, morph, stage, write } from '../components/ink.js';
import { drawArrow, drawDot, layer, paintLayer, strokePath } from '../lib/canvas.js';
import { token } from '../lib/theme.js';

const TITLE = 'Każdy punkt dąży do średniej swoich sąsiadów';
const [FLOOR, LIFT] = [770, 400];
const XS = [430, 800, 1170];
const [FIRST, THIRD] = [0.32, 0.62];
const MEAN = (FIRST + THIRD) / 2;
const FORMULA = { x: 800, y: 250, size: 68 };

const heightOf = (u) => FLOOR - LIFT * u;

/** Wysokość linii, która łączy wierzchołki obu sąsiadów. Nad środkowym punktem jest to ich średnia. */
const meanLineAt = (x) => [x, heightOf(FIRST + ((THIRD - FIRST) * (x - XS[0])) / (XS[2] - XS[0]))];

/** Trzy sąsiednie punkty pręta. Środkowy dąży do średniej sąsiadów, a z tego zdania wychodzi druga pochodna. */
export default {
  id: 'sasiedzi',
  title: TITLE,
  summary: 'trzy punkty obok siebie i średnia sąsiadów',
  html: `${layer()}${stage(
    heading(TITLE),
    ...XS.map((x, i) => formula(`u${i + 1}`, `u_${i + 1}`, { x, y: FLOOR + 62, size: 54 })),
    lettering('srednia', '{k-space:średnia sąsiadów}', { x: 856, y: heightOf(MEAN) + 48, size: 38, anchor: 'start' }),
    formula(
      'roznica',
      String.raw`\class{k-accent}{\frac{\partial u_2}{\partial t}} \;\sim\; \class{k-space}{\frac{u_1 + u_3}{2} - u_2}`,
      FORMULA,
    ),
    formula(
      'iloraz',
      String.raw`\class{k-accent}{\frac{\partial u_2}{\partial t}} = \alpha \, \class{k-space}{\frac{u_1 - 2 u_2 + u_3}{\Delta x^2}}`,
      FORMULA,
    ),
    formula(
      'pochodna',
      String.raw`\class{k-accent}{\frac{\partial u}{\partial t}} = \alpha \, \class{k-space}{\frac{\partial^2 u}{\partial x^2}}`,
      FORMULA,
    ),
  )}`,
  notes: `
    <ul>
      <li>przybliżamy pręt, zostają trzy punkty obok siebie</li>
      <li>wysokość to znowu temperatura</li>
    </ul>
    <p>[klik] Środkowy punkt jest cieplejszy niż średnia sąsiadów, więc stygnie.</p>
    <ul>
      <li>z prawa Fouriera: oddaje więcej ciepła, niż dostaje</li>
    </ul>
    <p>[klik] Gdyby był zimniejszy od średniej, to by się ogrzewał.</p>
    <ul>
      <li>każdy punkt dąży do średniej swoich sąsiadów, tym szybciej, im bardziej się od niej różni</li>
    </ul>
    <p>[klik] Szybkość zmiany temperatury jest proporcjonalna do średniej sąsiadów minus temperatura naszego punktu.</p>
    <p>[klik] Teraz trochę porządków.</p>
    <ul>
      <li>mnożymy przez dwa, dzielimy przez kwadrat odległości między punktami</li>
      <li>stałe materiału zbieramy w jedną liczbę alfa</li>
      <li>z tego wzoru korzysta też nasz program</li>
    </ul>
    <p>[klik] Punkty coraz bliżej siebie, więc wychodzi druga pochodna temperatury po położeniu.</p>
    <ul>
      <li>to już całe równanie ciepła w jednym wymiarze</li>
    </ul>`,
  animate(section) {
    const [white, yellow, blue, line] = ['--text', '--accent', '--blue', '--line'].map(token);
    const state = { show: 0, middle: 0.86, mean: 0, arrow: 0 };

    function paintMeanLine(ctx) {
      const half = ((XS[2] - XS[0]) / 2) * state.mean;
      strokePath(ctx, [meanLineAt(XS[1] - half), meanLineAt(XS[1] + half)], {
        color: blue,
        width: 3,
        dash: [10, 12],
        alpha: state.mean,
      });
    }

    /** Słupki wyrastają po kolei od lewej, a środkowy ma wysokość, którą zmieniają kroki slajdu. */
    function paintPoints(ctx) {
      [FIRST, state.middle, THIRD].forEach((u, i) => {
        const top = [XS[i], heightOf(u * Math.min(1, Math.max(0, state.show * 1.6 - i * 0.3)))];
        const color = i === 1 ? yellow : white;
        strokePath(ctx, [[XS[i], FLOOR], top], { color, width: 3, alpha: 0.35 });
        drawDot(ctx, top, { color, radius: 15, glow: 2.6, alpha: Math.min(1, state.show * 2) });
      });
    }

    /** Strzałka od środkowego punktu w stronę średniej. Przy samej średniej znika. */
    function paintPull(ctx) {
      const [from, gap] = [heightOf(state.middle), heightOf(MEAN) - heightOf(state.middle)];
      if (Math.abs(gap) > 44)
        drawArrow(ctx, [756, from + Math.sign(gap) * 8], [756, from + gap * 0.82 * state.arrow], {
          color: yellow,
          width: 8,
          alpha: state.arrow,
        });
    }

    paintLayer(section, (ctx) => {
      const floor = [
        [250, FLOOR],
        [1350, FLOOR],
      ];
      strokePath(ctx, floor, { color: line, width: 2, alpha: state.show });
      paintMeanLine(ctx);
      paintPoints(ctx);
      drawDot(ctx, [XS[1], heightOf(MEAN)], { color: blue, radius: 10, glow: 0, alpha: state.mean });
      paintPull(ctx);
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { show: 1, duration: 1.5, ease: 'power2.out' }, 0.7);
        XS.forEach((_, i) => write(tl, glyphs(section, `u${i + 1}`), { at: 1.2 + 0.2 * i, duration: 0.6 }));
      },
      (tl) => {
        tl.to(state, { mean: 1, duration: 1, ease: 'power2.inOut' });
        write(tl, glyphs(section, 'srednia'), { at: '<0.5', duration: 0.9 });
        tl.to(state, { arrow: 1, duration: 0.7, ease: 'power2.out' });
        tl.to(state, { middle: 0.66, duration: 2, ease: 'power2.out' }, '+=0.4');
      },
      (tl) => {
        tl.to(state, { middle: 0.08, duration: 1, ease: 'power2.inOut' });
        tl.to(state, { middle: 0.28, duration: 2, ease: 'power2.out' }, '+=0.5');
      },
      (tl) => {
        write(tl, glyphs(section, 'roznica'), { duration: 1.8 });
        tl.to(state, { middle: 0.8, duration: 1.4, ease: 'power2.inOut' }, '<');
      },
      (tl) => morph(tl, section, 'roznica', 'iloraz'),
      (tl) => {
        morph(tl, section, 'iloraz', 'pochodna', { duration: 1.4 });
        tl.to(state, { middle: MEAN, duration: 3, ease: 'power2.out' }, '<0.4');
      },
    ];
  },
};
