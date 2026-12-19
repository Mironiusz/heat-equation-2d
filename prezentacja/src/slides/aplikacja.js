import { film } from '../components/film.js';
import { glyphs, heading, row, stage, write } from '../components/ink.js';
import source from '../filmy/aplikacja.webm';
import { layer, paintLayer, strokeFrame } from '../lib/canvas.js';
import { token } from '../lib/theme.js';

const TITLE = 'Płytka, którą można grzać myszą';
const FRAME = { x: 184, y: 118, w: 1232, h: 693 };

/** Całe okno aplikacji. Na filmie mysz grzeje płytkę po ósemce, a w połowie ktoś zmienia materiał. */
export default {
  id: 'aplikacja',
  title: TITLE,
  summary: 'całe okno aplikacji i grzanie płytki myszą',
  html: `${film(source, { ...FRAME, fromStep: 1 })}${layer()}${stage(
    heading(TITLE),
    row('technologie', ['Python, NumPy i SciPy', 'Okno: PySide6 i pyqtgraph'], {
      xs: [510, 1090],
      y: 866,
      size: 36,
      tone: 'k-dim',
    }),
  )}`,
  notes: `
    <ul>
      <li>nagrania, które pokazywał Rafał, są z naszej aplikacji, a tak wygląda całe okno</li>
    </ul>
    <p>[klik] Po lewej ustawienia, u góry mapa ciepła i powierzchnia 3D, a na dole wykres temperatury i bilans mocy.</p>
    <ul>
      <li>kursor działa jak palnik: trzymamy przycisk myszy i płytka się grzeje</li>
      <li>prawie wszystko można zmieniać w trakcie: materiał, grubość płytki, moc palnika, temperaturę powietrza</li>
      <li>całość w Pythonie: liczą NumPy i SciPy, a okno jest w PySide6</li>
      <li>teraz trzy rzeczy, które warto wypróbować</li>
    </ul>`,
  animate(section) {
    const line = token('--line');
    const state = { show: 0 };
    paintLayer(section, (ctx) => strokeFrame(ctx, FRAME, { color: line, alpha: state.show }));
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { show: 1, duration: 0.6 }, 0.4);
        write(tl, glyphs(section, 'technologie'), { at: 0.9 });
      },
      () => {},
    ];
  },
};
