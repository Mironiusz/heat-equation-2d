# Jak pisać slajdy i filmy

Stan dokumentu: 2026-12-15

Najszybsza droga do nowego slajdu to skopiowanie najbliższego przykładu z `src/slides/przyklady/`.

| Przykład          | Pokazuje                                                      |
| ----------------- | ------------------------------------------------------------- |
| `film-w-tle.js`   | film na cały slajd, który rusza sam, i napisy na nim          |
| `wzory.js`        | pisanie wzoru, zamiana wzoru we wzór, ramka, wygaszanie       |
| `wykres.js`       | osie, krzywa, punkt, strzałka i liczba na żywo                |
| `powierzchnia.js` | mapa ciepła i powierzchnia 3D z pola liczonego w przeglądarce |
| `film-na-klik.js` | film startujący na kliknięcie i wykres zgrany z jego sekundą  |

## Nowy slajd

1. Plik w `src/slides/`, który eksportuje obiekt slajdu.
2. Import i miejsce w kolejności w `src/slides/index.js`.
3. Czas w sekundach w `src/slides/timing.js`, pod `id` slajdu.

```js
export default {
  id: 'moj-slajd',
  summary: 'jedno zdanie, które notatki poprzedniego slajdu pokażą po słowie Dalej',
  html: stage(formula('wzor', String.raw`E = mc^2`, { x: 800, y: 450, size: 120 })),
  notes: '<p>Tekst dla prelegenta.</p><p>[klik] Co się dzieje po kliknięciu.</p>',
  animate(section) {
    return [(tl) => write(tl, glyphs(section, 'wzor')), (tl) => dim(tl, ink(section, 'wzor'), { opacity: 0.3 })];
  },
};
```

Wszystkie pola są wymagane. `animate` zwraca listę funkcji: pierwsza to intro, które gra samo po wejściu na slajd, a każda następna to jedno kliknięcie. Każda dopisuje animacje na koniec wspólnej osi czasu GSAP `tl`. W notatkach musi być dokładnie tyle znaczników `[klik]`, ile jest kliknięć.

## Współrzędne i warstwy

Slajd ma zawsze 1600 x 900 px, niezależnie od ekranu, a wszystkie współrzędne są w tych pikselach. Warstwy od dołu to film, canvas i wzory z napisami, więc w `html` podajemy je w tej kolejności: `film(...)`, `layer()`, `stage(...)`. Na slajdzie może być jeden canvas `layer()`.

Prawy dolny róg należy do numeru slajdu. Najmniejszy napis ma 30 px.

## Wzory i napisy (`components/ink.js`)

| Funkcja                                                    | Działanie                                                                 |
| ---------------------------------------------------------- | ------------------------------------------------------------------------- |
| `stage(...części)`                                         | warstwa SVG, do której wkładamy wzory i napisy                            |
| `formula(nazwa, tex, { x, y, size, anchor, tone, frame })` | wzór LaTeX, `y` to linia bazowa, `anchor` to `start`, `middle` albo `end` |
| `lettering(nazwa, tekst, { ... })`                         | napis, `\n` łamie wiersz, a `{k-heat:gorąco}` koloruje fragment           |
| `glyphs(section, nazwa, kolor)`                            | znaki wzoru albo napisu do `write`, opcjonalnie tylko w jednym kolorze    |
| `ink(section, nazwa)`                                      | cały wzór albo napis jako jeden element, do `appear`, `dim` i `trace`     |
| `write(tl, znaki, { at, duration })`                       | pisanie piórem, znak po znaku                                             |
| `morph(tl, section, z, na)`                                | zamiana wzoru we wzór: wspólne znaki jadą na nowe miejsca                 |
| `appear`, `dim`                                            | rozjaśnienie i wygaszenie                                                 |
| `trace(tl, ink(section, 'nazwa-ramka'))`                   | obrysowanie ramki, którą zakłada opcja `frame`                            |

- Fragment wzoru koloruje się przez `\class{k-space}{...}`. Opcja `frame` przyjmuje tę samą klasę i otacza ramką wszystko, co w niej stoi. Klasa bez koloru w motywie, np. `k-laplace`, tylko nazywa fragment.
- `morph` paruje znaki o tym samym kształcie i tej samej klasie, więc ta sama wielkość musi mieć w obu wzorach ten sam kolor.
- Nawiasy rosną przez `\big`, `\Big` i podobne. `\left` i `\right` nie działają przy wysokich nawiasach, a silnik zgłasza wtedy błąd.
- Parametr `at` to miejsce na osi czasu GSAP: sekunda w intro albo pozycja względna, np. `'<0.5'`, czyli pół sekundy po początku poprzedniej animacji.

