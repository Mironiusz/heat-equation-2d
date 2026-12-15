import { film } from '../../components/film.js';
import { glyphs, lettering, stage, write } from '../../components/ink.js';
import source from '../../filmy/przyklad-solver.webm';

/** Przykład: film na cały slajd, który rusza sam, a na nim napisy pisane piórem. */
export default {
  id: 'przyklad-film-w-tle',
  summary: 'film w tle i napis pisany piórem',
  html: `${film(source, { still: 5.2 })}${stage(
    lettering('tytul', 'Napis {k-accent:pisany piórem}', { x: 800, y: 690, size: 92 }),
    lettering('podpis', 'pod spodem film policzony solverem heat2d', { x: 800, y: 780, size: 44, tone: 'k-dim' }),
  )}`,
  notes: '<p>Notatki prezentera: widać je pod klawiszem S, razem z czasem slajdu i zapowiedzią następnego.</p>',
  animate(section) {
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 1, duration: 2 });
        write(tl, glyphs(section, 'podpis'), { at: 2.6, duration: 1.6 });
      },
    ];
  },
};
