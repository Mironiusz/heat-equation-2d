# Pomiary: Bilans mocy na żywo

Stan: 2026-12-14. Komputer autora: Linux, Wayland, AMD Ryzen 9 9950X3D, dwa monitory 2560 x 1440 przy 143.87 Hz, `venv/bin/python` 3.14.4.

## Prototyp bilansu na klatkę

Skrypt: [proto_balance.py](proto_balance.py), uruchomiony z korzenia repozytorium na kodzie z commita `c95d689`, bez zmian w pakiecie. Siatka 200, wartości startowe z `config/simulation.toml`. Reszta to `|dE/dt - (P_d - P_o)| / max(|P_d|, |P_o|)` w pojedynczej klatce, najgorsza w przebiegu.

```
stygnięcie, 400 klatek: reszta 2.01e-12, pierwsza klatka oddana 74.103 W, powierzchnie 71.891 W, krawędzie 2.156 W, dE/dt -74.103 W
płytka do grzania, nagrzewnica w środku, 400 klatek: reszta 1.83e-11, dostarczona 20.0000 W
płytka do grzania, nagrzewnica 3 mm od krawędzi, 100 klatek: reszta 2.11e-11, dostarczona 14.9776 W
element, profil stały, 1900 klatek: reszta 1.48e-11, pierwsza klatka dE/dt 4.9936 W
  t = 900.0 s: dostarczona 5.0000 W, oddana 4.9570 W, różnica 0.860%, dE/dt 0.0430 W
element, cykl 60 s / 60 s, 600 klatek: reszta 3.62e-11
stygnięcie, stal -> aluminium i 3 mm w klatce 20: reszta 8.42e-12, dE/dt w klatkach 18-22: -72.11, -72.00, -72.94, -72.84, -72.74 W
```

Wnioski:

- reszta na klatkę jest co najmniej 28 razy mniejsza od progu 1e-9 z kryterium 6 PRD,
- liczby z kryteriów 2, 3 i 5 PRD zgadzają się z prototypem,
- energia na początku klatki liczona współczynnikami po zmianie na żywo nie daje piku `dE/dt` w klatce zmiany materiału i grubości (zmiana o 1.3%).

## Zagnieżdżony QSplitter

Skrypt jednorazowy w Qt offscreen (PySide6 6.12.1): splitter pionowy z etykietą u góry i poziomym splitterem z dwiema etykietami na dole, okno 800 x 600.

| Stan                               | Wynik                                                |
| ---------------------------------- | ---------------------------------------------------- |
| oba dolne widoczne, bez `setSizes` | szerokości 371 i 425 px                              |
| prawy dolny ukryty                 | lewy dolny 800 px                                    |
| oba dolne ukryte                   | dolny splitter 0 px wysokości, górna etykieta 596 px |

## Sprawdzenia przed zmianą

Wołane bezpośrednio z `venv/bin/python`, bo `make` woła `venv/Scripts/python.exe`:

- `pytest --cov`: 78 testów, 1.83 s, pokrycie 100% z gałęziami,
- `ruff format --check .`, `mypy`, `prettier --check "**/*.md"`: bez błędów,
- `ruff check .`: 2 błędy, `RUF059` w `plans/rownanie-ciepla-2d/attachments/bench_solver.py:56` i `RUF007` w `plans/rownanie-ciepla-2d/attachments/proto_checks.py:67`.

## Sprawdzenia po kroku 1 wdrożenia

2026-12-14, po zmianie `Makefile` i poprawkach dwóch skryptów w `plans/rownanie-ciepla-2d/attachments/`: `make check` przechodzi bez błędów (`ruff check .` razem z `plans/`, 78 testów, pokrycie 100% z gałęziami).

## Eksport PNG na Waylandzie

2026-12-14, obecne okno (trzy panele), stygnięcie po 3 s animacji, zrzut przez `apply_png_export` z okna w trybie `wayland` (Qt 6.12.1, OpenGL ES 3.2). Na zrzucie jest powierzchnia 3D z kolorami pola, tak samo jak na Windowsie, więc ryzyko czarnego panelu OpenGL się nie potwierdziło.

## Sprawdzenie okna (krok 5 planu)

2026-12-15, skrypt jednorazowy na prawdziwym oknie 1600 x 950 w trybie `wayland`: kontrolki przestawiane tak jak przez użytkownika (lista scenariuszy, profil, materiał, checkboxy, przyciski Start i Reset), suwaki przez `queue_changes`, nagrzewnica przez `QTest` na viewporcie mapy, wartości czytane z bufora i etykiety panelu bilansu, zrzuty przez `apply_png_export`. Tempo 5 s w kryteriach 3 i 4, żeby szybciej dojść do 900 s i 300 s. Wynik: 46 z 46 sprawdzeń.

