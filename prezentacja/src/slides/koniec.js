import { film } from '../components/film.js';
import { appear, glyphs, heading, lettering, stage, write } from '../components/ink.js';
import source from '../filmy/tytul.webm';

const TITLE = 'Podsumowanie';
const RULE = 'Każdy punkt dąży do średniej swoich sąsiadów\ni można to wyliczyć.';

// Na tyle małe, żeby napisy na filmie było widać z końca sali.
const FILM_OPACITY = 0.25;

export default {
  id: 'koniec',
  title: TITLE,
  summary: 'jedna zasada do zapamiętania i pytania',
  html: `${film(source, { loop: true, still: 5.2 })}${stage(
    heading(TITLE),
    lettering('zasada', RULE, { x: 800, y: 450, size: 68 }),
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
        write(tl, glyphs(section, 'zasada'), { at: 1.2, duration: 3 });
      },
    ];
  },
};
