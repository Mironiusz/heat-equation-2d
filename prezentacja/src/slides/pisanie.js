import { film } from '../components/film.js';
import { glyphs, heading, lettering, row, stage, write } from '../components/ink.js';
import source from '../filmy/pisanie.webm';
import { layer, paintLayer, strokeFrame } from '../lib/canvas.js';
import { token } from '../lib/theme.js';

const TITLE = 'Po stali da się pisać, po miedzi nie';
const FRAME = { x: 60, y: 220, w: 1480, h: 360 };
const [PLATE_WIDTH, GAP] = [720, 40];
const PLATES = [0, 1].map((i) => ({ ...FRAME, x: FRAME.x + i * (PLATE_WIDTH + GAP), w: PLATE_WIDTH }));
const [STEEL_X, COPPER_X] = PLATES.map(({ x }) => x + PLATE_WIDTH / 2);

/** Kolumny tabeli: temperatury stoją pod swoimi płytkami, a opis wiersza między nimi. */
const COLUMNS = [STEEL_X, 800, COPPER_X];

/** Ten sam napis na dwóch płytkach w jednej skali kolorów. Tabela dotyczy osobnego pomiaru na prostej kresce. */
export default {
  id: 'pisanie',
  title: TITLE,
  summary: 'ten sam napis palnikiem na stali i na miedzi',
  html: `${film(source, { ...FRAME, fromStep: 1 })}${layer()}${stage(
    heading(TITLE),
    row('nazwy', ['Stal nierdzewna', 'Miedź'], { xs: [STEEL_X, COPPER_X], y: 195, size: 46 }),
    lettering('pomiar', 'Jedna prosta kreska, 12 cm', { x: 800, y: 660, size: 36, tone: 'k-dim' }),
    row('wiersz-0', ['37 °C', 'Kreska po 3 s', '24 °C'], { xs: COLUMNS, y: 745, size: 54 }),
    row('wiersz-1', ['30 °C', 'Kreska po 10 s', '22 °C'], { xs: COLUMNS, y: 830, size: 54 }),
  )}`,
  notes: `
    <ul>
      <li>palnik chodzi za kursorem, więc da się nim coś napisać</li>
      <li>film z początku prezentacji powstał tak samo, tylko że palnikiem ruszał skrypt</li>
    </ul>
    <p>[klik] Po lewej stal nierdzewna, a po prawej miedź. Palnik i napis są takie same.</p>
    <ul>
      <li>na stali napis zostaje na kilkanaście sekund i powoli się rozmywa, tak jak zdjęcie u Rafała</li>
      <li>na miedzi pierwszej litery prawie nie widać, zanim skończymy ostatnią</li>
    </ul>
    <p>[klik] Sprawdziliśmy to na jednej prostej kresce.</p>
    <ul>
      <li>po trzech sekundach stal ma jeszcze 37 stopni, a miedź już tylko 24</li>
      <li>do rysowania polecam stal i cienką płytkę</li>
    </ul>`,
  animate(section) {
    const line = token('--line');
    const state = { show: 0 };
    paintLayer(section, (ctx) =>
      PLATES.forEach((plate) => strokeFrame(ctx, plate, { color: line, alpha: state.show })),
    );
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { show: 1, duration: 0.6 }, 0.6);
        write(tl, glyphs(section, 'nazwy'), { at: 0.8 });
      },
      () => {},
      (tl) => {
        write(tl, glyphs(section, 'pomiar'), { duration: 0.9 });
        write(tl, glyphs(section, 'wiersz-0'), { at: '<0.5', duration: 1 });
        write(tl, glyphs(section, 'wiersz-1'), { at: '<0.5', duration: 1 });
      },
    ];
  },
};
