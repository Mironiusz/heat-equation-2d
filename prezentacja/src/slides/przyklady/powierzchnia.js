import { createHeatmap } from '../../components/heatmap.js';
import { glyphs, lettering, stage, write } from '../../components/ink.js';
import { drawSurface } from '../../components/surface.js';
import { drawDot, layer, paintLayer } from '../../lib/canvas.js';
import { createPlate, hotSpot, sampleField } from '../../lib/modes.js';
import { token } from '../../lib/theme.js';

const NODES = 80;

/** Czas końca animacji w jednostkach `alpha * t / dx^2`. */
const END = 90;

const plate = createPlate(NODES);
const spots = [hotSpot(0.33, 0.38, 0.06, 1), hotSpot(0.7, 0.6, 0.09, 0.72), hotSpot(0.62, 0.22, 0.05, 0.5)];
const start = plate.decompose(sampleField(NODES, (x, y) => spots.reduce((sum, spot) => sum + spot(x, y), 0)));

/** Przykład: to samo pole jako płaska mapa ciepła i jako powierzchnia 3D, liczone na żywo w przeglądarce. */
export default {
  id: 'przyklad-powierzchnia',
  summary: 'mapa ciepła i powierzchnia 3D liczone na żywo',
  html: `${layer()}${stage(
    lettering('tytul', 'Mapa ciepła i powierzchnia z {k-accent:jednego pola}', { x: 800, y: 90, size: 52 }),
    lettering('opis', 'Punkt 3D leży na powierzchni, bo używa tego samego rzutu', { x: 800, y: 850, size: 42, tone: 'k-dim' }),
  )}`,
  notes: `
    <p>Po lewej mapa, po prawej to samo pole, w którym wysokość to temperatura.</p>
    <p>[klik] Płytka podnosi się z widoku z góry do widoku 3D, a kamera zaczyna się powoli kołysać.</p>
    <p>[klik] Czas rusza i górki się rozpływają. Krok wstecz cofa też czas.</p>`,
  animate(section) {
    const blue = token('--blue');
    const paintMap = createHeatmap(NODES);
    const state = { reveal: 0, tilt: 0, time: 0 };
    paintLayer(section, (ctx, seconds) => {
      const field = plate.compose(start, (mu) => Math.exp(-mu * state.time * END));
      paintMap(ctx, field, { x: 90, y: 230, w: 460, h: 460, alpha: state.reveal });
      const view = {
        cx: 1070,
        cy: 460 + 50 * state.tilt,
        size: 460 + 190 * state.tilt,
        lift: 300 * state.tilt,
        yaw: state.tilt * (0.62 + 0.12 * Math.sin(seconds * 0.35)),
        pitch: Math.PI / 2 - 0.98 * state.tilt,
      };
      const project = drawSurface(ctx, field, NODES, view, { alpha: state.reveal, shade: state.tilt });
      const peak = Math.max(...field);
      const [row, column] = [Math.floor(field.indexOf(peak) / NODES), field.indexOf(peak) % NODES];
      drawDot(ctx, project(column / (NODES - 1) - 0.5, row / (NODES - 1) - 0.5, peak), { color: blue, radius: 10, alpha: state.tilt });
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { reveal: 1, duration: 1 }, 0.6);
      },
      (tl) => {
        tl.to(state, { tilt: 1, duration: 2.2, ease: 'power2.inOut' });
        write(tl, glyphs(section, 'opis'), { at: '<1' });
      },
      (tl) => tl.to(state, { time: 1, duration: 6, ease: 'power1.in' }),
    ];
  },
};
