# PRD: Deczatyzacja kodu

Stan dokumentu: 2026-12-19, na podstawie `SEED.md` i `SHAPE.md` (wywiad zamknięty). Decyzje oznaczone `[agent]` podjął agent, a autorzy projektu mogą je zmienić przy akceptacji.

## Cel biznesowy

Jakub i Rafał rozumieją każdy fragment kodu i umieją go wytłumaczyć, a ktoś z zewnątrz czyta repozytorium jak zwykły projekt dwóch studentów. Aplikacja i prezentacja działają przy tym dokładnie tak samo jak dziś.

## Problem i jego skutki

- Opis ma każda funkcja, także ta z jednym `return`. W `heat2d/` to 550 z 2921 linii. Tych kilkadziesiąt opisów, które mówią coś ważnego, ginie wśród reszty.
- Nazwy plików powtarzają ścieżkę (`heat2d/heat2d_helpers/heat2d_helpers_domain.py`), a nazwy takie jak `domain`, `records` i `builders` nie mówią, co jest w środku.
- Promień nagrzewnicy jest rozpisany w ośmiu miejscach w pięciu plikach. Tak samo wygląda każdy z 17 suwaków, więc zmiana zakresu albo dodanie suwaka wymaga znajomości całego modułu.
- Testy i komentarze odsyłają do numerów z PRD i decyzji `D-xxx`. Kto nie zna `plans/`, ten ich nie zrozumie.
- `MODULE.md` opisuje słowami to, co widać w kodzie, więc przy każdej zmianie trzeba poprawiać oba.

## Zakres

- `heat2d/`, `tests/` i `tools/`: nowy podział plików, krótsze nazwy, prostszy kod, opisy tylko tam, gdzie są potrzebne.
- Dokumenty aplikacji: `README.md`, `heat2d/MODULE.md`, `heat2d/MODULE_ALGORITHM.md`, `JAK_DZIALA_SYMULACJA.md`.
- `prezentacja/filmy/`: nazwy z aplikacji, opisy, prostszy kod.
- `prezentacja/src/`, `prezentacja/scripts/` i `prezentacja/docs/`: opisy, odwołania, nieużywany kod.
- Zapisanie nowego stylu w `README.md`.

## Poza zakresem

- Nowe funkcje i zmiany w tym, co widać w oknie. Napisy, zakresy suwaków, układ i format `simulation.toml` zostają.
- Metoda numeryczna i kolejność działań w solverze.
- Testy GUI w `make check`. Okno sprawdza jednorazowe porównanie zrzutów, a nie nowy zestaw testów `[agent]`.
- Przebudowa silnika prezentacji. Uproszczenie oznacza tam usunięcie nieużywanego kodu, a podział na moduły zostaje `[agent]`.
- Treść slajdów, `TRESC.md` i nagrywanie filmów od nowa.
- Katalog `plans/`, historia gita, wymiana bibliotek i narzędzi.

## Wymagania funkcjonalne

### Działanie bez zmian

1. Aplikacja daje te same wyniki co do bitu, te same napisy i te same komunikaty o błędach konfiguracji.
2. Przed pierwszą zmianą w kodzie powstaje wzorzec: pola i energie czterech scenariuszy, komunikaty błędów i zrzuty okna. Skrypt, który go tworzy i porównuje, leży w `plans/deczatyzacja-kodu/attachments/`.
3. Wartości oczekiwane w testach się nie zmieniają. Wolno zmienić nazwy, importy, opisy i sposób dojścia do wartości, np. `material.density` zamiast `material.density.value` `[agent]`.

### Podział plików

4. Pliki w `heat2d/` dzielą się według tematu (wybór użytkownika, 2026-12-19):

| Plik              | Co jest w środku                                                   | Skąd to przychodzi                             |
| ----------------- | ------------------------------------------------------------------ | ---------------------------------------------- |
| `settings.py`     | tabela ustawień, scenariusze, limity siatki i inne stałe           | `heat2d_config.py`, część `heat2d_records.py`  |
| `config_file.py`  | odczyt i sprawdzenie `simulation.toml`                             | `heat2d_helpers_config_file.py`                |
| `model.py`        | materiał, płytka, źródło, wynik klatki                             | `heat2d_records.py`                            |
| `grid.py`         | siatka, pole startowe, moc źródła i nagrzewnicy na węzłach         | `heat2d_helpers_builders.py`                   |
| `physics.py`      | energia, straty, granica Biota, moc źródła w czasie, błąd          | `heat2d_helpers_domain.py`                     |
| `solver.py`       | metoda Cranka-Nicolsona razem z operatorem 1D                      | `heat2d_helpers_solver.py`, część builderów    |
| `simulation.py`   | stan symulacji i liczenie klatki                                   | `heat2d_logic.py`                              |
| `gui/window.py`   | okno, pętla klatek, pasek stanu                                    | `heat2d_gui_window.py`                         |
| `gui/controls.py` | panel sterowania                                                   | `heat2d_gui_controls.py`                       |
| `gui/panels.py`   | mapa, powierzchnia 3D, dwa wykresy                                 | `heat2d_gui_panels.py`                         |
| `gui/export.py`   | zapis PNG                                                          | `heat2d_gui_export.py`                         |

