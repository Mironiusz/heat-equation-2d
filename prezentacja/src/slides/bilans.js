import { film, valueAt } from '../components/film.js';
import { glyphs, heading, lettering, row, stage, write } from '../components/ink.js';
import data from '../filmy/bilans.json';
import source from '../filmy/bilans.webm';
import { layer, paintLayer } from '../lib/canvas.js';
import { token } from '../lib/theme.js';
import { clock } from './timing.js';
import { clockCaption, MAP_AND_PLOT, paintClock } from './wspolne.js';

const TITLE = 'Płytka nagrzewa się, aż oddaje tyle, ile dostaje';
const COLUMNS = [740, 1030, 1340];

/** Procesor, który stale dostaje 30 W. Moce mają kolory z wykresu aplikacji: dostarczana czerwony, oddawana niebieski. */
export default {
  id: 'bilans',
  title: TITLE,
  summary: 'procesor bez wentylatora i bilans mocy',
  html: `${film(source, { ...MAP_AND_PLOT, fromStep: 1 })}${layer()}${stage(
    heading(TITLE),
    clockCaption(),
    lettering('kiedy', 'Po 15 minutach bez wentylatora:', { x: COLUMNS[1], y: 680, size: 36, tone: 'k-dim' }),
    row('nazwy', ['Dostaje', 'Oddaje', 'Temperatura'], { xs: COLUMNS, y: 745, size: 40 }),
    row('liczby', ['{k-heat:30 W}', '{k-space:29,7 W}', '{k-accent:176 °C}'], { xs: COLUMNS, y: 825, size: 68 }),
  )}`,
  notes: `
    <ul>
      <li>przykład, który każdy ma w komputerze, czyli procesor</li>
      <li>w aplikacji: aluminiowa płytka, która na środku cały czas dostaje 30 watów</li>
    </ul>
    <p>[klik] Czerwona linia to moc, którą płytka dostaje, a niebieska to moc, którą oddaje powietrzu.</p>
    <ul>
      <li>zimna płytka prawie nic nie oddaje, więc szybko się nagrzewa</li>
      <li>im cieplejsza, tym więcej oddaje, aż linie się spotykają i temperatura staje w miejscu</li>
    </ul>
    <p>[klik] Staje na 176 stopniach, a tego prawdziwy procesor by nie wytrzymał.</p>
    <ul>
      <li>przydałby się wentylator, ale ten włączy już Kuba, który pokaże, co da się robić w naszej aplikacji</li>
    </ul>`,
  animate(section) {
    const yellow = token('--accent');
    const video = section.querySelector('video.film');
    const state = { show: 0 };
    paintLayer(section, (ctx) =>
      paintClock(ctx, clock(Math.floor(valueAt(video, data, 'time_s'))), { color: yellow, alpha: state.show }),
    );
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        write(tl, glyphs(section, 'zegar'), { at: 0.8, duration: 0.8 });
        tl.to(state, { show: 1, duration: 0.6 }, 1);
      },
      () => {},
      (tl) => {
        write(tl, glyphs(section, 'kiedy'), { duration: 0.9 });
        write(tl, glyphs(section, 'nazwy'), { at: '<0.4', duration: 0.9 });
        write(tl, glyphs(section, 'liczby'), { at: '<0.4', duration: 1.2 });
      },
    ];
  },
};
