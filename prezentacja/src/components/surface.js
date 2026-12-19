/**
 * Pole temperatury jako powierzchnia 3D: wysokość i kolor to temperatura (D-008).
 *
 * Powierzchnię liczy karta graficzna na jednym wspólnym canvasie WebGL, a gotowy obraz trafia na canvas slajdu.
 * Dzięki temu strzałki, punkty i inne rysunki 2D leżą na tej samej warstwie i używają tego samego rzutu
 * (`createProjection`), a slajd nie musi wiedzieć o WebGL.
 */

import { HEIGHT, WIDTH } from '../lib/canvas.js';
import { diverging, inferno } from '../lib/colormap.js';

const DENSITY = 2;
const PALETTE_SIZE = 256;

/** Największy bok siatki: numery węzłów trójkątów mają 16 bitów, czyli najwyżej 256 x 256 węzłów. */
const MAX_NODES = 256;

const VERTEX = `#version 300 es
  in vec2 place;
  in vec3 shape;
  uniform vec2 center, slide;
  uniform float size, lift, yaw, pitch;
  out vec2 spot;
  out float heat;
  out vec3 normal;
  void main() {
    float across = place.x * cos(yaw) - place.y * sin(yaw);
    float depth = place.x * sin(yaw) + place.y * cos(yaw);
    vec2 at = center + vec2(size * across, size * depth * sin(pitch) - lift * shape.x * cos(pitch));
    float closeness = depth * cos(pitch) + shape.x * lift / size * sin(pitch);
    gl_Position = vec4(at.x / slide.x * 2.0 - 1.0, 1.0 - at.y / slide.y * 2.0, -closeness * 0.4, 1.0);
    spot = place + 0.5;
    heat = shape.x;
    normal = vec3(-shape.yz * lift / size, 1.0);
  }`;

const FRAGMENT = `#version 300 es
  precision highp float;
  in vec2 spot;
  in float heat;
  in vec3 normal;
  uniform sampler2D palette;
  uniform vec2 range;
  uniform float mesh, meshLines, shade;
  out vec4 color;
  void main() {
    float level = clamp((heat - range.x) / (range.y - range.x), 0.0, 1.0);
    vec3 base = texture(palette, vec2((level * 255.0 + 0.5) / 256.0, 0.5)).rgb + 0.055;
    float light = dot(normalize(normal), normalize(vec3(-0.5, 0.35, 0.9)));
    base *= mix(1.0, 0.62 + 0.5 * light, shade);
    vec2 cell = spot * meshLines;
    vec2 far = abs(fract(cell - 0.5) - 0.5) / fwidth(cell);
    float line = 1.0 - min(min(far.x, far.y) / 1.4, 1.0);
    color = vec4(mix(base, vec3(1.0), line * mesh), 1.0);
  }`;

let renderer = null;

function compile(gl, type, source) {
  const shader = gl.createShader(type);
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS))
    throw new Error(`Błąd shadera powierzchni: ${gl.getShaderInfoLog(shader)}`);
  return shader;
}

function createPalette(gl, color, toValue) {
  const pixels = new Uint8Array(PALETTE_SIZE * 4);
  for (let i = 0; i < PALETTE_SIZE; i++) pixels.set([...color(toValue(i / (PALETTE_SIZE - 1))), 255], 4 * i);
  const texture = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, texture);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, PALETTE_SIZE, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
  for (const [name, value] of [
    [gl.TEXTURE_MIN_FILTER, gl.LINEAR],
    [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
    [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],
    [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
  ])
    gl.texParameteri(gl.TEXTURE_2D, name, value);
  return texture;
}

/** Zakłada wspólny canvas WebGL z programem i paletami. Wywoływana przy pierwszym rysowaniu powierzchni. */
function createRenderer() {
  const canvas = Object.assign(document.createElement('canvas'), { width: WIDTH * DENSITY, height: HEIGHT * DENSITY });
  const gl = canvas.getContext('webgl2', { antialias: true, premultipliedAlpha: true });
  if (!gl) throw new Error('Przeglądarka nie obsługuje WebGL 2, a powierzchnie 3D go potrzebują.');
  const program = gl.createProgram();
  gl.attachShader(program, compile(gl, gl.VERTEX_SHADER, VERTEX));
  gl.attachShader(program, compile(gl, gl.FRAGMENT_SHADER, FRAGMENT));
  gl.linkProgram(program);
  gl.useProgram(program);
  gl.enable(gl.DEPTH_TEST);
  const palettes = {
    inferno: createPalette(gl, inferno, (v) => v),
    diverging: createPalette(gl, diverging, (v) => 2 * v - 1),
  };
  return {
    canvas,
    gl,
    palettes,
    meshes: new Map(),
    shape: gl.createBuffer(),
    at: (name) => gl.getUniformLocation(program, name),
    place: gl.getAttribLocation(program, 'place'),
    shapeAt: gl.getAttribLocation(program, 'shape'),
  };
}

/** Stałe bufory siatki `n x n`: położenia węzłów i trójkąty. */
function gridMesh({ gl, meshes }, n) {
  if (meshes.has(n)) return meshes.get(n);
  if (n > MAX_NODES) throw new Error(`Powierzchnia ma ${n} węzłów na bok, a może mieć najwyżej ${MAX_NODES}`);
  const places = new Float32Array(n * n * 2);
  const triangles = new Uint16Array((n - 1) * (n - 1) * 6);
  for (let k = 0; k < n * n; k++) places.set([(k % n) / (n - 1) - 0.5, Math.floor(k / n) / (n - 1) - 0.5], 2 * k);
  for (let i = 0, t = 0; i < n - 1; i++)
    for (let j = 0; j < n - 1; j++, t += 6)
      triangles.set(
        [0, 1, n, n, 1, n + 1].map((d) => i * n + j + d),
        t,
      );
  const mesh = { places: gl.createBuffer(), triangles: gl.createBuffer(), count: triangles.length };
  gl.bindBuffer(gl.ARRAY_BUFFER, mesh.places);
  gl.bufferData(gl.ARRAY_BUFFER, places, gl.STATIC_DRAW);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.triangles);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, triangles, gl.STATIC_DRAW);
  meshes.set(n, mesh);
  return mesh;
}

