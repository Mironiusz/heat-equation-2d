# Jak pisać slajdy i filmy

Stan dokumentu: 2026-12-15

Najszybsza droga do nowego slajdu to skopiowanie najbliższego gotowego z `src/slides/`.

| Slajd           | Pokazuje                                                                    |
| --------------- | --------------------------------------------------------------------------- |
| `tytul.js`      | film na cały slajd, który rusza sam, i napisy na nim                        |
| `sasiedzi.js`   | pisanie wzoru, zamiana wzoru we wzór i rysunek, który zmieniają kroki       |
| `fourier.js`    | krzywa, punkt, styczna, strzałka i legenda pod wzorem                       |
| `wentylator.js` | dwa filmy startujące na kliknięcie, liczby na żywo z filmu i wiersze tabeli |
| `materialy.js`  | jeden film z kilkoma płytkami obok siebie i liczba na żywo pod każdą z nich |
| `plytka.js`     | wzór dopisywany po kawałku, razem ze strzałkami w tych samych kolorach      |
| `pod-spodem.js` | symulacja liczona w przeglądarce, dwie metody na mapach ciepła              |
| `rozmycie.js`   | zdjęcie, które rozmywa prawdziwa pętla, i przejście z szarości w inferno    |

Części wspólne dla kilku slajdów są w `src/slides/wspolne.js`: miejsce filmu z mapą i wykresem, zegar symulacji i linijka kodu.

## Nowy slajd

1. Wpis w `TRESC.md`: tytuł, czas, `id` i tekst do powiedzenia. To jest źródło treści, a slajd musi się z nim zgadzać co do słowa (D-010).
2. Plik w `src/slides/`, który eksportuje obiekt slajdu.
3. Import i miejsce w kolejności w `src/slides/index.js`.
4. Czas w sekundach w `src/slides/timing.js`, pod `id` slajdu.

```js
const TITLE = 'Tytuł z TRESC.md';

export default {
  id: 'moj-slajd',
  title: TITLE,
  summary: 'jedno zdanie, które notatki poprzedniego slajdu pokażą po słowie Dalej',
  html: stage(heading(TITLE), formula('wzor', String.raw`E = mc^2`, { x: 800, y: 450, size: 120 })),
  notes: '<ul><li>punkt z TRESC.md</li></ul><p>[klik] Co się dzieje po kliknięciu.</p>',
  animate(section) {
    return [(tl) => write(tl, glyphs(section, 'tytul')), (tl) => write(tl, glyphs(section, 'wzor'))];
  },
};
```

Wszystkie pola są wymagane. W `notes` punkt listy z `TRESC.md` to `<li>`, a akapit to `<p>`. `animate` zwraca listę funkcji: pierwsza to intro, które gra samo po wejściu na slajd, a każda następna to jedno kliknięcie. Każda dopisuje animacje na koniec wspólnej osi czasu GSAP `tl`. Kliknięć musi być dokładnie tyle, ile znaczników `[klik]` w `TRESC.md`.

Na początku segmentu nie używamy `tl.set`. Taka zmiana nie trwa ani chwili i leży dokładnie na granicy kroków, więc działa już w poprzednim kroku. Zamiast niej piszemy krótkie `tl.to`.

## Współrzędne i warstwy

Slajd ma zawsze 1600 x 900 px, niezależnie od ekranu, a wszystkie współrzędne są w tych pikselach. Warstwy od dołu to film, canvas i wzory z napisami, więc w `html` podajemy je w tej kolejności: `film(...)`, `layer()`, `stage(...)`. Na slajdzie może być jeden canvas `layer()`.

Prawy dolny róg należy do numeru slajdu. Najmniejszy napis ma 30 px.

## Wzory i napisy (`components/ink.js`)

| Funkcja                                                    | Działanie                                                                 |
| ---------------------------------------------------------- | ------------------------------------------------------------------------- |
| `stage(...części)`                                         | warstwa SVG, do której wkładamy wzory i napisy                            |
| `formula(nazwa, tex, { x, y, size, anchor, tone, frame })` | wzór LaTeX, `y` to linia bazowa, `anchor` to `start`, `middle` albo `end` |
| `lettering(nazwa, tekst, { ... })`                         | napis, `\n` łamie wiersz, a `{k-heat:gorąco}` koloruje fragment           |
| `heading(tekst)`                                           | tytuł slajdu, zawsze w tym samym miejscu, o nazwie `tytul`                |
| `row(nazwa, komórki, { xs, y, size, tone, anchor })`       | wiersz tabeli jako jeden napis, komórki stoją w kolejnych `xs`            |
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

Gotowe kształty: `strokePath`, `strokeFrame`, `drawDot`, `drawArrow`, `drawGrid`, `drawAxes`, `drawText`. `strokeFrame` rysuje ramkę filmu albo płytki, bez której zimna płytka zlewa się z tłem. Kolory bierzemy przez `token('--blue')` z `lib/theme.js`, a liczby formatujemy przez `decimal` i `grouped` z `lib/number.js`.