| Kryterium | Wynik |
| --------- | ----- |
| 1         | cztery checkboxy paneli zaznaczone, zaznaczone tylko "Dostarczona" i "Oddana", wykres pusty, etykieta `Dostarczona: -    Oddana: -`, bilans po prawej od wykresu w czasie, oba po 581 px |
| 2         | nagrzewnica w środku: `Dostarczona: 20.00 W`, po puszczeniu `0.00 W`, 3 mm od krawędzi 15.08 W |
| 3         | dostarczona 5.000000 W od pierwszej klatki, oddana od 0.0064 W rośnie w każdej klatce, w t = 901.5 s dostarczona 5.0000 W i oddana 4.9568 W (różnica 0.863%), `dE/dt` maleje w każdej klatce od 4.994 W do 0.0432 W |
| 4         | dostarczona 5 W albo 0 W co 60 s, w klatce z przełączeniem 4.975 W albo 0.025 W (ostatni krok fazy liczony trapezem), oddana do 2.43 W bez skoków, `dE/dt` zmienia znak przy każdym z czterech przełączeń |
| 5         | pierwsza klatka: oddana 74.103 W, powierzchnie 71.946 W, krawędzie 2.158 W, oddana maleje, `dE/dt` równe minus oddanej |
| 9         | w pauzie brak nowych punktów i ta sama etykieta przez 10 klatek |
| 10        | odznaczona krzywa znika od razu z wykresu, legendy i etykiety, zaznaczona dostaje całą historię (201 z 201 punktów), kliknięcie próbki legendy nic nie przełącza |
| 11        | zmiana scenariusza, siatki, szerokości, wysokości, boku i środka źródła (x i y) oraz Reset czyszczą historię, stan checkboxów krzywych bez zmian, zmiana stali na aluminium zostawia historię, a `dE/dt` zmienia się o najwyżej 0.21% między klatkami |
| 12        | w akademickim napis o scenariuszach SI, grupa krzywych wyszarzona, pusta etykieta, po powrocie do stygnięcia grupa odblokowana w poprzednim stanie |
| 13        | płytka do grzania 20 C, otoczenie podniesione do 50 C: oddana -24.30 W, dół osi Y -27.23 W |
| 14        | bez bilansu wykres w czasie ma cały pas (1166 px), bez wykresu w czasie bilans ma cały pas, po przywróceniu znowu po 581 px |
| 15        | eksport PNG z panelem bilansu zapisany, panel widoczny na zrzucie |

Po poprawce etykiet cały skrypt przeszedł jeszcze raz z wynikiem 45 z 46: wciśnięcie nagrzewnicy w środku przez `QTest` przerwał prawdziwy kursor nad oknem (na Waylandzie syntetyczne zdarzenia myszy idą przez okno i miesza się z nimi prawdziwy wskaźnik). Kryterium 2 powtórzone ze zdarzeniami wysłanymi prosto do viewportu mapy: w środku `Dostarczona: 20.00 W`, 3 mm od krawędzi 15.08 W, po puszczeniu 0.00 W.

Błąd znaleziony i poprawiony: etykieta wartości wykresu w czasie nie zawijała się, więc w elemencie z grzaniem (cztery punkty kontrolne) lewa połowa dolnego pasa rozpychała się do 676 px, a bilans dostawał 487 px. Po poprawce oba mają po 581 px także w elemencie. Ta sama funkcja nie pozwala już złamać nazwy `dE/dt` po ukośniku w etykiecie bilansu.

## Pomiar płynności

Wszystkie pomiary na tym komputerze, okno w trybie `wayland`, monitory 2560 x 1440 przy 144 Hz.

### Pomiar bazowy, obecne okno z trzema panelami (krok 1 planu)

`make measure-fps N="750"` w pierwszym przebiegu: 21.4 FPS. Drugi przebieg `tools/measure_frame_rate.py 750 700 650 600 550 500`:

| N   | FPS  |
| --- | ---- |
| 750 | 25.9 |
| 700 | 24.8 |
| 650 | 26.0 |
| 600 | 25.1 |
| 550 | 28.7 |
| 500 | 34.1 |

Pełny limit 750 nie trzyma 30 FPS już na obecnym oknie, bez panelu bilansu. To trzeci przypadek decyzji 17 planu: przyczyną jest nowy komputer i system, a decyzję o limicie podejmuje autor.