/** Dla każdego węzła wysokość i nachylenie w obu kierunkach, potrzebne do cieniowania. */
function shapeOf(field, n) {
  const shape = new Float32Array(n * n * 3);
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      const k = i * n + j;
      const [left, right, up, down] = [j ? k - 1 : k, j < n - 1 ? k + 1 : k, i ? k - n : k, i < n - 1 ? k + n : k];
      shape.set(
        [
          field[k],
          ((field[right] - field[left]) * (n - 1)) / (right - left),
          ((field[down] - field[up]) * (n - 1)) / ((down - up) / n),
        ],
        3 * k,
      );
    }
  }
  return shape;
}

/**
 * Rzut punktu płytki na slajd. `x`, `y` to położenie na płytce od -0,5 do 0,5, a `z` to wysokość.
 * `yaw` obraca płytkę wokół pionu, `pitch` to kąt patrzenia z góry (pi/2 to widok prosto z góry), `size` to bok
 * płytki w px, a `lift` to wysokość w px dla `z = 1`.
 */
export function createProjection({ cx, cy, size, lift, yaw, pitch }) {
  const [cosYaw, sinYaw, cosPitch, sinPitch] = [Math.cos(yaw), Math.sin(yaw), Math.cos(pitch), Math.sin(pitch)];
  return (x, y, z = 0) => [
    cx + size * (x * cosYaw - y * sinYaw),
    cy + size * (x * sinYaw + y * cosYaw) * sinPitch - lift * z * cosPitch,
  ];
}

/**
 * Rysuje pole `n x n` jako powierzchnię i zwraca jej rzut. `view` to parametry `createProjection`, `low` i `high`
 * to granice skali kolorów, `mesh` to jasność linii siatki, `meshLines` to liczba oczek tej siatki, a `shade`
 * to siła cieniowania (0 daje czyste kolory mapy ciepła).
 */
export function drawSurface(
  ctx,
  field,
  n,
  view,
  { low = 0, high = 1, palette = 'inferno', alpha = 1, mesh = 0.2, meshLines = 14, shade = 1 } = {},
) {
  renderer ??= createRenderer();
  const { canvas, gl, palettes, shape, at, place, shapeAt } = renderer;
  const grid = gridMesh(renderer, n);
  gl.viewport(0, 0, canvas.width, canvas.height);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.bindBuffer(gl.ARRAY_BUFFER, grid.places);
  gl.enableVertexAttribArray(place);
  gl.vertexAttribPointer(place, 2, gl.FLOAT, false, 0, 0);
  gl.bindBuffer(gl.ARRAY_BUFFER, shape);
  gl.bufferData(gl.ARRAY_BUFFER, shapeOf(field, n), gl.DYNAMIC_DRAW);
  gl.enableVertexAttribArray(shapeAt);
  gl.vertexAttribPointer(shapeAt, 3, gl.FLOAT, false, 0, 0);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, grid.triangles);
  gl.bindTexture(gl.TEXTURE_2D, palettes[palette]);
  gl.uniform2f(at('center'), view.cx, view.cy);
  gl.uniform2f(at('slide'), WIDTH, HEIGHT);
  gl.uniform2f(at('range'), low, high);
  for (const [name, value] of Object.entries({
    size: view.size,
    lift: view.lift,
    yaw: view.yaw,
    pitch: view.pitch,
    mesh,
    meshLines,
    shade,
  }))
    gl.uniform1f(at(name), value);
  gl.drawElements(gl.TRIANGLES, grid.count, gl.UNSIGNED_SHORT, 0);
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.drawImage(canvas, 0, 0, WIDTH, HEIGHT);
  ctx.restore();
  return createProjection(view);
}