## Pola temperatury

- `createPlate(n)` i `createRod(n)` z `lib/modes.js` liczą płytkę i pręt w przeglądarce. `decompose` daje współczynniki drgań, a `compose(współczynniki, wzmocnienie)` pole w dowolnej chwili. Wzory na wzmocnienie dla rozwiązania dokładnego, Eulera i Cranka-Nicolsona są w docstringu pliku.
- `sampleField` i `hotSpot` budują pole startowe.
- `createHeatmap(n)` z `components/heatmap.js` maluje płaską mapę, a `drawSurface` z `components/surface.js` powierzchnię 3D. `drawSurface` zwraca rzut, którym można położyć na powierzchni punkt albo strzałkę.
- `await createPhotoBlur(zdjęcie, { size, ratio, steps, stops })` z `components/photo.js` liczy i koloruje rozmycie raz, przy starcie strony, i zwraca `paint(ctx, { x, y, w, h, show, heat, blur })`. `ratio` musi być poniżej 0,25.
- Okno prezentera rysuje slajd w dwóch dodatkowych kopiach, więc każda klatka kosztuje trzy razy tyle. Ciężkie obrazki przygotuj raz, przy starcie.
- Siatka do liczenia w każdej klatce powinna mieć około 80 x 80. Górna granica powierzchni to 256 x 256.

## Filmy

`film(source, { x, y, w, h, fromStep, loop, still })` wstawia film bez dźwięku. Film rusza w kroku `fromStep` (0 to wejście na slajd) i po końcu zostaje na ostatniej klatce. Przed swoim krokiem stoi na pierwszej klatce, a po nim, po kroku wstecz i po skoku od razu na ostatniej (D-009). Film z `loop: true` gra od swojego kroku bez przerwy i tylko on potrzebuje `still`, czyli sekundy, na której stoi na zrzutach i w PDF-ach.

`valueAt(video, data, 'klucz')` daje liczbę dla klatki, którą film właśnie pokazuje. `data` to plik JSON zapisany razem z filmem.

Nowy film z solvera albo z okna aplikacji:

1. Funkcja `render_...(output: Path)` w `filmy/filmy_zjawisko.py` albo `filmy/filmy_program.py`, zależnie od części prezentacji.
2. Wpis w `RENDERERS` w `filmy/__main__.py`, pod `id` slajdu.
3. `make films FILMS="nazwa"` w katalogu głównym repo.
4. Import pliku `.webm` w slajdzie.

| Plik                 | Daje                                                                                                   |
| -------------------- | ------------------------------------------------------------------------------------------------------ |
| `filmy_solver.py`    | sesję symulacji i jej klatki, malowanie pola albo kilku pól obok siebie, kontrolę liczb i zapis JSON-a |
| `filmy_aplikacja.py` | nagranie całego okna aplikacji ze sterowaną myszą i pauzą, klatka po klatce                            |
| `filmy_panele.py`    | pojedyncze panele aplikacji, powiększone i złożone w jedną klatkę, żeby napisy było widać z końca sali |
| `filmy_palnik.py`    | ruch palnika po łuku, po kółku, po znakach wzoru i po literach napisu                                  |

Liczba z filmu, która stoi też na slajdzie, musi przejść przez `require_rounded`. Gdy po zaokrągleniu wychodzi co innego, film nie powstanie. `resolve_mark_s` znajduje sekundę filmu, w której coś ma się pojawić na slajdzie, np. minutę od włączenia wentylatora.

Wykresy aplikacji same dopasowują osie do danych. Dopóki cała płytka ma temperaturę otoczenia, pokazują błędy zaokrągleń rozciągnięte na całą wysokość. Dlatego w filmach z samych paneli osie są ustawione na sztywno, a w nagraniach okna palnik rusza zaraz po pierwszej klatce albo suwaki jadą na pauzie.

Filmy renderujemy na jednym komputerze, Windowsie Rafała, bo wygląd okna zależy od systemu i fontów. Do gita trafiają gotowe pliki.

Filmy trafiają w całości do `dist/index.html` i do gita, więc rozmiar się liczy: 10 s okna aplikacji to około 3,5 MB. Wszystkie filmy razem mogą mieć najwyżej 25 MB, a gotowy plik 40 MB.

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

`npm run lint`, `npm run build` i `npm run snapshots`. Zrzuty kończą się błędem, gdy:

- tytuł, czas, notatki, liczba kliknięć albo kolejność slajdów różnią się od `TRESC.md`,
- strona zgłosi błąd albo sięgnie do sieci,
- brakuje `summary`,
- napis jest za mały, wychodzi poza slajd albo wchodzi na numer slajdu,
- krok wygląda inaczej po powrocie niż w drodze do przodu,
- filmy albo gotowy plik ważą za dużo.

Nakładania się napisów na rysunki i złych liczb na rysunku skrypt nie widzi, więc zrzuty trzeba obejrzeć. Filmy i czcionki warto sprawdzić też w drugiej przeglądarce: `npm run snapshots -- --firefox`.
