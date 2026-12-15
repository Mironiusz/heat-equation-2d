import { film } from '../../components/film.js';
import { glyphs, lettering, stage, write } from '../../components/ink.js';
import { drawText, layer, paintLayer, strokePath } from '../../lib/canvas.js';
import { decimal } from '../../lib/number.js';
import { token } from '../../lib/theme.js';
import data from '../../filmy/przyklad-aplikacja.json';
import source from '../../filmy/przyklad-aplikacja.webm';

const FRAME = { x: 60, y: 150, w: 1120, h: 630 };
const CHART = { x: 1240, y: 600, w: 300, h: 260 };
const [COLDEST, HOTTEST] = [20, 120];

/** Przykład: nagranie okna aplikacji, które rusza na kliknięcie, i wykres z danych, zgrany z sekundą filmu. */
export default {
  id: 'przyklad-film-na-klik',
  summary: 'nagranie aplikacji na kliknięcie i dane zgrane z filmem',
  html: `${film(source, { ...FRAME, fromStep: 1, still: 5 })}${layer()}${stage(
    lettering('tytul', 'Nagranie aplikacji i {k-power:dane zgrane z filmem}', { x: 800, y: 90, size: 52 }),
    lettering('opis', 'najwyższa\ntemperatura', { x: 1390, y: 210, size: 38, tone: 'k-dim' }),
  )}`,
  notes: `
    <p>Na początku widać pierwszą klatkę filmu.</p>
    <p>[klik] Film rusza, a liczba i wykres po prawej idą za nim, bo czytają jego bieżącą sekundę.</p>`,
  animate(section) {
    const [white, gold, line] = ['--text', '--gold', '--line'].map(token);
    const video = section.querySelector('video.film');
    const state = { border: 0, chart: 0 };
    const heights = data.max_temperature_c.map((t) => (t - COLDEST) / (HOTTEST - COLDEST));
    paintLayer(section, (ctx) => {
      ctx.strokeStyle = line;
      ctx.lineWidth = 3;
      ctx.globalAlpha = state.border;
      ctx.strokeRect(FRAME.x, FRAME.y, FRAME.w, FRAME.h);
      const now = Math.min(heights.length - 1, Math.floor(video.currentTime * data.fps));
      ctx.globalAlpha = state.chart;
      drawText(ctx, `${decimal(data.max_temperature_c[now])} °C`, [1390, 330], { size: 60, color: white });
      const axis = [
        [CHART.x, CHART.y],
        [CHART.x + CHART.w, CHART.y],
      ];
      strokePath(ctx, axis, { color: line, width: 2 });
      const points = heights.slice(0, now + 1).map((h, i) => [CHART.x + (CHART.w * i) / (heights.length - 1), CHART.y - CHART.h * h]);
      strokePath(ctx, points, { color: gold, width: 5 });
    });
    return [
      (tl) => {
        write(tl, glyphs(section, 'tytul'), { at: 0.3 });
        tl.to(state, { border: 1, duration: 0.6 }, 0.4);
      },
      (tl) => {
        tl.to(state, { chart: 1, duration: 0.6 });
        write(tl, glyphs(section, 'opis'), { at: '<', duration: 0.9 });
      },
    ];
  },
};
