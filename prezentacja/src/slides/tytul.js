import { film } from '../components/film.js';
import { glyphs, lettering, stage, write } from '../components/ink.js';
import source from '../filmy/tytul.webm';

const TITLE = 'Równanie ciepła w 2D';

/** Palnik pisze laplasjan na blasze, a pod spodem pisze się tytuł. Film kończy się czernią, więc zapętla się bez szwu. */
export default {
  id: 'tytul',
  title: TITLE,
  summary: 'tytuł i kto o czym mówi',
  html: `${film(source, { loop: true, still: 5.2 })}${stage(
    lettering('tytul', TITLE, { x: 800, y: 690, size: 96 }),
    lettering('autorzy', 'Rafał Mironko, Jakub Mieczkowski', { x: 800, y: 780, size: 44, tone: 'k-dim' }),
  )}`,
  notes: `
    <ul>
      <li>aplikacja, która symuluje rozchodzenie się ciepła w płaskiej płytce</li>
      <li>filmy w tle też są nagrane naszym programem.</li>
      <li>ja opowiem o samym zjawisku i o tym, skąd się bierze równanie ciepła, a Kuba pokaże, co fajnego da się zrobić
      w naszej aplikacji.</li>
    </ul>`,
  animate(section) {
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 1, duration: 2.2 });
        write(tl, glyphs(section, 'autorzy'), { at: 2.8, duration: 1.4 });
      },
    ];
  },
};