5. Testy nazywają się tak jak plik, który sprawdzają, np. `test_solver.py`, a testy całych scenariuszy są w jednym osobnym pliku `[agent]`.
6. Prefiks `resolve_` znika. `build_` zostaje tylko tam, gdzie funkcja naprawdę coś składa, np. grupę kontrolek `[agent]`.

### Ustawienia

7. Każdy z 17 suwaków jest opisany w jednym wierszu tabeli w `settings.py`: sekcja i pole, podpis, zakres, klucz w TOML, jednostka, skala liniowa albo logarytmiczna i to, czy zmiana restartuje symulację (wybór użytkownika, 2026-12-19). Panel sterowania, sesja i odczyt TOML korzystają z tej tabeli.
8. Z tabeli wystają tylko granice zależne od innych ustawień: siatki, `h`, boku i środka źródła oraz osobne zakresy kroku czasu i tempa w scenariuszu akademickim. Każda taka granica jest policzona w jednym miejscu `[agent]`.
9. Komunikat o błędnym polu w `simulation.toml` ma tę samą treść co dziś, czyli `pole = wartość: oczekiwanie`.

### Pozostałe uproszczenia

10. Solver to jedna klasa, która sama przygotowuje rozkład. Konstruktor dostaje siatkę, współczynniki i krok czasu zamiast 10 parametrów `[agent]`.
11. Znika kod, z którego nic nie korzysta `[agent]`:
    - w aplikacji: `FRAME_RATE_THRESHOLD`, pole `kind` w `ScenarioSettings`, rozróżnienie `LIVE` i `NEXT_START` (kod sprawdza tylko `RESTART`), `resolve_heat_loss_w` używane tylko w testach,
    - w prezentacji: `surface.js`, `trace`, `createRod`, `hotSpot`, `drawAxes`, `faded`.
12. Źródło każdej stałej materiałowej dalej jest wymagane w `simulation.toml`, ale program po sprawdzeniu go nie przechowuje, bo nigdzie go nie pokazuje. Puste źródło dalej jest błędem i pilnuje tego `test_empty_source_is_reported`, więc sprawdzenie źródeł w teście prawdziwego pliku znika `[agent]`.
13. Ciepło klatki przechodzi przez najwyżej dwa rekordy zamiast trzech. `_FrameHeat` znika `[agent]`.

### Opisy

14. Opis zostaje tylko wtedy, gdy mówi coś, czego nie widać w kodzie: powód, wzór, jednostkę albo znak wielkości. Ma najwyżej trzy linie. Wyjątkiem jest opis metody na początku `solver.py` `[agent]`.
15. Każdy opis trzeba przeczytać przed usunięciem. Na pewno zostają powody przy: jednorazowym timerze klatek, jednym malowaniu okna na klatkę, powierzchni 3D z `smooth=True`, resecie zakresu wykresu, błędzie liczonym bez brzegu i energii na początku klatki.
16. W kodzie nie ma odwołań do PRD, kryteriów i decyzji `D-xxx`.
17. Wyjaśnienie w środku funkcji to zwykły komentarz. `style-check.mjs` przestaje zakazywać `//`, a kontrola znaków zostaje `[agent]`.
18. Linia ma najwyżej 120 znaków w Pythonie i w JavaScripcie `[agent]`.

### Dokumenty

19. `MODULE.md` znika. Do `README.md` przechodzi lista plików, po jednym zdaniu na plik, i kilka decyzji: liczenie w wątku okna, timer klatek, jedno malowanie na klatkę i szybka diagonalizacja.
20. `MODULE_ALGORITHM.md` zostaje z dwiema częściami: wyprowadzeniem modelu oraz dyskretyzacją i stabilnością. Przebieg klatki, reguły domenowe i diagnostyka znikają, bo powtarzają kod. Reguła, której nie ma ani w kodzie, ani w `JAK_DZIALA_SYMULACJA.md`, najpierw tam trafia `[agent]`.
21. `JAK_DZIALA_SYMULACJA.md` zachowuje całą treść. Zmieniają się tylko odwołania i zdania, które brzmią sztucznie `[agent]`.
22. `README.md` ma krótki fragment o stylu kodu: kiedy piszemy opis, jak nazywamy pliki i funkcje, gdzie dopisać ustawienie.
23. Z dziewięciu dokumentów poza `plans/` znika linia "Stan dokumentu". `prezentacja/docs/` zostaje, z poprawionymi nazwami i bez wzmianek o usuniętym kodzie `[agent]`.

