import { appear, formula, glyphs, heading, ink, lettering, stage, write } from '../components/ink.js';
import { drawArrow, drawDot, layer, paintLayer, strokePath } from '../lib/canvas.js';
import { inferno } from '../lib/colormap.js';
import { token } from '../lib/theme.js';

const TITLE = 'Ciepło płynie z gorącego do zimnego';
const [LEFT, WIDTH_PX, FLOOR, LIFT] = [200, 1200, 650, 350];
const [ROD_TOP, ROD_HEIGHT] = [700, 74];
const ARROW_Y = ROD_TOP + ROD_HEIGHT + 45;
const SAMPLES = 160;
const GRAINS = 46;

/** Stromość spadku temperatury w środku pręta. Końce wykresu są wtedy prawie płaskie, więc nic tam nie płynie. */
const STEEPNESS = 13;

/** Strzałka strumienia ma tyle pikseli na jednostkę nachylenia wykresu. */
const ARROW_PER_SLOPE = 100;

/** Położenia stycznej od 0 do 1 wzdłuż pręta: po pierwszym kliku, w najbardziej stromym miejscu i na gorącym, płaskim końcu. */
const [MODERATE, STEEPEST, FLAT_AND_HOT] = [0.34, 0.5, 0.07];

const LEGEND = [
  { name: 'q', symbol: String.raw`\class{k-space}{q}`, text: 'strumień ciepła' },
  { name: 'u', symbol: 'u', text: 'temperatura' },
  { name: 'k', symbol: 'k', text: 'przewodność materiału' },
].map((entry, i) => ({ ...entry, y: 372 + 58 * i }));

/** Temperatura pręta od gorącego lewego końca do zimnego prawego, w ułamkach skali kolorów. */
const temperature = (x) => 0.1 + 0.82 / (1 + Math.exp(STEEPNESS * (x - 0.5)));
const slope = (x) => (temperature(x + 1e-3) - temperature(x - 1e-3)) / 2e-3;
const point = (x) => [LEFT + WIDTH_PX * x, FLOOR - LIFT * temperature(x)];

/** Pręt i jego wykres temperatury. Styczna jedzie po krzywej, a strzałka pod nią to strumień, proporcjonalny do nachylenia. */
export default {
  id: 'fourier',
  title: TITLE,
  summary: 'metalowy pręt i prawo Fouriera',
  html: `${layer()}${stage(
    heading(TITLE),
    formula('prawo', String.raw`\class{k-space}{q} = - k \, \class{k-space}{\frac{\partial u}{\partial x}}`, {
      x: 1190,
      y: 250,
      size: 80,
    }),
    ...LEGEND.flatMap(({ name, symbol, text, y }) => [
      formula(`znak-${name}`, symbol, { x: 1010, y, size: 46, anchor: 'start' }),
      lettering(`opis-${name}`, text, { x: 1060, y, size: 40, anchor: 'start', tone: 'k-dim' }),
    ]),
  )}`,
  notes: `
    <ul>
      <li>metalowy pręt: z lewej gorący, z prawej zimny, nad nim wykres temperatury</li>
      <li>ciepło płynie od gorącego końca do zimnego, jak w łyżeczce zostawionej w herbacie</li>
    </ul>
    <p>[klik] Opisuje to prawo Fouriera.</p>
    <ul>
      <li>q to strumień, czyli ile ciepła przepływa w każdej sekundzie</li>
      <li>pochodna to nachylenie wykresu</li>
      <li>k mówi, jak dobrze materiał przewodzi</li>
      <li>minus, bo ciepło płynie w dół wykresu</li>
    </ul>
    <p>[klik] Im bardziej stromy wykres, tym szybciej płynie ciepło.</p>
    <ul>
      <li>gdzie płasko, tam nie płynie nic, nawet jeśli jest bardzo gorąco</li>
      <li>liczy się tylko różnica temperatur</li>
    </ul>`,
  animate(section) {
    const [white, yellow, blue, line] = ['--text', '--accent', '--blue', '--line'].map(token);
    const state = { draw: 0, flow: 0, tangent: 0, at: MODERATE };

    function paintRod(ctx) {
      const rod = ctx.createLinearGradient(LEFT, 0, LEFT + WIDTH_PX, 0);
      for (let i = 0; i <= 24; i++) rod.addColorStop(i / 24, `rgb(${inferno(temperature(i / 24)).join(' ')})`);
      ctx.save();
      ctx.globalAlpha = Math.min(1, state.draw * 2);
      ctx.fillStyle = rod;
      ctx.beginPath();
      ctx.roundRect(LEFT, ROD_TOP, WIDTH_PX, ROD_HEIGHT, 14);
      ctx.fill();
      ctx.restore();
    }

    function paintCurve(ctx) {
      const floor = [
        [LEFT, FLOOR],
        [LEFT + WIDTH_PX, FLOOR],
      ];
      strokePath(ctx, floor, { color: line, width: 2, alpha: state.draw });
      const shown = Math.round(SAMPLES * state.draw);
      if (shown) {
        const curve = Array.from({ length: shown + 1 }, (_, i) => point(i / SAMPLES));
        strokePath(ctx, curve, { color: white, width: 5 });
      }
    }

    /** Ziarna płyną przez pręt tym wyraźniej, im większy jest strumień w danym miejscu. */
    function paintGrains(ctx, seconds) {
      for (let i = 0; i < GRAINS; i++) {
        const x = (i / GRAINS + seconds * 0.045) % 1;
        const y = ROD_TOP + ROD_HEIGHT * (0.16 + 0.68 * ((i * 0.618) % 1));
        drawDot(ctx, [LEFT + WIDTH_PX * x, y], {
          color: white,
          radius: 3.5,
          glow: 0,
          alpha: state.flow * Math.min(1, -slope(x) / 2),
        });
      }
    }

    function paintTangent(ctx) {
      const [x, y] = point(state.at);
      const gradient = (-slope(state.at) * LIFT) / WIDTH_PX;
      const reach = 150 / Math.hypot(1, gradient);
      const tangent = [
        [x - reach, y - reach * gradient],
        [x + reach, y + reach * gradient],
      ];
      strokePath(ctx, tangent, { color: blue, width: 5, alpha: state.tangent });
      drawDot(ctx, [x, y], { color: yellow, alpha: state.tangent });
      drawArrow(ctx, [x, ARROW_Y], [x - slope(state.at) * ARROW_PER_SLOPE * state.tangent, ARROW_Y], {
        color: blue,
        width: 9,
      });
    }

    paintLayer(section, (ctx, seconds) => {
      paintRod(ctx);
      paintCurve(ctx);
      paintGrains(ctx, seconds);
      paintTangent(ctx);
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { draw: 1, duration: 1.8, ease: 'power2.inOut' }, 0.6);
      },
      (tl) => {
        write(tl, glyphs(section, 'prawo'));
        tl.to(state, { flow: 1, tangent: 1, duration: 0.8 }, '<0.6');
        LEGEND.forEach(({ name }) =>
          appear(tl, [ink(section, `znak-${name}`), ink(section, `opis-${name}`)], { at: '<0.4' }),
        );
      },
      (tl) => {
        tl.to(state, { at: STEEPEST, duration: 2, ease: 'power2.inOut' });
        tl.to(state, { at: FLAT_AND_HOT, duration: 3, ease: 'power2.inOut' }, '+=1.5');
      },
    ];
  },
};