Rozkład czasu klatki (skrypt jednorazowy: te same warunki co `tools/measure_frame_rate.py`, czasy metod okna mierzone opakowaniem, 6 s po 2.5 s rozgrzewki):

| N                                       | FPS  | klatka [ms] | `advance_frame` [ms] | mapa [ms] | 3D [ms] | wykres [ms] |
| --------------------------------------- | ---- | ----------- | -------------------- | --------- | ------- | ----------- |
| 750                                     | 27.4 | 36.5        | 9.68                 | 0.17      | 0.67    | 0.31        |
| 750, ukryta powierzchnia 3D             | 34.5 | 29.0        | 10.35                | 0.19      | -       | 0.31        |
| 750, ukryta mapa                        | 32.7 | 30.5        | 10.03                | -         | 0.69    | 0.36        |
| 750, ukryte mapa i 3D                   | 38.6 | 25.9        | 10.21                | -         | -       | 0.38        |
| 400                                     | 34.0 | 29.4        | 3.16                 | 0.15      | 0.77    | 0.28        |
| 200                                     | 37.0 | 27.0        | 1.10                 | 0.11      | 0.74    | 0.24        |
| 200, okno 1600 x 950 bez maksymalizacji | 41.8 | 23.9        | 1.17                 | 0.11      | 0.74    | 0.24        |

Wnioski:

- solver przy N = 750 liczy klatkę w około 10 ms, a metody aktualizacji paneli zajmują razem około 1 ms,
- reszta klatki, około 25 ms, to malowanie i kompozycja okna poza kodem `heat2d`. Ten koszt prawie nie zależy od siatki: przy N = 200 okno daje 37 FPS przy 1 ms solvera,
- na Windowsie przy 120 Hz (pomiar z 2026-12-10) N = 750 dawało 31.1 FPS, więc na tym komputerze ogranicza malowanie okna na Waylandzie, a nie obliczenia,
- XWayland (`QT_QPA_PLATFORM=xcb`) nie startuje, bo brakuje biblioteki systemowej `libxcb-cursor0`, więc porównania z X11 nie było.

### Pomiar z panelem bilansu, cztery panele i siedem krzywych (krok 6 planu)

2026-12-15, `make measure-fps` po zmianie `tools/measure_frame_rate.py`, który przed pomiarem zaznacza wszystkie siedem krzywych. Dwa przebiegi: `N="750 750 700 650 600 550 500"` i `N="450 400 300 200"`.

| N   | FPS        | bazowo (trzy panele) |
| --- | ---------- | -------------------- |
| 750 | 19.5, 17.7 | 21.4, 25.9           |
| 700 | 23.4       | 24.8                 |
| 650 | 23.4       | 26.0                 |
| 600 | 26.7       | 25.1                 |
| 550 | 23.4       | 28.7                 |
| 500 | 24.5       | 34.1                 |
| 450 | 26.9       | -                    |
| 400 | 24.5       | -                    |
| 300 | 27.3       | -                    |
| 200 | 26.8       | -                    |

Kryterium 16 nie przechodzi na tym komputerze przy żadnej siatce, także przy N = 200. To trzeci przypadek decyzji 17 planu, bo już pomiar bazowy dawał mniej niż 30 FPS przy N = 750, więc `GRID_NODES_FULL_LIMIT` zostaje 750 do decyzji autora.

Koszt panelu bilansu (skrypt jednorazowy w warunkach `tools/measure_frame_rate.py`, N = 750, 8 s po 2.5 s rozgrzewki, jeden przebieg na wariant):

| Wariant                                              | FPS        | `PowerBalancePanel.append` [ms] |
| ---------------------------------------------------- | ---------- | ------------------------------- |
| siedem krzywych                                      | 23.0, 21.9 | 0.37, 0.42                      |
| panel bilansu ukryty                                 | 27.7       | 0.38                            |
| dwie krzywe startowe                                 | 24.0       | 0.12                            |
| siedem krzywych, wszystkie pióra ciągłe 1 px         | 20.4       | 0.42                            |
| siedem krzywych, etykiety obu wykresów bez zawijania | 21.7       | 0.40                            |
| siedem krzywych, etykiety obu wykresów ukryte        | 22.9       | 0.40                            |

Wnioski:

