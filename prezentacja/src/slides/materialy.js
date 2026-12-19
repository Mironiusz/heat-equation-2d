import { film, valueAt } from '../components/film.js';
import { glyphs, heading, lettering, row, stage, write } from '../components/ink.js';
import data from '../filmy/materialy.json';
import source from '../filmy/materialy.webm';
import { drawText, layer, paintLayer, strokeFrame } from '../lib/canvas.js';
import { token } from '../lib/theme.js';

const TITLE = 'Ten sam palnik, trzy różne materiały';
const [SIDE, GAP] = [440, 60];
const FRAME = { x: 80, y: 180, w: 3 * SIDE + 2 * GAP, h: SIDE };
const PLATES = [0, 1, 2].map((i) => ({ x: FRAME.x + i * (SIDE + GAP), y: FRAME.y, w: SIDE, h: SIDE }));
const CENTERS = PLATES.map(({ x }) => x + SIDE / 2);

/** Tyle sekund trwa grzanie, w filmie i w symulacji tak samo. */
const HEATING_S = 8;

/** Trzy płytki w jednej skali kolorów. Temperatury pod nimi idą za filmem, a ich podpis wchodzi, gdy film się kończy. */
export default {
  id: 'materialy',
  title: TITLE,
  summary: 'miedź, stal nierdzewna i laminat pod tym samym palnikiem',
  html: `${film(source, { ...FRAME, fromStep: 1 })}${layer()}${stage(
    heading(TITLE),
    row('nazwy', ['Miedź', 'Stal nierdzewna', 'Laminat FR4'], { xs: CENTERS, y: 160, size: 44 }),
    lettering('opis-temperatura', 'Najwyższa temperatura po 8 s', { x: 800, y: 738, size: 34, tone: 'k-dim' }),
    row('dyfuzyjnosc', ['117', '4,0', '0,44'], { xs: CENTERS, y: 812, size: 56 }),
    lettering('opis-dyfuzyjnosc', 'Dyfuzyjność alfa w mm²/s', { x: 800, y: 862, size: 34, tone: 'k-dim' }),
  )}`,
  notes: `
    <ul>
      <li>zasada ta sama dla każdego materiału, ale tempo już nie</li>
      <li>trzy płytki o takich samych wymiarach: miedź, stal nierdzewna i laminat, z którego robi się płytki
      drukowane</li>
    </ul>
    <p>[klik] Każdą grzejemy tak samo przez osiem sekund.</p>
    <ul>
      <li>miedź: około 40 stopni, ciepło od razu rozchodzi się na boki</li>
      <li>stal: prawie 60</li>
      <li>laminat: około 110, ciepło prawie nie rusza się z miejsca</li>
    </ul>
    <p>[klik] Odpowiada za to głównie alfa z równania, czyli dyfuzyjność.</p>
    <ul>
      <li>w miedzi ponad 260 razy większa niż w laminacie</li>
      <li>dlatego na płytkach drukowanych ciepło od układów odprowadza się miedzią</li>
    </ul>`,
  animate(section) {
    const [yellow, line] = ['--accent', '--line'].map(token);
    const video = section.querySelector('video.film');
    const state = { show: 0, temperature: 0 };
    paintLayer(section, (ctx) => {
      const hottest = valueAt(video, data, 'max_temperature_c');
      PLATES.forEach((plate, i) => {
        strokeFrame(ctx, plate, { color: line, alpha: state.show });
        drawText(ctx, `${Math.round(hottest[i])} °C`, [CENTERS[i], 692], {
          size: 64,
          color: yellow,
          alpha: state.temperature,
        });
      });
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { show: 1, duration: 0.6 }, 0.6);
        write(tl, glyphs(section, 'nazwy'), { at: 0.8, duration: 1.2 });
      },
      (tl) => {
        const start = tl.duration();
        tl.to(state, { temperature: 1, duration: 0.4 });
        write(tl, glyphs(section, 'opis-temperatura'), { at: start + HEATING_S, duration: 0.8 });
      },
      (tl) => {
        write(tl, glyphs(section, 'dyfuzyjnosc'), { duration: 1 });
        write(tl, glyphs(section, 'opis-dyfuzyjnosc'), { at: '<0.4', duration: 0.8 });
      },
    ];
  },
};
