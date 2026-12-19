import { film, valueAt } from '../components/film.js';
import { appear, glyphs, heading, lettering, stage, write } from '../components/ink.js';
import recordData from '../filmy/laminat-rekord.json';
import recordFilm from '../filmy/laminat-rekord.webm';
import laminateData from '../filmy/laminat.json';
import laminateFilm from '../filmy/laminat.webm';
import { drawText, layer, paintLayer, strokeFrame, strokePath } from '../lib/canvas.js';
import { grouped } from '../lib/number.js';
import { token } from '../lib/theme.js';

const TITLE = 'Jak przypalić płytkę drukowaną w trzy sekundy';
const FRAME = { x: 40, y: 150, w: 1120, h: 630 };
const SIDE_X = 1382;

/** Temperatura zeszklenia laminatu, od której aplikacja pokazuje ostrzeżenie. */
const LIMIT_C = 130;
const WARNING = ['UWAGA: T max powyżej', 'temperatury granicznej'];

const FACTS = [
  { name: 'miedz', label: 'Miedź po 3 s', value: '27 °C' },
  { name: 'laminat', label: 'Laminat po 3 s', value: 'ponad 130 °C' },
  { name: 'slonce', label: 'Powierzchnia Słońca', value: '5 500 °C' },
  { name: 'rekord', label: 'Nasz rekord po 1 s', value: 'ponad 60 000 °C' },
].map((fact, i) => ({ ...fact, y: 412 + 104 * i }));

/** Sekunda, w której nagranie rekordu dochodzi do ostatniej klatki. */
const RECORD_END_S = recordData.max_temperature_c.length / recordData.fps;

/**
 * Dwa nagrania okna: laminat z ustawieniami domyślnymi i rekord ze skrajnymi. Licznik i ostrzeżenie po prawej idą za
 * filmem, który właśnie widać, a wiersze listy wchodzą wtedy, gdy film dochodzi do ich temperatury.
 */
export default {
  id: 'laminat',
  title: TITLE,
  summary: 'laminat pod palnikiem i rekord temperatury',
  html: `${film(laminateFilm, { ...FRAME, fromStep: 1 })}${film(recordFilm, { ...FRAME, fromStep: 2 })}${layer()}${stage(
    heading(TITLE),
    ...FACTS.flatMap(({ name, label, value, y }) => [
      lettering(`opis-${name}`, label, { x: SIDE_X, y, size: 34, tone: 'k-dim' }),
      lettering(`liczba-${name}`, value, { x: SIDE_X, y: y + 48, size: 46 }),
    ]),
  )}`,
  notes: `
    <ul>
      <li>zmieniamy tylko materiał na laminat, reszta ustawień jest domyślna</li>
    </ul>
    <p>[klik] Trzy sekundy pod palnikiem.</p>
    <ul>
      <li>miedź: 27 stopni</li>
      <li>laminat: ponad 130 i zapala się ostrzeżenie, bo w tej temperaturze zaczyna mięknąć</li>
      <li>dlatego przy lutowaniu nie trzyma się lutownicy długo w jednym miejscu</li>
    </ul>
    <p>[klik] A co, jeśli naprawdę przesadzimy? Najcieńsza płytka, najmniejszy palnik i pełna moc.</p>
    <ul>
      <li>po jednej sekundzie ponad 60 tysięcy stopni, ponad dziesięć razy więcej niż na powierzchni Słońca</li>
      <li>nasz model nie wie, co to topnienie ani parowanie, więc wyświetla ostrzeżenie i spokojnie liczy dalej</li>
    </ul>`,
  animate(section) {
    const [yellow, red, line] = ['--accent', '--red', '--line'].map(token);
    const [laminateVideo, recordVideo] = section.querySelectorAll('video.film');
    const state = { show: 0, record: 0 };
    const writeFact = (tl, name, at) =>
      write(tl, [...glyphs(section, `opis-${name}`), ...glyphs(section, `liczba-${name}`)], { at, duration: 0.9 });

    paintLayer(section, (ctx) => {
      ctx.globalAlpha = state.show;
      strokeFrame(ctx, FRAME, { color: line });
      const [video, data] = state.record > 0 ? [recordVideo, recordData] : [laminateVideo, laminateData];
      const hottest = valueAt(video, data, 'max_temperature_c');
      const tooHot = hottest > LIMIT_C;
      drawText(ctx, `${grouped(hottest)} °C`, [SIDE_X, 225], { size: 84, color: tooHot ? red : yellow });
      if (tooHot) WARNING.forEach((text, i) => drawText(ctx, text, [SIDE_X, 283 + 40 * i], { size: 34, color: red }));
      const rule = [
        [SIDE_X - 180, 356],
        [SIDE_X + 180, 356],
      ];
      strokePath(ctx, rule, { color: line, width: 2 });
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { show: 1, duration: 0.6 }, 0.4);
      },
      (tl) => {
        const start = tl.duration();
        writeFact(tl, 'miedz', start);
        writeFact(tl, 'laminat', start + laminateData.marks_s[0]);
      },
      (tl) => {
        const start = tl.duration();
        appear(tl, recordVideo, { at: start, duration: 0.4 });
        tl.to(state, { record: 1, duration: 0.4 }, start);
        writeFact(tl, 'slonce', start + recordData.marks_s[0]);
        writeFact(tl, 'rekord', start + RECORD_END_S);
      },
    ];
  },
};