- obliczenia panelu to około 0.4 ms na klatkę, a style piór, liczba krzywych i zawijanie etykiet mieszczą się w rozrzucie pomiaru (kilka FPS między przebiegami),
- panel kosztuje głównie przez to, że okno maluje drugi wykres pyqtgraph w dolnym pasie: ukrycie panelu podnosi wynik o około 5 FPS,
- przy N = 200 okno z czterema panelami daje około 27 FPS, więc obniżenie pełnego limitu siatki nie przywróci 30 FPS. Ogranicza malowanie okna na Waylandzie, opisane w pomiarze bazowym.

### Malowanie okna na Waylandzie (badanie po kroku 6)

2026-12-15, skrypty jednorazowe na obecnym kodzie (cztery panele, siedem krzywych, płytka do grzania, jeden krok na klatkę, okno zmaksymalizowane). Czasy zdarzeń mierzone przez nadpisanie `QApplication.notify`, które samo dokłada trochę narzutu.

Przyczyna: okno maluje się i składa na ekran pięć razy na jedną klatkę symulacji. Ślad jednej klatki przy N = 200 (`_on_frame` trwa 2.3 ms):

| Runda | Czas [ms] | Co maluje                                            |
| ----- | --------- | ---------------------------------------------------- |
| 1     | 12-16     | mapa ciepła, powierzchnia 3D, splittery, pasek stanu |
| 2     | 3-6       | wykres w czasie                                      |
| 3     | 3-5       | wykres bilansu                                       |
| 4     | 2-5       | wykres w czasie drugi raz, pasek stanu               |
| 5     | 2-7       | wykres bilansu drugi raz                             |

Każdą rundę poprzedza jedno odłożone wywołanie (`MetaCall`) jednej sceny pyqtgraph, w którym scena przetwarza zmienione elementy. Na Waylandzie Qt dostarcza oknu `UpdateRequest` zaraz po tym, jak cokolwiek jest brudne (log `qt.widgets.painting`: `Flushing` całego okna po każdej scenie), więc każda scena maluje się w osobnej rundzie, a każda runda składa na ekran całe okno. Rundy 4 i 5 biorą się z autoskalowania: pyqtgraph przelicza zakres osi dopiero podczas malowania (`GraphicsScene.prepareForPaint`), co zmienia krzywe (`clipToView`, przerzedzanie) i znowu brudzi scenę. Czekanie na vsync nie jest głównym kosztem: `QSurfaceFormat.setSwapInterval(0)` podnosi wynik przy N = 200 tylko z 26.4 do 29.8 FPS.

Drugi koszt to powierzchnia 3D: malowanie `GLViewWidget` trwa 6.6 ms, bo `GLSurfacePlotItem(smooth=False)` przy każdej zmianie danych rozwija siatkę do osobnych wierzchołków każdego trójkąta (`MeshData.vertexes(indexed='faces')`). Bez normalnych (`computeNormals=False`) i z kolorami w wierzchołkach `smooth=True` rysuje to samo z wierzchołków indeksowanych: zrzut panelu 3D tej samej klatki elementu z grzaniem z obiema wartościami różni się w 0 z 316 064 pikseli.

Sprawdzone warianty, N = 200, liczba rund malowania na klatkę i FPS (każdy wiersz to osobny przebieg z rozrzutem kilku FPS):

| Wariant                                                                                           | Rundy | FPS                    |
| ------------------------------------------------------------------------------------------------- | ----- | ---------------------- |
| obecny kod                                                                                        | 5     | 27.6                   |
| `swapInterval(0)`                                                                                 | 5     | 29.8                   |
| po klatce `prepareForPaint` i opróżnienie kolejki każdej sceny po kolei                           | 3     | 37.4                   |
| to samo z wyłączonym odświeżaniem viewportów wykresów na czas opróżniania                         | 2     | 36.5                   |
| odświeżanie części wizualnej i paska stanu wyłączone na czas klatki i opróżniania, potem włączone | 1     | 40.9                   |
| jak wyżej, ale bez `prepareForPaint`                                                              | 2.46  | 43.0 (z `smooth=True`) |

Wynik w warunkach `tools/measure_frame_rate.py` (bez nadpisanego `notify`), poprawki nałożone w locie na obecne okno, po dwa przebiegi przy N = 750:

| Wariant                         | N = 700 | N = 750    | N = 800 | N = 850 |
| ------------------------------- | ------- | ---------- | ------- | ------- |
| bez poprawek                    | -       | 22.2, 20.1 | -       | -       |
| jedna runda malowania na klatkę | -       | 27.1, 28.4 | -       | -       |
| `smooth=True` w powierzchni 3D  | -       | 24.7, 23.6 | -       | -       |
| obie poprawki                   | 33.2    | 32.8, 31.9 | 31.0    | 30.5    |

