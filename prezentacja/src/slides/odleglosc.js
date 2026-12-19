import { film, valueAt } from '../components/film.js';
import { glyphs, heading, row, stage, write } from '../components/ink.js';
import data from '../filmy/odleglosc.json';
import source from '../filmy/odleglosc.webm';
import { layer, paintLayer } from '../lib/canvas.js';
import { token } from '../lib/theme.js';
import { clockCaption, MAP_AND_PLOT, paintClock } from './wspolne.js';

const TITLE = 'Czas nagrzania rośnie z kwadratem odległości';

/** Środki kolumn tabeli: odległość od grzanej krawędzi i chwila, w której jest tam najcieplej. */
const COLUMNS = [840, 1270];
const ROWS = [
  ['5 cm', '38 s'],
  ['10 cm', '149 s'],
].map((cells, i) => ({ name: `wiersz-${i}`, cells, mark: data.marks_s[i] }));

/** Ciepło idzie od lewej krawędzi stalowej płytki. Wiersz tabeli wchodzi, gdy jego krzywa na filmie dochodzi do szczytu. */
export default {
  id: 'odleglosc',
  title: TITLE,
  summary: 'ile czasu ciepło idzie przez płytkę',
  html: `${film(source, { ...MAP_AND_PLOT, fromStep: 1 })}${layer()}${stage(
    heading(TITLE),
    clockCaption(),
    row('naglowek', ['Odległość od grzanej krawędzi', 'Najcieplej po'], {
      xs: COLUMNS,
      y: 670,
      size: 34,
      tone: 'k-dim',
    }),
    ...ROWS.map(({ name, cells }, i) => row(name, cells, { xs: COLUMNS, y: 735 + 64 * i, size: 50 })),
    row('wniosek', ['2 razy dalej', '4 razy dłużej'], { xs: COLUMNS, y: 868, size: 46, tone: 'k-accent' }),
  )}`,
  notes: `
    <ul>
      <li>praktyczna zasada, która wychodzi z równania ciepła</li>
    </ul>
    <p>[klik] Grzejemy stalową płytkę przez trzy sekundy przy lewej krawędzi i patrzymy, kiedy ciepło dojdzie dalej.</p>
    <ul>
      <li>5 cm od krawędzi: najcieplej po 38 sekundach</li>
      <li>10 cm od krawędzi: dopiero po 149</li>
    </ul>
    <p>[klik] Droga dwa razy dłuższa, a czas prawie cztery razy dłuższy, bo rośnie z kwadratem odległości.</p>
    <ul>
      <li>dwa razy grubszy kotlet smaży się około cztery razy dłużej</li>
      <li>duże mięso potrafi siedzieć w piekarniku pół dnia</li>
    </ul>`,
  animate(section) {
    const yellow = token('--accent');
    const video = section.querySelector('video.film');
    const state = { show: 0 };
    paintLayer(section, (ctx) =>
      paintClock(ctx, `${Math.floor(valueAt(video, data, 'time_s'))} s`, { color: yellow, alpha: state.show }),
    );
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        write(tl, glyphs(section, 'zegar'), { at: 0.8, duration: 0.8 });
        tl.to(state, { show: 1, duration: 0.6 }, 1);
      },
      (tl) => {
        const start = tl.duration();
        write(tl, glyphs(section, 'naglowek'), { at: start, duration: 1 });
        ROWS.forEach(({ name, mark }) => write(tl, glyphs(section, name), { at: start + mark, duration: 0.8 }));
      },
      (tl) => write(tl, glyphs(section, 'wniosek')),
    ];
  },
};
