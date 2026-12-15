/**
 * Warstwa canvas slajdu i podstawowe kształty. Współrzędne są zawsze w pikselach slajdu 1600 x 900.
 */

import { isSlideVisible } from './visibility.js';

export const WIDTH = 1600;
export const HEIGHT = 900;

/** Gęstość canvasu względem slajdu, żeby obraz był ostry na ekranie 4K. */
const DENSITY = 2;

/** Po tylu sekundach poza ekranem canvas oddaje pamięć. Wcześniej nie, bo slajd jeszcze wygasa. */
const RELEASE_AFTER_S = 1.5;

let motionHeld = false;

/** Zatrzymuje powolny ruch rysunków na sekundzie zero, żeby dwa zrzuty tego samego kroku były identyczne. */
export function holdMotion() {
  motionHeld = true;
}

/** Canvas na cały slajd, pod warstwą wzorów. */
export function layer() {
  return '<canvas class="layer" width="0" height="0"></canvas>';
}

/**
 * Maluje canvas slajdu w każdej klatce, gdy slajd jest na ekranie. `draw(ctx, seconds)` dostaje czysty canvas
 * i czas od startu strony do powolnego ruchu, który nie zależy od kliknięć (np. obrót kamery). Stan zależny
 * od kroku trzyma obiekt animowany przez oś czasu slajdu, a `draw` tylko go czyta.
 */
export function paintLayer(section, draw) {
  const canvas = section.querySelector('canvas.layer');
  const ctx = canvas.getContext('2d');
  let lastSeen = 0;
  const tick = (now) => {
    const seconds = now / 1000;
    if (isSlideVisible(section)) {
      lastSeen = seconds;
      if (!canvas.width) Object.assign(canvas, { width: WIDTH * DENSITY, height: HEIGHT * DENSITY });
      ctx.setTransform(DENSITY, 0, 0, DENSITY, 0, 0);
      ctx.clearRect(0, 0, WIDTH, HEIGHT);
      ctx.globalAlpha = 1;
      draw(ctx, motionHeld ? 0 : seconds);
    } else if (canvas.width && seconds - lastSeen > RELEASE_AFTER_S) canvas.width = canvas.height = 0;
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

/** Łamana przez punkty `[x, y]`. */
export function strokePath(ctx, points, { color, width = 4, dash = [], alpha = 1 }) {
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.lineJoin = ctx.lineCap = 'round';
  ctx.setLineDash(dash);
  ctx.beginPath();
  points.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  ctx.stroke();
  ctx.restore();
}

/** Ramka prostokąta `{ x, y, w, h }`, np. brzeg płytki albo nagranego okna. */
export function strokeFrame(ctx, { x, y, w, h }, { color, width = 3, alpha = 1 }) {
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.strokeRect(x, y, w, h);
  ctx.restore();
}

/** Punkt z delikatną poświatą w tym samym kolorze. */
export function drawDot(ctx, [x, y], { color, radius = 9, glow = 3, alpha = 1 }) {
  ctx.save();
  ctx.globalAlpha *= alpha;
  if (glow) {
    const halo = ctx.createRadialGradient(x, y, 0, x, y, radius * glow);
    halo.addColorStop(0, `color-mix(in srgb, ${color} 45%, transparent)`);
    halo.addColorStop(1, `color-mix(in srgb, ${color} 0%, transparent)`);
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(x, y, radius * glow, 0, 2 * Math.PI);
    ctx.fill();
  }
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, 2 * Math.PI);
  ctx.fill();
  ctx.restore();
}

/** Strzałka z grotem, który maleje razem ze strzałką. Krótszej niż 8 px nie widać. */
export function drawArrow(ctx, [x1, y1], [x2, y2], { color, width = 5, alpha = 1 }) {
  const length = Math.hypot(x2 - x1, y2 - y1);
  if (length < 8) return;
  const head = Math.min(width * 4.2, length * 0.6);
  const [ux, uy] = [(x2 - x1) / length, (y2 - y1) / length];
  const base = [x2 - ux * head, y2 - uy * head];
  const half = head * 0.42;
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.strokeStyle = ctx.fillStyle = color;
  ctx.lineWidth = Math.min(width, length * 0.3);
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(...base);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(x2, y2);
  ctx.lineTo(base[0] - uy * half, base[1] + ux * half);
  ctx.lineTo(base[0] + uy * half, base[1] - ux * half);
  ctx.fill();
  ctx.restore();
}

/** Siatka współrzędnych w tle, jak płaszczyzna liczbowa: linie co `step` px w prostokącie `x, y, w, h`. */
export function drawGrid(ctx, { x = 0, y = 0, w = WIDTH, h = HEIGHT, step = 80, color, alpha = 0.25 }) {
  for (let gx = x; gx <= x + w + 0.5; gx += step)
    strokePath(
      ctx,
      [
        [gx, y],
        [gx, y + h],
      ],
      { color, width: 1, alpha },
    );
  for (let gy = y; gy <= y + h + 0.5; gy += step)
    strokePath(
      ctx,
      [
        [x, gy],
        [x + w, gy],
      ],
      { color, width: 1, alpha },
    );
}

/** Napis na canvasie fontem prezentacji, do liczb, które zmieniają się w każdej klatce. `align` to left, center albo right. */
export function drawText(ctx, text, [x, y], { size = 44, color, align = 'center', alpha = 1 }) {
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.font = `500 ${size}px "CMU Serif"`;
  ctx.fillStyle = color;
  ctx.textAlign = align;
  ctx.fillText(text, x, y);
  ctx.restore();
}

/** Osie wykresu o początku w `[x, y]`: pozioma długości `w` i pionowa wysokości `h`, obie z grotem. */
export function drawAxes(ctx, [x, y], { w, h, color, alpha = 1 }) {
  drawArrow(ctx, [x - 12, y], [x + w, y], { color, width: 3, alpha });
  drawArrow(ctx, [x, y + 12], [x, y - h], { color, width: 3, alpha });
}
