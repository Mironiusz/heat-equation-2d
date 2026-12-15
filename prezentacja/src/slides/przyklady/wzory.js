import { appear, dim, formula, glyphs, ink, lettering, morph, stage, trace, write } from '../../components/ink.js';

const PLACE = { x: 800, y: 420, size: 110 };

/** Przykład: wzór pisany piórem, zamiana wzoru we wzór, ramka na fragmencie i wygaszanie. */
export default {
  id: 'przyklad-wzory',
  summary: 'pisanie wzorów i zamiana jednego w drugi',
  html: stage(
    lettering('tytul', 'Wzór można napisać, zamienić i obrysować', { x: 800, y: 110, size: 52 }),
    formula(
      'suma',
      String.raw`\class{k-accent}{\frac{\partial u}{\partial t}} = \alpha \, \big( \class{k-space}{\frac{\partial^2 u}{\partial x^2}} + \class{k-loss}{\frac{\partial^2 u}{\partial y^2}} \big)`,
      PLACE,
    ),
    formula('nabla', String.raw`\class{k-accent}{\frac{\partial u}{\partial t}} = \alpha \, \class{k-laplace}{\nabla^2 u}`, { ...PLACE, frame: 'k-laplace' }),
    lettering('opis', 'Wspólne znaki jadą na nowe miejsca, reszta gaśnie', { x: 800, y: 730, size: 44, tone: 'k-dim' }),
  ),
  notes: `
    <p>Wzór pisze się sam po wejściu na slajd.</p>
    <p>[klik] Wzór "suma" zamienia się we wzór "nabla".</p>
    <p>[klik] Ramka obrysowuje laplasjan, a tytuł przygasa.</p>`,
  animate(section) {
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        write(tl, glyphs(section, 'suma'), { at: 1.2, duration: 2.2 });
      },
      (tl) => {
        morph(tl, section, 'suma', 'nabla');
        appear(tl, ink(section, 'opis'), { at: '<0.6' });
      },
      (tl) => {
        trace(tl, ink(section, 'nabla-ramka'));
        dim(tl, ink(section, 'tytul'), { at: '<', opacity: 0.4 });
      },
    ];
  },
};
