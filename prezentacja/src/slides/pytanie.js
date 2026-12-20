import { film } from '../components/film.js';
import { glyphs, heading, lettering, stage, write } from '../components/ink.js';
import source from '../filmy/pytanie.webm';
import { layer, paintLayer } from '../lib/canvas.js';
import { token } from '../lib/theme.js';

const TITLE = 'Co się stanie z gorącymi plamami na blasze';
const FRAME = { x: 80, y: 150, w: 1440, h: 640 };

// Tyle pikseli od lewej zajmuje na filmie mapa ciepła, a dalej stoi powierzchnia 3D.
const MAP_WIDTH = 860;
const SURFACE = { x: FRAME.x + MAP_WIDTH, w: FRAME.w - MAP_WIDTH };

export default {
  id: 'pytanie',
  title: TITLE,
  summary: 'trzy gorące plamy na blasze, temperatura jako wysokość',
  html: `${film(source, { ...FRAME, fromStep: 2 })}${layer()}${stage(
    heading(TITLE),
    lettering('wysokosc', 'Wysokość to temperatura', { x: SURFACE.x + SURFACE.w / 2, y: 840, size: 44 }),
  )}`,
  notes: `
    <ul>
      <li>to jest zimna blacha podgrzana palnikiem w trzech miejscach</li>
    </ul>
    <p>[klik] Obok ta sama blacha, tylko że temperatura jest wysokością</p>
    <p>[klik] Gasimy palnik. Ciepło się rozchodzi i temperatura się wyrównuje. Wąskie górki znikają dużo szybciej niż
    szerokie.</p>
    <ul>
      <li>jak to dokładnie policzyć, czyli wiedzieć, jaka będzie temperatura w każdym punkcie po sekundzie albo po
      minucie?</li>
      <li>Właśnie do tego służy równanie ciepła.</li>
    </ul>`,
  animate(section) {
    const background = token('--bg');
    const state = { cover: 1 };
    // Mapa i powierzchnia są na jednym filmie, więc powierzchnię do pierwszego kliku zasłania prostokąt w kolorze tła.
    paintLayer(section, (ctx) => {
      ctx.globalAlpha = state.cover;
      ctx.fillStyle = background;
      ctx.fillRect(SURFACE.x, FRAME.y, SURFACE.w, FRAME.h);
    });
    return [
      (tl) => write(tl, glyphs(section, 'tytul'), { at: 0.3 }),
      (tl) => {
        tl.to(state, { cover: 0, duration: 1 });
        write(tl, glyphs(section, 'wysokosc'), { at: '<0.4' });
      },
      () => {},
    ];
  },
};
