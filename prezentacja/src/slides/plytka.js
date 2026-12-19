import { formula, glyphs, heading, lettering, stage, write } from '../components/ink.js';
import { drawArrow, layer, paintLayer } from '../lib/canvas.js';
import { inferno } from '../lib/colormap.js';
import { token } from '../lib/theme.js';

const TITLE = 'Prawdziwa płytka oddaje ciepło powietrzu';
const [LEFT, RIGHT, TOP, BOTTOM] = [230, 1370, 545, 630];
const CENTER = (LEFT + RIGHT) / 2;
const MIDDLE = (TOP + BOTTOM) / 2;
const LABELS_Y = 835;

/** Odległości strzałek przewodzenia od środka płytki, w obie strony. */
const CONDUCTION_SPOTS = [70, 210, 350];
const LOSS_SPOTS = Array.from({ length: 12 }, (_, i) => LEFT + 40 + (i * (RIGHT - LEFT - 80)) / 11);
const HEATER_SPOTS = [-60, 0, 60];
const HEATER_TOP = 375;

/** Strzałki strat bliżej środka niż tyle pikseli ustępują miejsca palnikowi. */
const HEATER_REACH = 110;

const EQUATION = [
  String.raw`\class{k-rate}{\rho c d} \, \class{k-rate k-accent}{\frac{\partial u}{\partial t}} \class{k-rate}{=}`,
  String.raw`\class{k-space}{k d \, \nabla^2 u}`,
  String.raw`\class{k-loss}{\; - \; 2 h \, (u - T_{\mathrm{ot}})}`,
  String.raw`\class{k-power}{\; + \; p}`,
].join(' ');

/** Przekrój płytki z boku. Każdy człon równania dopisuje się razem ze swoimi strzałkami i podpisem w tym samym kolorze. */
export default {
  id: 'plytka',
  title: TITLE,
  summary: 'chłodzenie powietrzem, palnik i pełne równanie',
  html: `${layer()}${stage(
    heading(TITLE),
    formula('rownanie', EQUATION, { x: 800, y: 255, size: 72 }),
    lettering('przewodzenie', 'Przewodzenie w płytce', { x: 330, y: LABELS_Y, size: 42, tone: 'k-space' }),
    lettering('straty', 'Oddawanie ciepła powietrzu', { x: 875, y: LABELS_Y, size: 42, tone: 'k-loss' }),
    lettering('palnik', 'Moc palnika', { x: 1325, y: LABELS_Y, size: 42, tone: 'k-power' }),
  )}`,
  notes: `
    <ul>
      <li>prawdziwa płytka też stygnie, więc patrzymy na nią z boku</li>
      <li>lewa strona równania: ile ciepła zostaje w kawałku płytki</li>
      <li>prawa strona: na razie samo przewodzenie</li>
    </ul>
    <p>[klik] Gorąca płytka oddaje ciepło powietrzu tak samo jak kubek z herbatą.</p>
    <ul>
      <li>im większa różnica temperatur, tym szybciej stygnie</li>
      <li>h mówi, jak mocno powietrze chłodzi, z wentylatorem rośnie</li>
      <li>dwójka, bo płytka stygnie i górą, i dołem</li>
    </ul>
    <p>[klik] Na końcu dochodzi moc, którą sami dostarczamy, na przykład palnikiem.</p>
    <ul>
      <li>to już pełne równanie, które rozwiązuje nasza aplikacja</li>
    </ul>`,
  animate(section) {
    const [blue, teal, gold] = ['--blue', '--teal', '--gold'].map(token);
    const state = { show: 0, conduction: 0, loss: 0, heater: 0, hot: 0.45 };
    const temperature = (x) => 0.12 + state.hot * Math.exp(-(((x - CENTER) / 300) ** 2));

    /** Powolne pulsowanie długości strzałek. */
    const pulse = (seconds, offset) => 1 + 0.12 * Math.sin(seconds * 3 + offset);

    function paintPlate(ctx) {
      const metal = ctx.createLinearGradient(LEFT, 0, RIGHT, 0);
      for (let i = 0; i <= 32; i++)
        metal.addColorStop(i / 32, `rgb(${inferno(temperature(LEFT + ((RIGHT - LEFT) * i) / 32)).join(' ')})`);
      ctx.save();
      ctx.globalAlpha = state.show;
      ctx.fillStyle = metal;
      ctx.beginPath();
      ctx.roundRect(LEFT, TOP, RIGHT - LEFT, BOTTOM - TOP, 10);
      ctx.fill();
      ctx.restore();
    }

    function paintConduction(ctx, seconds) {
      for (const side of [-1, 1]) {
        CONDUCTION_SPOTS.forEach((from, i) => {
          const start = CENTER + side * from;
          drawArrow(
            ctx,
            [start, MIDDLE],
            [start + side * (104 - 18 * i) * state.conduction * pulse(seconds, i), MIDDLE],
            { color: blue, width: 9 },
          );
        });
      }
    }

    /** Im cieplejsze miejsce, tym dłuższa strzałka. Pod zapalonym palnikiem górne strzałki znikają, żeby się nie krzyżowały. */
    function paintLoss(ctx, seconds) {
      LOSS_SPOTS.forEach((x, i) => {
        const length = (26 + 110 * temperature(x)) * state.loss * pulse(seconds, i * 1.7);
        const underHeater = Math.abs(x - CENTER) < HEATER_REACH;
        drawArrow(ctx, [x, TOP - 12], [x, TOP - 12 - length], {
          color: teal,
          width: 6,
          alpha: underHeater ? 1 - state.heater : 1,
        });
        drawArrow(ctx, [x, BOTTOM + 12], [x, BOTTOM + 12 + length], { color: teal, width: 6 });
      });
    }

    function paintHeater(ctx, seconds) {
      const reach = (TOP - 16 - HEATER_TOP) * state.heater;
      HEATER_SPOTS.forEach((x, i) =>
        drawArrow(
          ctx,
          [CENTER + x, HEATER_TOP],
          [CENTER + x, HEATER_TOP + reach * (0.94 + 0.05 * pulse(seconds, i * 2))],
          { color: gold, width: 11 },
        ),
      );
    }

    paintLayer(section, (ctx, seconds) => {
      paintPlate(ctx);
      paintConduction(ctx, seconds);
      paintLoss(ctx, seconds);
      paintHeater(ctx, seconds);
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { show: 1, duration: 0.8 }, 0.5);
        write(tl, glyphs(section, 'rownanie', 'k-rate'), { at: 1.2 });
        write(tl, glyphs(section, 'rownanie', 'k-space'), { at: 2.3, duration: 0.9 });
        tl.to(state, { conduction: 1, duration: 0.9, ease: 'power2.out' }, 2.5);
        write(tl, glyphs(section, 'przewodzenie'), { at: 2.7 });
      },
      (tl) => {
        write(tl, glyphs(section, 'rownanie', 'k-loss'), { duration: 1.1 });
        tl.to(state, { loss: 1, duration: 0.9, ease: 'power2.out' }, '<0.3');
        write(tl, glyphs(section, 'straty'), { at: '<0.2' });
        tl.to(state, { hot: 0.2, duration: 2 }, '<0.4');
      },
      (tl) => {
        write(tl, glyphs(section, 'rownanie', 'k-power'), { duration: 0.7 });
        tl.to(state, { heater: 1, duration: 0.7, ease: 'power2.in' }, '<0.2');
        write(tl, glyphs(section, 'palnik'), { at: '<0.3', duration: 0.7 });
        tl.to(state, { hot: 0.85, duration: 2.4, ease: 'power2.out' }, '<0.3');
      },
    ];
  },
};
