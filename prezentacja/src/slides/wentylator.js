import { film, valueAt } from '../components/film.js';
import { appear, formula, glyphs, heading, lettering, row, stage, write } from '../components/ink.js';
import balanceFilm from '../filmy/wentylator-bilans.webm';
import data from '../filmy/wentylator.json';
import windowFilm from '../filmy/wentylator.webm';
import { drawText, layer, paintLayer, strokeFrame, strokePath } from '../lib/canvas.js';
import { token } from '../lib/theme.js';
import { clock } from './timing.js';

const TITLE = 'Włączamy wentylator';
const FRAME = { x: 40, y: 150, w: 1120, h: 630 };

/** Środki dwóch kolumn po prawej: czas od włączenia wentylatora i temperatura. */
const COLUMNS = [1280, 1488];
const ROWS = [
  ['0', '176 °C'],
  ['1 minuta', '74 °C'],
  ['5 minut', '56 °C'],
].map((cells, i) => ({ name: `wiersz-${i}`, cells, mark: data.marks_s[i] }));

/**
 * Dalszy ciąg slajdu `bilans`: procesor ma 176 stopni i ktoś włącza wentylator. Oba filmy mają te same klatki, więc
 * h, zegar i temperatura po prawej idą za tym, który właśnie widać.
 */
export default {
  id: 'wentylator',
  title: TITLE,
  summary: 'gorący procesor i suwak chłodzenia',
  html: `${film(windowFilm, { ...FRAME, fromStep: 1 })}${film(balanceFilm, { ...FRAME, fromStep: 2 })}${layer()}${stage(
    heading(TITLE),
    formula('h', String.raw`\class{k-loss}{h} =`, { x: 1335, y: 240, size: 84 }),
    lettering('naglowek-czas', 'Czas od\nwłączenia\nwentylatora', { x: COLUMNS[0], y: 301, size: 32, tone: 'k-dim' }),
    lettering('naglowek-temperatura', 'Temperatura', { x: COLUMNS[1], y: 384, size: 32, tone: 'k-dim' }),
    ...ROWS.map(({ name, cells }, i) => row(name, cells, { xs: COLUMNS, y: 590 + 78 * i, size: 44 })),
  )}`,
  notes: `
    <ul>
      <li>wracamy do procesora, który Rafał zostawił na 176 stopniach</li>
    </ul>
    <p>[klik] Suwak chłodzenia z 10 na 60, czyli mniej więcej tak, jakby ktoś włączył wentylator.</p>
    <ul>
      <li>po minucie 74 stopnie</li>
      <li>po pięciu minutach 56</li>
    </ul>
    <p>[klik] Zaraz po włączeniu płytka oddaje prawie sześć razy więcej, niż dostaje, więc szybko stygnie.</p>
    <ul>
      <li>potem linie znowu się spotykają, tylko przy dużo niższej temperaturze</li>
      <li>można też zepsuć wentylator i zgadnąć, ile mamy czasu</li>
    </ul>`,
  animate(section) {
    const [white, yellow, teal, line] = ['--text', '--accent', '--teal', '--line'].map(token);
    const [windowVideo, balanceVideo] = section.querySelectorAll('video.film');
    const state = { show: 0, balance: 0 };
    paintLayer(section, (ctx) => {
      ctx.globalAlpha = state.show;
      strokeFrame(ctx, FRAME, { color: line });
      const now = (key) => valueAt(state.balance > 0 ? balanceVideo : windowVideo, data, key);
      drawText(ctx, String(now('heat_transfer')), [1425, 240], { size: 84, color: teal, align: 'left' });
      drawText(ctx, clock(Math.floor(now('time_s'))), [COLUMNS[0], 480], { size: 60, color: yellow });
      drawText(ctx, `${Math.round(now('max_temperature_c'))} °C`, [COLUMNS[1], 480], { size: 60, color: yellow });
      const rule = [
        [COLUMNS[0] - 90, 520],
        [COLUMNS[1] + 90, 520],
      ];
      strokePath(ctx, rule, { color: line, width: 2 });
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { show: 1, duration: 0.6 }, 0.4);
        write(tl, glyphs(section, 'h'), { at: 0.6, duration: 0.6 });
        write(tl, [...glyphs(section, 'naglowek-czas'), ...glyphs(section, 'naglowek-temperatura')], {
          at: 0.8,
          duration: 1,
        });
      },
      (tl) => {
        const start = tl.duration();
        ROWS.forEach(({ name, mark }) => write(tl, glyphs(section, name), { at: start + mark, duration: 0.8 }));
      },
      (tl) => {
        appear(tl, balanceVideo, { duration: 0.5 });
        tl.to(state, { balance: 1, duration: 0.5 }, '<');
      },
    ];
  },
};