## Przebieg pracy

Każdy etap to osobna gałąź i pull request, który wchodzi na `main` dopiero po przeczytaniu (wybór użytkownika, 2026-12-19). Czytają go obaj autorzy `[agent]`. Podział na etapy `[agent]`:

| Etap | Co zmienia                                                           | Czym sprawdzamy                                |
| ---- | -------------------------------------------------------------------- | ---------------------------------------------- |
| 1    | wzorzec, podział plików, nazwy, linie do 120 znaków                  | wzorzec, `make check`                          |
| 2    | tabela ustawień, odczyt TOML, panel sterowania                       | wzorzec, `make check`, suwaki ręcznie          |
| 3    | solver, rekordy ciepła, nieużywany kod aplikacji                     | wzorzec, `make check`, pomiar FPS              |
| 4    | opisy w aplikacji, testach i `tools/`, styl w `README.md`            | wzorzec, `make check`, czytanie                |
| 5    | dokumenty aplikacji                                                  | linki, czytanie                                |
| 6    | generatory filmów                                                    | porównanie plików JSON                         |
| 7    | silnik prezentacji, jeden nowy build `dist/`                         | `npm run lint`, porównanie zrzutów             |

Etap 1 tylko przenosi i zmienia nazwy, więc czyta się go szybko mimo dużej liczby plików. Importy w `tools/` i `prezentacja/filmy/` zmieniają się w tym samym etapie co nazwy w aplikacji.

## Kryteria akceptacji

1. Po każdym z etapów 1-4 pola, czasy, liczby kroków, energie i błędy czterech scenariuszy są co do bitu równe wzorcowi z tego samego komputera. Przebieg obejmuje zmianę materiału i grubości w trakcie oraz włączoną nagrzewnicę.
2. Po każdym z etapów 1-4 zrzuty okna są co do piksela równe wzorcowi w stanach: start, grzanie myszą, puszczony przycisk, stygnięcie, element z grzaniem, scenariusz akademicki, wszystkie aktywne suwaki przestawione i wszystkie krzywe bilansu włączone. Porównanie pomija licznik FPS i panel 3D.
3. Dla każdej zepsutej konfiguracji z testów tekst błędu jest identyczny ze wzorcem.
4. `make check` przechodzi po każdym etapie, a pokrycie `heat2d/` poza GUI wynosi co najmniej 95%.
5. Na komputerze Jakuba mediana z 6 pomiarów przy siatce 750 to co najmniej 30 FPS (`tools/measure_frame_rate.py`).
6. Ręcznie w oknie działają: obracanie powierzchni 3D, grzanie z przeciąganiem myszy, przeciąganie podziału paneli, chowanie paneli i eksport PNG.
7. Wyszukanie "PRD", "kryteri" i `D-0` w kodzie `heat2d/`, `tests/`, `tools/` i `prezentacja/` nic nie znajduje (`git grep -I`, bo w plikach filmów takie ciągi trafiają się przypadkiem). Dokumenty `.md` w `prezentacja/` mogą używać numerów z `prezentacja/docs/decisions.md`.
8. W `heat2d/` i `tests/` nie ma pliku z `heat2d_` w nazwie ani funkcji zaczynającej się od `resolve_`.
9. Zmiana zakresu, podpisu albo jednostki suwaka wymaga poprawki w jednym wierszu `settings.py`.
10. Żaden opis nie powtarza nazwy funkcji i nie opowiada jej kodu. Sprawdza to czytanie, a pomocniczo udział opisów w `heat2d/`, który powinien spaść z 19% poniżej 8% `[agent]`.
11. Żaden link w dokumentach nie prowadzi do usuniętego pliku, a `README.md` wymienia wszystkie pliki z `heat2d/`.
12. Generatory filmów dają te same pliki JSON co w repozytorium.
13. Zrzuty wszystkich 46 kroków prezentacji są takie same jak zrzuty zrobione przed etapem 7 na tym samym komputerze.
14. Obaj autorzy przeczytali i zaakceptowali każdy pull request. Każdy z nich umie powiedzieć o dowolnym pliku z `heat2d/`, co robi i dlaczego tak. Czego nie umie, to wraca do uproszczenia.

Kryteria 1 i 2 da się sprawdzić. 2026-12-19 dwa osobne przebiegi dzisiejszego kodu dały te same pola i energie oraz te same zrzuty okna w siedmiu stanach, bez ekranu, z myszą i suwakami sterowanymi skryptem.

## Reguły domenowe