## Rysunki na canvasie (`lib/canvas.js`)

`paintLayer(section, (ctx, seconds) => ...)` woła funkcję rysującą w każdej klatce, gdy slajd jest na ekranie. Obowiązuje jedna zasada: oś czasu zmienia tylko liczby w obiekcie `state`, a funkcja rysująca tylko je czyta. Dzięki temu krok wstecz, skok do slajdu, zrzuty i PDF działają same. `seconds` służy wyłącznie do ruchu bez znaczenia dla treści, np. kołysania kamery.

Gotowe kształty: `strokePath`, `drawDot`, `drawArrow`, `drawGrid`, `drawAxes`, `drawText`. Kolory bierzemy przez `token('--blue')` z `lib/theme.js`, a liczby formatujemy przez `decimal` i `grouped` z `lib/number.js`.

## Pola temperatury

- `createPlate(n)` i `createRod(n)` z `lib/modes.js` liczą płytkę i pręt w przeglądarce. `decompose` daje współczynniki drgań, a `compose(współczynniki, wzmocnienie)` pole w dowolnej chwili. Wzory na wzmocnienie dla rozwiązania dokładnego, Eulera i Cranka-Nicolsona są w docstringu pliku.
- `sampleField` i `hotSpot` budują pole startowe.
- `createHeatmap(n)` z `components/heatmap.js` maluje płaską mapę, a `drawSurface` z `components/surface.js` powierzchnię 3D. `drawSurface` zwraca rzut, którym można położyć na powierzchni punkt albo strzałkę.
- Siatka do liczenia w każdej klatce powinna mieć około 80 x 80. Górna granica powierzchni to 256 x 256.

## Filmy

`film(source, { x, y, w, h, fromStep, still, loop })` wstawia film. `fromStep` to krok, od którego film gra (0 to wejście na slajd). `still` to sekunda, na której film stoi na zrzutach i w PDF-ach, i trzeba ją podać zawsze. Film jest bez dźwięku.

Nowy film z solvera albo z okna aplikacji:

1. Funkcja `render_...(output: Path)` w nowym pliku obok `filmy/filmy_przyklady.py`.
2. Wpis w `RENDERERS` w `filmy/__main__.py`.
3. `make films FILMS="nazwa"` w katalogu głównym repo.
4. Import pliku `.webm` w slajdzie.

`filmy_solver.py` daje sesję symulacji i malowanie pola, `filmy_aplikacja.py` nagrywa prawdziwe okno aplikacji ze sterowaną myszą, a `write_film_data` zapisuje liczby z filmu do JSON-a, żeby slajd pokazał je obok.

Filmy trafiają w całości do `dist/index.html` i do gita, więc rozmiar się liczy: 10 s okna aplikacji to około 3,5 MB.

## Znaczenie kolorów

Kolor znaczy w całej prezentacji to samo i nigdy nie jest jedynym nośnikiem informacji.

| Klasa      | Token        | Znaczenie                                    |
| ---------- | ------------ | -------------------------------------------- |
| `k-accent` | `--accent`   | to, na co patrzymy teraz, i zmiana w czasie  |
| `k-space`  | `--blue`     | przestrzeń: przewodzenie, sąsiedzi, strumień |
| `k-loss`   | `--teal`     | straty do otoczenia                          |
| `k-power`  | `--gold`     | dostarczana moc, palnik                      |
| `k-heat`   | `--red`      | gorąco, a także to, co się psuje             |
| `k-dim`    | `--text-dim` | dopisek drugiego planu                       |

Temperaturę zawsze maluje skala inferno, ta sama co w aplikacji.

## Tekst

W źródle piszemy zwykły dywiz i zwykły cudzysłów. Półpauzę, polskie cudzysłowy i twarde spacje po spójnikach wstawia na slajdzie `lib/typography.js`. Napisy z `drawText` omijają tę zamianę.

## Przed oddaniem zmiany

`npm run lint`, `npm run build` i `npm run snapshots`. Zrzuty kończą się błędem, gdy strona zgłosi błąd albo sięgnie do sieci, liczba `[klik]` nie zgadza się z krokami, brakuje czasu lub `summary`, napis jest za mały, wychodzi poza slajd albo wchodzi na numer slajdu. Nakładania się napisów na rysunki skrypt nie widzi, więc zrzuty trzeba obejrzeć.
