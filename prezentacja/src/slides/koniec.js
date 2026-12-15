import { film } from '../components/film.js';
import { appear, glyphs, heading, lettering, stage, write } from '../components/ink.js';
import source from '../filmy/tytul.webm';

const TITLE = 'Podsumowanie';

/** Krycie filmu w tle, na tyle małe, żeby napisy na nim było widać z końca sali. */
const FILM_OPACITY = 0.25;

/** Film tytułowy w pętli, przyciemniony, a na nim zasada do zapamiętania i zaproszenie. Zostaje na ekranie w czasie pytań. */
export default {
  id: 'koniec',
  title: TITLE,
  summary: 'jedna zasada do zapamiętania i pytania',
  html: `${film(source, { loop: true, still: 5.2 })}${stage(
    heading(TITLE),
    lettering('zasada', 'Każdy punkt dąży do średniej swoich sąsiadów', { x: 800, y: 440, size: 68 }),
    lettering('zaproszenie', 'Kto chce pogrzać płytkę?', { x: 800, y: 590, size: 60, tone: 'k-accent' }),
  )}`,
  notes: `
    <ul>
      <li>każdy punkt płytki dąży do średniej swoich sąsiadów i z tego wychodzi prawie wszystko, co dzisiaj
      pokazaliśmy</li>
      <li>aplikacja jest włączona, po prezentacji można podejść i samemu coś przypalić</li>
      <li>dzięki za uwagę, chętnie odpowiemy na pytania</li>
    </ul>`,
  animate(section) {
    return [
      (tl) => {
        appear(tl, section.querySelector('video.film'), { at: 0.2, duration: 1.5, opacity: FILM_OPACITY });
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        write(tl, glyphs(section, 'zasada'), { at: 1.2, duration: 2.2 });
        write(tl, glyphs(section, 'zaproszenie'), { at: 3.4, duration: 1.4 });
      },
    ];
  },
};