Fizyka się nie zmienia, obowiązują reguły z `plans/rownanie-ciepla-2d/PRD.md` i `plans/bilans-mocy-na-zywo/PRD.md`. Nowe nazwy mają te reguły tylko inaczej rozłożyć po plikach.

- Wynik co do bitu wymaga tej samej kolejności działań. Przykład: odczyt TOML mnoży centymetry przez 0.01, więc tabela ustawień też musi mnożyć przez 0.01, a nie dzielić przez 100.
- `h` jest obcinane do granicy Biota, a źródło dociągane do płytki po każdej zmianie ustawienia płytki albo źródła, tak jak dziś.
- Zmiany ustawień działają w kolejności, w jakiej przyszły, a zmiana scenariusza kieruje następne do nowego scenariusza.
- Temperatura początkowa dalej działa od następnego startu, choć osobny rodzaj skutku znika z kodu.

## Zależności i wpływ na inne moduły

- `tools/measure_frame_rate.py` i `prezentacja/filmy/` importują moduły aplikacji. Filmy używają też prywatnych pól okna: `_heat_map._plot`, `_timer`, `_on_frame`, `_fps_label` i `_plot_item`.
- `pyproject.toml` ma długość linii, listę plików bez pokrycia i pakiety, a prettier ma szerokość 200 w dwóch plikach `.prettierrc`. Zmieniają się razem z etapem 1.
- `surface.js` zostawiła na stałe decyzja 5 z `plans/prezentacja-tresc/PLAN.md`, jako klocek na przyszłe prezentacje. Ten PRD ją odwraca, więc Rafał musi to potwierdzić.
- Na `origin/main` nie ma jeszcze `SEED.md`, `SHAPE.md` i tego dokumentu. Trzeba je wypchnąć przed pierwszym pull requestem.
- `gh` na komputerze Jakuba nie jest zalogowane. Pull requesty można otwierać w przeglądarce albo po `gh auth login`.
- Repozytorium nie ma CI, więc wynik `make check` i porównania z wzorcem trafia do opisu pull requesta.
- Etapy 6 i 7 potrzebują narzędzi, których u Jakuba nie ma: `npm ci`, przeglądarki i ffmpega z Playwrighta. Agent pyta przed pobraniem, a druga możliwość to komputer Rafała.

## Ryzyka i uwagi

- Stary styl wróci, jeśli Rafał dalej używa standardów z 2026-12-10 w swoim `CLAUDE.md`. Fragment o stylu w `README.md` pomaga tylko wtedy, gdy te standardy są wyłączone.
- Etap 1 dotyka prawie każdego pliku. Praca Rafała na `main` w tym czasie skończy się konfliktami, więc najpierw trzeba ustalić przerwę.
- Pliki zmieniają nazwę i treść, więc `git blame` pokaże głównie tę inicjatywę. Dlatego w etapie 1 przeniesienie pliku i zmiany w środku są w osobnych commitach.
- Tabela ustawień to jedno miejsce zamiast ośmiu, ale kod, który ją czyta, jest bardziej ogólny. Jeśli wiersz będzie potrzebował wyjątków dla pojedynczych suwaków, tabela przestaje być prosta i trzeba wrócić do jawnego kodu dla tych suwaków.
- Porównanie zrzutów nie widzi panelu 3D, płynności ani prawdziwej myszy na Waylandzie. To zostaje do sprawdzenia ręcznie w etapach 2-4.
- Różnica co do piksela może się też pojawić po aktualizacji Qt albo fontów, dlatego wzorzec i porównanie robi się na tym samym środowisku.
- Filmy nagrywano na Windowsie, a generatorów na Linuksie jeszcze nikt nie uruchomił. Jeśli JSON-y wyjdą inne już przed zmianami, etap 6 trzeba sprawdzić u Rafała.
- Etap 7 daje najmniej. Prezentacja już się odbyła, więc można go pominąć bez szkody dla reszty.

## Otwarte pytania

Nic nie blokuje `PLAN.md`. Przed etapem 1 trzeba ustalić z Rafałem:

1. Czy odchodzicie od standardów z 2026-12-10, także w jego `CLAUDE.md`.
2. Kiedy robi przerwę w pushach na `main` i czy czyta pull requesty.
3. Czy zgadza się usunąć `surface.js`.

Do potwierdzenia przy akceptacji zostają decyzje `[agent]`, przede wszystkim:

- podział na siedem etapów (Przebieg pracy),
- źródło stałej materiałowej wymagane w pliku, ale nieprzechowywane w programie (wymaganie 12),
- opis najwyżej na trzy linie i linie do 120 znaków (wymagania 14 i 18),
- silnik prezentacji bez przebudowy, tylko usunięcie nieużywanego kodu (Poza zakresem).

Nazwy funkcji, kolumny tabeli ustawień i dokładny podział commitów ustala `PLAN.md`.
