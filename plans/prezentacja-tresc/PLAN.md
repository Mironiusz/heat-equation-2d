# Plan: Treść prezentacji o równaniu ciepła i aplikacji

Stan dokumentu: 2026-12-15, zaakceptowany przez autora 2026-12-15
Regulator: C:40

## Cel

Zamienić `prezentacja/TRESC.md` w 16 działających slajdów z nagraniami z aplikacji, notatkami i wydrukami. Kontraktem zakresu jest [PRD.md](PRD.md). Po drodze silnik dostaje kilka klocków, a nagrywanie filmów trzy poprawki, bez których liczby na filmach by się nie zgadzały.

## Fakty

Ustawienia i wyniki próbnych nagrań są w [attachments/NAGRANIA.md](attachments/NAGRANIA.md), a liczby na slajdy w [attachments/POMIARY.md](attachments/POMIARY.md).

### Treść

1. `TRESC.md` ma 16 slajdów, razem 885 s, czyli 14:45, 30 znaczników `[klik]` i 1429 słów do powiedzenia (policzone skryptem z nagłówków i sekcji "Treść do powiedzenia"). Nagłówek ma postać `### Slajd N: Tytuł (m:ss)`, pod nim stoi `` `id: x` ``, a treść slajdu zaczyna się po linii `---`.
2. `liczby_do_slajdow.py` uruchomiony ponownie 2026-12-15 daje wszystkie wartości z `POMIARY.md`.
3. Temperatura Słońca: 5772 K to nominalna wartość z rezolucji B3 IAU z 2015 roku, czyli 5499 °C ([arXiv:1510.07674](https://arxiv.org/abs/1510.07674)). Zgadza się z 5 500 °C na slajdzie 14.
4. Rekord na laminacie nagrany z okna to 61 128 °C, a na slajdzie stoi 59 000. Laminat po 3 s ma na nagraniu 131,5 °C, a na slajdzie stoi 130. Wynik zależy od położenia palnika względem węzłów siatki (`NAGRANIA.md`).

### Silnik

5. Stan wyjściowy działa: `npm run lint`, `npm run build` i `npm run snapshots` przechodzą, 11 zrzutów z 5 przykładów. `dist/index.html` ma 7,63 MB, z czego filmy zakodowane w base64 zajmują około 5,1 MB, więc kod z fontami to około 2,5 MB.
6. `bindFilms` w `src/components/film.js:31-40` sam zgaduje z `currentStep`, czy film ma grać. Skończony film (`loop: false`) ma `paused = true`, więc następny klik puszcza go od początku. Krok wstecz i skok też go puszczają, zamiast pokazać ostatnią klatkę. Łamie to wymagania 12 i 14 z PRD.
7. Decyzję "graj czy skocz" podejmuje już `bindTimelines` w `src/lib/steps.js:49-82` (`play` i `jump`), ale film jej nie zna.
8. `play` w `src/lib/steps.js:55-60` nie kończy poprzedniego kroku. Gdy prelegent kliknie przed końcem długiej animacji, następny krok czeka, aż tamta doleci. Przy krokach zsynchronizowanych z filmem (do 15 s) to realny problem.
9. `film.duration` jest znane po wczytaniu metadanych, a klatka na `duration` jest taka sama jak ostatnia (sprawdzone w Chromium na obu filmach przykładowych).
10. `paintLayer` (`src/lib/canvas.js:26`) podaje rysunkom sekundy od startu strony, np. do drgania strzałek, więc dwa zrzuty tego samego kroku różnią się pikselami.
11. `lettering` zamienia " - " na półpauzę (`src/lib/typography.js`), więc linijka kodu ze slajdów 6 i 15 musi iść przez `formula` z `\texttt`. Sprawdzone, działa.
12. `window.__deck.slides` (`src/main.js:101-107`) nie ma tytułu ani notatek, więc nie ma czego porównać z `TRESC.md`.
13. Komentarz w `src/slides/timing.js` i `docs/pokaz.md` każą po próbie poprawiać czasy w `timing.js`, a według PRD źródłem czasów jest `TRESC.md`.
14. Szkice w `output/szkice-prezentacji/` są poza gitem. Do przeniesienia nadają się `s01-tytul`, `s03-fourier`, `s04-sasiedzi` i `s07-plytka`. `s06-dwa-wymiary` i `s09-wybuch` rysują powierzchnię w WebGL, czego PRD zabrania (wymaganie 17), ale obliczenia z `s09-wybuch` zostają.

### Nagrywanie

15. `ApplicationRecorder.next_frame` (`prezentacja/filmy/filmy_aplikacja.py:37-44`) gubi klatki symulacji, bo timer okna tyka niezależnie od zapisu. 100 klatek po 0,01 s dało 1,81 s grzania. Po zatrzymaniu `window._timer` i ręcznym `window._on_frame()` wychodzi 1,00 s.
16. Drugie okno lub panel 3D w jednym procesie nie rysuje powierzchni, dopóki przed `QApplication` nie ustawi się `AA_ShareOpenGLContexts`.
17. `HeatMapPanel`, `SurfacePanel`, `TimePlotPanel` i `PowerBalancePanel` (`heat2d/heat2d_gui/heat2d_gui_panels.py:86-456`) da się utworzyć bez okna i karmić klatkami sesji przez publiczne metody (`update_field`, `append`, `reset`, `set_length_unit`, `apply_scene_changes`).
18. Wszystkie filmy razem to około 22 MB, a gotowy plik około 32 MB. Z tego `aplikacja`, `bilans` i `materialy` są oszacowane z prób o innej długości albo jakości, reszta zmierzona.
19. `.gitignore` w korzeniu pomija `/docs`, `/.claude` i `/output`, więc Kuba nie ma standardów, skilli ani szkiców. `main` był równy `origin/main` po `git fetch` 2026-12-15.

### Promień rażenia

- Silnik: `src/components/film.js`, `src/components/ink.js`, `src/lib/steps.js`, `src/lib/canvas.js`, `src/main.js`, `src/slides/index.js`, `src/slides/timing.js`, `scripts/snapshots.mjs`, `scripts/deck.mjs`. `scripts/pdf.mjs` korzysta z `goToStep` i `__deck.settle`, których nazwy się nie zmieniają.
- Nagrywanie: wszystkie pliki w `prezentacja/filmy/` poza `filmy_encoder.py`. `pyproject.toml` obejmuje ten katalog mypy i ruffem, więc sprawdza go `make check`.
- Przykłady: 5 plików w `src/slides/przyklady/`, `filmy/filmy_przyklady.py`, `src/filmy/przyklad-*`. Odwołują się do nich `docs/conventions.md`, `README.md`, `index.js`, `timing.js` i `filmy/__main__.py` (`git grep przyklad`).
- Dokumentacja: `prezentacja/README.md`, `docs/conventions.md`, `docs/decisions.md`, `docs/pokaz.md`. `README.md` w korzeniu zostaje, bo opis katalogu dalej się zgadza.
- Kod `heat2d/` się nie zmienia. `D-005` już ostrzega, że nagrywanie sięga do prywatnych pól okna, a ta zmiana dokłada `_timer` i `_on_frame`.

## Miejsce poprawki

Większość to nowa funkcjonalność. Trzy rzeczy poprawiają istniejący kod, każda w metodzie, która działa źle:

- Film po kliknięciu i skoku (fakt 6): `bindFilms` przestaje zgadywać i dostaje decyzję z `bindTimelines`. Kopia tej logiki w `film.js` znika.
- Klik przed końcem animacji (fakt 8): poprawka w `play` w `steps.js`.
- Zgubione klatki (fakt 15): `ApplicationRecorder` sam prowadzi okno. Obejście z pomijaniem klatek przy zapisie nie powstaje.

Wcześniejszych łatek w tym miejscu nie ma, silnik ma jeden commit (`git log -- prezentacja`). Nowych warstw obok metody głównej nie ma.

## Decyzje

Akceptacja planu zatwierdza też te decyzje. Pierwsze trzy najbardziej warto przejrzeć.

1. [agent, C:40] Zmiany w `TRESC.md`, których wymagają nagrania (fakt 4). Wejdą dopiero po akceptacji planu:
   - slajd 14, tekst: "Laminat w tym samym czasie dochodzi do 130" na "Laminat w tym samym czasie przekracza 130",
   - slajd 14, tekst: "mamy prawie 60 tysięcy stopni" na "mamy ponad 60 tysięcy stopni",
   - slajd 14, lista: "Laminat po 3 s: 130 °C" na "Laminat po 3 s: ponad 130 °C", "Nasz rekord po 1 s: 59 000 °C" na "Nasz rekord po 1 s: ponad 60 000 °C".
2. [agent, C:40] Zdjęcie na slajd 6 daje użytkownik jako `prezentacja/src/zdjecia/rozmycie.jpg`: własne albo na wolnej licencji, bez rozpoznawalnych osób, kwadrat co najmniej 480 x 480 px, z dużymi kształtami i drobnymi szczegółami. Slajd 6 powstaje jako ostatni, więc brak zdjęcia nie blokuje reszty.
3. [agent, C:40] Do obejrzenia przed resztą idą slajdy `tytul`, `pytanie`, `fourier`, `sasiedzi` i `wentylator`. Jest w nich każdy rodzaj slajdu: film w tle, nagranie paneli, rysunek, zamiana wzorów i nagranie okna z liczbami na żywo.
4. [agent, C:40] Slajdy przykładowe, ich filmy i generator znikają po tym etapie, a `docs/conventions.md` pokazuje jako wzór prawdziwe slajdy. Zostają w historii gita. Dwa zestawy do utrzymania nic nie dają.
5. [agent, C:40] `surface.js` i D-008 zostają, choć żaden slajd ich teraz nie używa, bo PRD zostawia zasady silnika. Dopisek w dokumentacji mówi, że zrzuty tego pliku nie sprawdzają.
6. [agent, C:40] Film gra tylko w swoim kroku. Klik w trakcie kończy poprzedni krok od razu: animacja skacze na koniec, a film na ostatnią klatkę. Dzięki temu obraz zależy tylko od numeru kroku.
7. [agent, C:40] Slajdy 2, 7 i 10 pokazują same panele aplikacji karmione z sesji, a nie wycinek okna. To ten sam kod rysujący, ale z napisami trzy razy większymi i ze stałym zakresem kolorów. Slajdy 1, 8 i 13 maluje `build_heat_image`, a 11, 12 i 14 to nagranie całego okna.
8. [agent, C:40] Jeden film na slajd wszędzie, gdzie panele ruszają razem, bo dwa osobne filmy mogłyby się rozjechać. Drugi film mają tylko slajdy 12 i 14, gdzie rusza na osobny klik.
9. [agent, C:40] Generator sprawdza swój wynik i kończy się błędem, gdy liczba po zaokrągleniu nie zgadza się ze slajdem. Film z inną liczbą nie powstanie po cichu.
10. [agent, C:40] Film na slajdzie 11 trwa 20 s, a zmiana materiału jest w 10. sekundzie. Mówienia jest tam 46 s, ale dłuższy film wyczerpałby limit 25 MB.
11. [agent, C:40] Porównanie z `TRESC.md` jest częścią `npm run snapshots`, w osobnym module. Tekstów na samym slajdzie (tabele, listy, wzory) nie porównuje, te agent sprawdza na zrzutach.
12. [agent, C:40] Każdy slajd od 2 do 16 ma na górze tytuł z `TRESC.md`, bo tak opisuje go początek tego pliku. Na slajdzie 16 "Podsumowanie" jest więc małym napisem nad dwoma głównymi zdaniami.
13. [agent, C:40] Filmy renderujemy na jednym komputerze, Windowsie Rafała, bo wygląd okna zależy od systemu i fontów. Kuba dostaje gotowe pliki `.webm` z gita.
14. [agent, C:40] Firefoksa sprawdza `npm run snapshots -- --firefox`. Wymaga to jednorazowego `npx playwright install firefox`, czyli pobrania przeglądarki do katalogu Playwrighta. Akceptacja planu to zgoda na to pobranie.
15. [agent, C:40] Commity i push robi użytkownik albo agent na jego wyraźne polecenie. Plan ich nie zakłada.

## Zakres zmian

### 1. Silnik

1. `src/lib/steps.js`
   - `bindTimelines(deck, timelines, onStep)`: `play` i `jump` wołają na końcu `onStep(section, step, played)`. `played` jest prawdą przy kroku do przodu i przy wejściu na początek slajdu.
   - `play` przed ruszeniem przewija oś na `s{step - 1}`, gdy poprzedni krok jeszcze trwa.
2. `src/components/film.js`
   - `film(source, { x, y, w, h, fromStep = 0, loop = false, still })`. `still` jest potrzebne tylko z `loop: true`, a pozostałe filmy w spoczynku stoją na ostatniej klatce.
   - `bindFilms(sections)` zwraca `{ ready, show, settle }`. `ready` to obietnica wczytania metadanych wszystkich filmów.
   - `show(section, step, played)`: filmy innych slajdów stoją. Przed `fromStep` film stoi na pierwszej klatce. Film w pętli gra. Zwykły film gra od początku, gdy `step === fromStep` i `played`, a w każdym innym wypadku stoi na ostatniej klatce.
   - `valueAt(video, data, key)` zwraca wartość `data[key]` dla bieżącej klatki filmu. Zastępuje to samo wyrażenie liczone dziś w slajdzie.
3. `src/components/ink.js`
   - `heading(text)`: napis `tytul` w stałym miejscu (800, 90), rozmiar 52.
   - `row(name, cells, { xs, y, size, tone, anchor })`: wiersz tabeli jako jeden napis z kolumnami w `xs`, więc działa z `write`, `appear` i `dim`. Budowanie elementu `<text>` jest wspólne z `lettering`.
4. `src/lib/canvas.js`: `holdMotion()` zatrzymuje `seconds` na zerze. Woła je `__deck.settle`, żeby zrzuty były powtarzalne.
5. `src/components/photo.js` (nowy): `createPhotoBlur(source, { size, ratio, steps, stops })` dekoduje zdjęcie, zamienia na szarość, liczy prawdziwą pętlę `u += ratio * (sąsiedzi - 4u)` i pamięta `stops` stanów. Zwraca `{ ready, fieldAt(progress) }`, gdzie `fieldAt` miesza dwa sąsiednie stany. Maluje je `createHeatmap` z `color` szarym albo inferno.
6. `src/main.js`: slajd ma nowe wymagane pole `title`. `main` czeka na `films.ready`, zanim uruchomi reveal.js, i podaje `films.show` do `bindTimelines`. `window.__deck.slides` dostaje `title` i `notes` (czysty tekst).
7. `scripts/content.mjs` (nowy): `readContent()` zwraca z `TRESC.md` listę `{ id, title, seconds, notes, clicks }`, a `compareContent(slides, content)` listę rozbieżności w kolejności, tytule, czasie, notatkach (po złączeniu białych znaków) i liczbie klików. Brakujący albo nadmiarowy slajd to też rozbieżność.
8. `scripts/snapshots.mjs` i `scripts/deck.mjs`
   - Porównanie z `TRESC.md`. Przy podanych `id` tylko dla nich, bez kolejności i braków.
   - Drugi przebieg od ostatniego kroku do pierwszego: każdy zrzut musi być identyczny z tym z przebiegu w przód (kryterium 8).
   - Limity: filmy w `src/filmy/` razem do 25 MB, `dist/index.html` do 40 MB.
   - Opcja `--firefox`. Wybór przeglądarki w `deck.mjs`, funkcja `launchBrowser`.

### 2. Nagrywanie

1. `filmy/__main__.py`: przed `QApplication` ustawia `QT_SCALE_FACTOR=2` i `AA_ShareOpenGLContexts`. `RENDERERS` ma klucze równe `id` slajdu: `tytul`, `pytanie`, `odleglosc`, `materialy`, `bilans`, `aplikacja`, `wentylator`, `pisanie`, `laminat`.
2. `filmy/filmy_aplikacja.py`: `ApplicationRecorder` zatrzymuje timer okna. `advance()` liczy i maluje dokładnie jedną klatkę, `grab()` zwraca obraz 1600 x 900, `change(changes)` przestawia ustawienia na żywo, `frame` daje bieżącą klatkę sesji. `next_frame` znika.
3. `filmy/filmy_panele.py` (nowy): `create_panel(kind, target)` tworzy ukryty panel aplikacji o rozmiarze logicznym trzy razy mniejszym niż jego miejsce `target` na filmie. `compose_panels(places, width, height)` składa panele w jedną klatkę, opcjonalnie z wycinkiem panelu.
4. `filmy/filmy_palnik.py` (nowy): ruch palnika, czyli `build_arc`, `build_circle`, `build_symbol_strokes`, `build_word_strokes` i `build_heater_path`. Trzy z nich to dzisiejsze funkcje z `filmy_przyklady.py`.
5. `filmy/filmy_solver.py`: `require_rounded(label, actual, shown, digits)` zgłasza `ValueError`, gdy liczba po zaokrągleniu jest inna niż na slajdzie.
6. `filmy/filmy_zjawisko.py` (nowy): `render_title`, `render_spots`, `render_distance`, `render_materials`, `render_balance`. `filmy/filmy_program.py` (nowy): `render_application`, `render_fan`, `render_writing`, `render_laminate`. Ustawienia z `NAGRANIA.md`.

Dane do filmu leżą w `src/filmy/<nazwa>.json`. Każdy plik ma `fps`, a listy mają jedną wartość na klatkę:

| Plik                  | Pola                                                                                     | Co sprawdza generator                                                  |
| --------------------- | ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `odleglosc.json`      | `time_s`, `marks_s` (sekunda filmu dla obu szczytów)                                     | szczyty po 38 i 149 s                                                  |
| `materialy.json`      | `max_temperature_c` (trzy listy), `diffusivity_mm2_s`                                    | 41, 58 i 110 °C; 117, 4,0 i 0,44                                       |
| `bilans.json`         | `time_s`                                                                                 | 176 °C i 29,7 W                                                        |
| `wentylator.json`     | `time_s` (od włączenia), `heat_transfer`, `max_temperature_c`, `marks_s` (0, 60 i 300 s) | 176 °C w pierwszej klatce, potem 74 i 56 °C                            |
| `laminat.json`        | `max_temperature_c`, `marks_s` (ostrzeżenie)                                             | ponad 130 °C i ostrzeżenie po 3 s, miedź w tych samych warunkach 27 °C |
| `laminat-rekord.json` | `max_temperature_c`, `marks_s` (temperatura Słońca)                                      | od 60 do 65 tysięcy °C po 1 s                                          |

`pytanie`, `pisanie`, `tytul` i `aplikacja` nie mają danych. `render_spots` sprawdza, że po 2 s szeroka plama traci mniej niż 10% nadwyżki nad otoczeniem, a wąska ponad połowę (w próbie 7% i 70%). `render_writing` sprawdza, że po skończeniu pisania litera H na miedzi wystaje ponad średnią płytki najwyżej o jedną trzecią tego, co na stali (w próbie 3,4 °C wobec 15,4 °C).

### 3. Slajdy

Każdy slajd to `src/slides/<id>.js` z polami `id`, `title`, `summary`, `html`, `notes` i `animate`. Kroki są opisane w `TRESC.md`, a tabela mówi tylko, z czego slajd powstaje. Miejsca to `x, y, szerokość x wysokość` w pikselach slajdu.

| Nr  | Plik             | Podstawa                                         | Obraz                                                                                                                                                                                                                  |
| --- | ---------------- | ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | `tytul.js`       | `s01-tytul`                                      | film w pętli na cały slajd, tytuł i autorzy pod napisem z palnika                                                                                                                                                      |
| 2   | `pytanie.js`     | nowy, film `fromStep: 2`                         | film 80, 150, 1440 x 640: mapa i powierzchnia 3D z wycinkiem na górki. Prawą połowę do kliku 1 zasłania czarny prostokąt na canvasie                                                                                   |
| 3   | `fourier.js`     | `s03-fourier`                                    | pręt i wykres ze szkicu, dochodzi legenda q, u, k. Klik 2 jest inny niż w szkicu: wykres się nie zmienia, a styczna jedzie po nim od stromego miejsca do płaskiego                                                     |
| 4   | `sasiedzi.js`    | `s04-sasiedzi`                                   | tytuł zostaje przez cały slajd, więc wykres jest niższy, a wzory stoją pod tytułem. Napis `mysl` znika, bo mówi to samo co tytuł                                                                                       |
| 5   | `dwa-wymiary.js` | wzory z `s06-dwa-wymiary`, rysunek od nowa       | siatka punktów z góry po lewej (`drawGrid`, `drawDot`), równanie po prawej, `morph` między trzema wzorami                                                                                                              |
| 6   | `rozmycie.js`    | nowy, `photo.js`                                 | linijka kodu pod tytułem, zdjęcie 560 x 560 pod nią, podpis "Zdjęcie: jasność piksela. Płytka: temperatura". `ratio` 0,2, czyli poniżej granicy 0,25                                                                   |
| 7   | `odleglosc.js`   | nowy, film `fromStep: 1`                         | film 60, 130, 1480 x 480: mapa 480 x 480 i wykres w czasie. Pod nim zegar symulacji i tabela, której wiersze wchodzą w sekundach z `marks_s`                                                                           |
| 8   | `materialy.js`   | `render_materials` ze szkicu, film `fromStep: 1` | film 80, 190, 1440 x 440: trzy mapy w jednej skali. Nad nimi nazwy, pod nimi temperatura na żywo i dyfuzyjność                                                                                                         |
| 9   | `plytka.js`      | `s07-plytka`                                     | dochodzi tytuł, wzór schodzi niżej, podpisy słowami z `TRESC.md`                                                                                                                                                       |
| 10  | `bilans.js`      | nowy, film `fromStep: 1`                         | układ jak na slajdzie 7: mapa i bilans mocy, pod nimi zegar symulacji i trzy liczby                                                                                                                                    |
| 11  | `aplikacja.js`   | `render_application_example`, film `fromStep: 1` | okno 160, 120, 1280 x 720, pod nim dwie linijki o technologiach                                                                                                                                                        |
| 12  | `wentylator.js`  | nowy, dwa filmy, `fromStep: 1` i `fromStep: 2`   | okno 40, 150, 1120 x 630. Po prawej duże `h`, zegar od włączenia i tabela temperatur. Na klik 2 w miejscu okna pojawia się powiększony bilans mocy                                                                     |
| 13  | `pisanie.js`     | nowy, film `fromStep: 1`                         | film 60, 190, 1480 x 360: dwie płytki w jednej skali, nad nimi nazwy. Na klik 2 tabela z podpisem "jedna prosta kreska, 12 cm"                                                                                         |
| 14  | `laminat.js`     | nowy, dwa filmy, `fromStep: 1` i `fromStep: 2`   | okno 40, 150, 1120 x 630. Po prawej duży licznik temperatury, napis ostrzeżenia i lista z `TRESC.md`. Wiersz ze Słońcem wchodzi w sekundzie z `marks_s`                                                                |
| 15  | `pod-spodem.js`  | obliczenia z `s09-wybuch`                        | linijka kodu ze slajdu 6, pod nią dwie mapy 440 x 440 z `createHeatmap` i `smooth: false`. Siatka 32 x 32, r = 0,35, Euler i Crank-Nicolson przez `createPlate`. Na klik 2 lewa gaśnie i wchodzą dwa punkty o metodzie |
| 16  | `koniec.js`      | film `tytul.webm`                                | film w pętli z kryciem 0,25, na nim tytuł i dwa napisy                                                                                                                                                                 |

Linijka kodu ze slajdów 6 i 15 stoi raz, jako stała `STENCIL` w `src/slides/wspolne.js`.

Kolory we wzorach: pochodna po czasie `k-accent`, strumień, pochodne po położeniu i laplasjan `k-space`, oddawanie ciepła `k-loss`, moc palnika `k-power`. Na slajdach 10 i 12 moce mają kolory aplikacji, czerwony i niebieski. W `s06-dwa-wymiary` pochodna po y jest teraz w kolorze strat i to trzeba poprawić.

`timing.js` dostaje 16 wpisów z czasami z `TRESC.md`, a jego komentarz mówi, że czas zmienia się najpierw w `TRESC.md`.

### 4. Treść i dokumentacja

1. `TRESC.md`: tylko zmiany z decyzji 1.
2. `attachments/POMIARY.md`: temperatura Słońca potwierdzona, rekord "ponad 60 tysięcy" i dopisek, że zależy też od położenia palnika względem węzłów.
3. `README.md` prezentacji: akapit o przykładach zastępuje opis prawdziwej prezentacji i zasada, że zmiany idą z `TRESC.md` do slajdów, łącznie z `npm run snapshots` jako kontrolą.
4. `docs/conventions.md`: tabela wzorów do kopiowania wskazuje `tytul.js`, `sasiedzi.js`, `fourier.js` i `wentylator.js`. Dochodzą `title`, `heading`, `row`, `valueAt`, `createPhotoBlur`, nowe zasady filmów, `require_rounded` i to, że filmy renderujemy na jednym komputerze.
5. `docs/decisions.md`: D-005 wymienia też `_timer` i `_on_frame`, D-008 mówi, że żaden slajd nie używa teraz 3D na żywo. Nowe D-009 (film gra tylko w swoim kroku) i D-010 (treść pilnowana porównaniem z `TRESC.md`).
6. `docs/pokaz.md`: punkt o slajdzie z powierzchnią 3D znika, a czasy z próby trafiają najpierw do `TRESC.md`.

## Kolejność wdrożenia

1. `git fetch`, sprawdzenie, czy Kuba nie zmienił `prezentacja/`. Potem rozdział 1 (Silnik) poza `photo.js` i porównaniem z `TRESC.md`. Przykłady dostają `title`. Wynik: lint, build i zrzuty przechodzą na przykładach, łącznie z przebiegiem wstecz.
2. Wspólna część rozdziału 2 oraz filmy `tytul`, `pytanie` i `wentylator`. Wynik: `make films FILMS="tytul pytanie wentylator"` i `make check` przechodzą.
3. Zmiany w `TRESC.md` z decyzji 1 i porównanie z tym plikiem (`content.mjs`). Slajdy `tytul`, `pytanie`, `fourier`, `sasiedzi`, `wentylator`, usunięcie przykładów i nowa tabela w `conventions.md`. Wynik: `npm run snapshots -- tytul pytanie fourier sasiedzi wentylator` bez błędów.
4. Zatrzymanie: użytkownik ogląda te pięć slajdów w `npm run dev` i mówi, co poprawić (kryterium 12). Dalsze slajdy dopiero po jego zgodzie.
5. Slajdy, bez których nie da się wystąpić: `dwa-wymiary`, `materialy`, `plytka`, `bilans`, `aplikacja`, `laminat`, `pod-spodem`, `koniec`, razem z ich filmami.
6. Slajdy, które można wyciąć: `odleglosc` i `pisanie`.
7. `photo.js` i `rozmycie`, gdy jest zdjęcie. Jeśli go nie ma, agent kończy resztę i mówi wprost, że brakuje slajdu 6.
8. Dokumentacja z rozdziału 4, `npm run lint`, `npm run build`, `npm run snapshots`, to samo z `--firefox`, `npm run pdf`, `make check`. Agent ogląda zrzut każdego kroku i otwiera gotowy plik z dysku.
9. Użytkownik ogląda całość, a Rafał i Kuba robią próbę z zegarem.

## Definition of Done

- `npm run snapshots` przechodzi w Chromium i w Firefoksie dla 16 slajdów i 46 kroków (30 klików i 16 wejść). Obejmuje to porównanie z `TRESC.md`, przebieg wstecz, brak zapytań do sieci i oba limity wagi (kryteria 1, 2, 3, 8, 9 i 10).
- `make films` od zera kończy się bez błędu, więc liczby z filmów zgadzają się ze slajdami (kryteria 4, 5 i 6).
- Agent obejrzał wszystkie 46 zrzutów. Nic się nie nakłada, liczby na slajdach zgadzają się z `POMIARY.md`, a na slajdzie 15 obie strony startują tak samo i wybucha tylko lewa (kryteria 4, 7 i 10).
- `npm run pdf` daje trzy pliki z kompletem slajdów (kryterium 11).
- `npm run lint` i `make check` przechodzą. W kodzie nie ma komentarzy linijkowych, a nowe funkcje mają docstringi.
- `git grep przyklad -- prezentacja` nie znajduje odwołań do usuniętych plików.
- Użytkownik zaakceptował pierwsze pięć slajdów, a potem całość (kryterium 12). Kryterium 13, czyli próba z zegarem, zostaje po stronie Rafała i Kuby.

## Ryzyka

- Identyczność zrzutów w przód i wstecz co do piksela jest założeniem. Sprawdza je krok 1 na przykładach. Jeśli przeglądarka skaluje film za każdym razem trochę inaczej, porównanie dostanie próg i powiem o tym.
- Czekanie na metadane około 20 MB filmów opóźnia start strony. Nie zmierzyłem tego. Sprawdza to krok 5, gdy filmów będzie większość.
- Wykres i bilans nagrywane z paneli mają napisy około 36 px, ale w pełnym oknie na slajdach 11, 12 i 14 mają poniżej 10 px. Dlatego liczby, o których mówi prelegent, są obok dużym napisem. Na slajdzie 11 nikt nie czyta małych napisów na głos.
- Film `aplikacja` jest najcięższy. Jeśli suma przekroczy 25 MB, skracamy go, a nie pogarszamy jakość (PRD, Ryzyka).
- Generator używa prywatnych metod okna. Zmiana w `heat2d_gui_window.py` może zepsuć nagrywanie, ale gotowych filmów nie ruszy.
- Kuba może w tym czasie zmienić `TRESC.md` albo silnik na `main`. Przed każdym etapem `git fetch`.
- Termin prezentacji dalej nie jest nigdzie zapisany. Kolejność jest ustawiona tak, żeby po kroku 5 dało się wystąpić bez slajdów 6, 7 i 13. Przy takim skrócie trzeba poprawić zdania, które się do nich odwołują (`SHAPE.md`, scenariusz 4).

## Otwarte pytania

Brak.

## Pliki uzupełniające

- [attachments/NAGRANIA.md](attachments/NAGRANIA.md): ustawienia, długość, waga i wynik każdego filmu oraz pułapki przy nagrywaniu.
- [attachments/POMIARY.md](attachments/POMIARY.md): liczby, które padają na slajdach.
- [attachments/liczby_do_slajdow.py](attachments/liczby_do_slajdow.py): skrypt, który je liczy.