Rozkład klatki z obiema poprawkami przy N = 750 (z narzutem pomiaru): `_on_frame` 12-13 ms, jedna runda malowania 15 ms, z czego wykresy pyqtgraph 8.2 ms, powierzchnia 3D 0.7 ms, a reszta to składanie okna.

Wnioski:

- z obiema poprawkami kryterium 16 przechodzi przy N = 750 na tym komputerze, z zapasem około 2 FPS,
- poprawka rund jest potrzebna w całości: bez wyłączenia odświeżania na czas klatki opróżnianie kolejek maluje okno po każdej scenie, a bez `prepareForPaint` autoskalowanie dokłada drugą rundę dla wykresów,
- wynik prawie nie zależy od siatki (700 -> 33.2, 850 -> 30.5 FPS), więc dalszy zysk dałoby tańsze malowanie wykresów pyqtgraph, a nie mniejszy solver.

### Pomiar po wprowadzeniu poprawek malowania (krok 6, decyzja autora)

2026-12-15. Autor zdecydował o wprowadzeniu obu poprawek z badania wyżej. W kodzie:

- `MainWindow._on_frame` wyłącza na czas klatki odświeżanie obszaru wizualizacji (`_view_area`) i paska stanu. Po narysowaniu paneli woła `apply_scene_changes` mapy ciepła, wykresu w czasie i bilansu (`prepareForPaint` i `sendPostedEvents(scene, MetaCall)`), a na końcu, w `finally`, włącza odświeżanie z powrotem. Dzięki `finally` wyjątek w klatce nie zamrozi okna.
- `SurfacePanel` używa `GLSurfacePlotItem(computeNormals=False, smooth=True)`. Przy pierwszym malowaniu, jeszcze przed pierwszą klatką, pusta powierzchnia z `smooth=True` rzucała `AttributeError` w `GLMeshItem.parseMeshData`, bo siatka nie ma jeszcze trójkątów. Dlatego powierzchnia jest ukryta do pierwszego `update_field`. Błąd wyszedł dopiero przy wdrożeniu.

Sprawdzenia:

- Rundy malowania liczone przez nadpisane `QApplication.notify` (płytka do grzania, siedem krzywych, okno zmaksymalizowane): w ruchu 161 klatek i 161 rund, w pauzie 180 klatek i 180 rund, czyli 1.00 rundy na klatkę.
- Skrypt sprawdzenia okna z kroku 5 przechodzi 46 z 46 sprawdzeń bez błędów rysowania.
- Kryterium 2, sprawdzone zdarzeniami wysłanymi prosto do viewportu: 20.00 W w środku, 15.08 W 3 mm od krawędzi, 0.00 W po puszczeniu.
- Zrzut startu i eksport PNG wyglądają tak jak przed zmianą.
- `make check` przechodzi bez błędów.

Pomiar `make measure-fps N="700 750 800 850"` na kodzie z poprawkami, sześć serii i cztery dodatkowe przebiegi samego N = 750:

| Przebieg                 | N = 700 | N = 750                | N = 800 | N = 850 |
| ------------------------ | ------- | ---------------------- | ------- | ------- |
| 1                        | 32.5    | 27.6                   | 28.7    | 29.3    |
| 2                        | 37.2    | 35.3                   | 31.0    | 30.9    |
| 3                        | 36.9    | 31.3                   | 30.3    | 27.9    |
| 4                        | 36.7    | 33.2                   | 29.4    | 32.3    |
| 5                        | 36.8    | 32.4                   | 28.9    | 29.3    |
| 6                        | 39.6    | 32.7                   | 29.7    | 27.2    |
| tylko N = 750            | -       | 31.7, 34.2, 33.2, 34.5 | -       | -       |
| mediana                  | 36.9    | 33.0                   | 29.6    | 29.3    |
| przebiegi co najmniej 30 | 6 z 6   | 9 z 10                 | 2 z 6   | 2 z 6   |

Wnioski:

- Kryterium 16 przechodzi przy N = 750: mediana 33.0 FPS, poniżej 30 tylko pierwszy przebieg pierwszej serii (27.6).
- N = 800 i 850 są poniżej 30 FPS w większości przebiegów, więc 750 zostaje największym N co 50. `GRID_NODES_FULL_LIMIT` się nie zmienia (pierwszy przypadek decyzji 17), a jego docstring opisuje nowy pomiar.
- Rozrzut między przebiegami wynosi kilka FPS, więc do ustalenia limitu potrzeba kilku przebiegów, a nie jednego.
