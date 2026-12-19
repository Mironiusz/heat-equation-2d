# Shape: Deczatyzacja kodu

Stan dokumentu: 2026-12-19, wywiad zamknięty
Regulator: seed go nie podaje. Do użytkownika poszły cel, zakres, głębokość zmian, opisy w kodzie, kolejność względem prezentacji, dokumenty i `plans/`. Resztę rozstrzygnąłem sam i oznaczyłem `[agent]`.

## Problem

Kod działa i przechodzi wszystkie sprawdzenia, ale wygląda na wygenerowany: każda funkcja ma opis, nazwy plików powtarzają ścieżkę, a testy i komentarze odsyłają do numerów z PRD (źródło: `SEED.md`). Trudno się go czyta i trudno się go nauczyć. Ma zostać mniej tekstu, krótsze nazwy i prostszy kod, który robi dokładnie to samo.

## Odbiorca i wyzwalacz

Użytkownik wybrał dwa cele naraz (2026-12-19):

- Jakub i Rafał mają rozumieć każdy fragment kodu i umieć go wytłumaczyć.
- Ktoś z zewnątrz, np. prowadzący, ma czytać repozytorium jak zwykły projekt dwóch studentów.

Wyzwalacz: prezentacja już się odbyła (źródło: użytkownik, 2026-12-19), więc można ruszyć także jej kod.

## Stan obecny

Ustalenia z repozytorium na 2026-12-19, uzupełnienie faktów z `SEED.md`:

- Docstring przy każdej funkcji, prefiksy `build_` i `resolve_`, długie nazwy plików, linie do 200 znaków i zakaz komentarzy linijkowych nie wzięły się znikąd. To "lekka wersja standardów", wybrana 2026-12-10 w `plans/rownanie-ciepla-2d/SHAPE.md`. Standardy pochodzą z innego projektu. Ta inicjatywa tamtą decyzję odwraca.
- Standardy i `CLAUDE.md`, który każe ich przestrzegać, są poza gitem (`.gitignore` wyklucza `/docs` i `/.claude`). Na komputerze Jakuba ich nie ma. Czy Rafał dalej ich używa, nie wiadomo.
- Opisy zajmują 550 z 2921 linii w `heat2d/` (19%), 141 z 837 w `prezentacja/filmy/` i 375 z 2945 w JavaScripcie prezentacji.
- 58 ze 181 funkcji w `heat2d/` zaczyna się od `build_` albo `resolve_`.
- Jedno ustawienie jest rozpisane w wielu miejscach. Promień nagrzewnicy ma osiem miejsc w pięciu plikach, nie licząc importów i pliku TOML: klucz, skutek zmiany, zakres, nazwę pola, listę kluczy TOML, odczyt z TOML, utworzenie suwaka i jego synchronizację.
- Plik `config/simulation.toml` ma 96 linii, a kod, który go czyta i sprawdza, 303.
- Konstruktor `CrankNicolsonSolver` ma 10 parametrów, które podaje mu tylko `build_crank_nicolson_solver`.
- Ciepło jednej klatki przechodzi przez trzy rekordy: `_FrameHeat`, `FrameResult` (16 pól) i `PowerBalance`.
- Kod na zapas: `resolve_heat_loss_w` wołają tylko testy, a żaden slajd nie używa `surface.js` (183 linie), `createRod`, `hotSpot`, `drawAxes` ani `faded`.
- `make check` przechodzi: 88 testów, 100% pokrycia `heat2d/` poza GUI i `__main__.py`. GUI nie ma testów.
- `prezentacja/filmy/` i `tools/` importują moduły `heat2d`, a filmy sięgają też do prywatnych pól okna (`_heat_map._plot`, `_timer`, `_on_frame`, `_fps_label`, `_plot_item`). Zmiana nazw w aplikacji psuje je od razu.
- `npm run lint` w prezentacji zgłasza błąd przy każdym komentarzu `//` (`prezentacja/scripts/style-check.mjs`).
- Na komputerze Jakuba nie ma `prezentacja/node_modules` ani przeglądarki Playwrighta, więc prezentacji nie da się tu dziś zbudować ani sprawdzić na zrzutach.

## Przyczyna źródłowa i historia łatek

Przyczyną są standardy z 2026-12-10, a nie pojedyncze pliki. Dopóki obowiązują na którymś komputerze, każda następna zmiana robiona z agentem przywróci stary styl. Samo wyczyszczenie kodu więc nie wystarczy, trzeba też zapisać nową zasadę w repozytorium.

## Najmniejszy sensowny zakres

Zakres wybrał użytkownik (2026-12-19): aplikacja z testami i `tools/`, generatory filmów, silnik prezentacji i dokumenty `.md`. Głębokość też: opisy, nazwy i uproszczenie kodu.

- Opisy: zostają tylko tam, gdzie z kodu nie widać, dlaczego coś jest zrobione. Są krótkie, reszta znika (źródło: użytkownik, 2026-12-19).
- Nazwy: pliki bez powtórzonej ścieżki, np. `heat2d_helpers_domain.py` na `domain.py`, i funkcje bez automatycznego `resolve_` i `build_` (źródło: użytkownik, 2026-12-19).
- Uproszczenie: mniej warstw i rekordów, prostsza walidacja TOML i obsługa ustawień (źródło: użytkownik, 2026-12-19). Lista kandydatów jest niżej.
- Dokumenty: `MODULE.md` znika, a jego kilka ważnych decyzji (timer klatek, jedno malowanie okna na klatkę, diagonalizacja) przechodzi do `README.md`. `MODULE_ALGORITHM.md` zostaje jako krótszy opis metody (źródło: użytkownik, 2026-12-19).
- Krótki opis nowego stylu w repozytorium, np. kilka zdań w `README.md`, żeby stary nie wrócił `[agent]`.

Kolejność `[agent]`: aplikacja razem z importami w `tools/` i filmach, dokumenty aplikacji, generatory filmów, silnik prezentacji na końcu. Aplikacja idzie pierwsza, bo ma najlepsze testy, a filmy od niej zależą.

## Poza zakresem

- Katalog `plans/`. Zostaje w repozytorium jako zapis decyzji (źródło: użytkownik, 2026-12-19). Kod przestaje się tylko do niego odwoływać.
- Historia gita. Commity i ich autorzy zostają bez zmian `[agent]`.
- Nowe funkcje i zmiany w tym, co widać w oknie: napisy, zakresy suwaków, układ, format `simulation.toml` `[agent]`.
- Metoda numeryczna. Solver liczy to samo tym samym sposobem `[agent]`.
- Treść slajdów i `TRESC.md`. Prezentacja już się odbyła, więc to zapis tego, co było pokazane `[agent]`.
- Nagrywanie filmów od nowa. Gotowe pliki w `prezentacja/src/filmy/` zostają `[agent]`.
- Wymiana bibliotek i narzędzi. Ruff, mypy, pytest i prettier zostają `[agent]`.

## Wymagania funkcjonalne

- Aplikacja zachowuje się tak samo przed zmianą i po niej: te same wyniki, te same napisy i te same komunikaty o błędnym polu w konfiguracji.
- Wartości oczekiwane w testach się nie zmieniają. W testach wolno zmienić nazwy, importy i opisy `[agent]`. Test samej funkcji, która znika, znika razem z nią, o ile to samo sprawdza inny test.
- W kodzie nie ma odwołań do PRD, kryteriów ani decyzji `D-xxx`. Jeśli za numerem stoi ważny powód, zostaje sam powód.
- Nazwy w kodzie zostają po angielsku, a komentarze, napisy i dokumenty po polsku, tak jak dziś `[agent]`.
- Krótkie wyjaśnienie wewnątrz funkcji to zwykły komentarz `#` albo `//`, więc reguła w `style-check.mjs`, która go zakazuje, znika `[agent]`.
- Długość linii spada z 200 do 120 znaków w Pythonie i JavaScripcie `[agent]`.
- Z dokumentów znikają linie "Stan dokumentu", a linki do `MODULE.md` są poprawione `[agent]`. Dokumenty w `plans/` zostają, jakie są.

## Scenariusze: wejście, przebieg, oczekiwany stan po runie

1. Ktoś otwiera repozytorium pierwszy raz. Z `README.md` wie, jak uruchomić aplikację i w którym pliku jest solver, fizyka i okno.
2. Jakub otwiera dowolny plik z `heat2d/` i tłumaczy, co robi każda funkcja, bez zaglądania do `plans/`.
3. Rafał szuka, gdzie ustawia się promień nagrzewnicy. Trafia na jedno albo dwa miejsca, a nie na osiem.
4. Użytkownik uruchamia aplikację po zmianach i przechodzi przez cztery scenariusze, nagrzewnicę, bilans mocy i eksport PNG. Nie widzi różnicy.
5. W `simulation.toml` jest ujemna przewodność. Komunikat podaje to samo pole i tę samą wartość co dziś, a okno się nie otwiera.
6. Po zmianach w silniku prezentacji zrzuty wszystkich 46 kroków są takie same jak przed nimi.

## Podważenie własnych założeń

- Czy agent może zdeczatyzować kod, który napisał agent? Opisy i nazwy tak. Zrozumienia kodu za autorów nie załatwi, a to jest jeden z dwóch celów. Dlatego zmiany idą małymi porcjami i każdą czyta i akceptuje człowiek. Fragment, którego nie umie wytłumaczyć, upraszczamy dalej `[agent]`.
- Czy chodzi o ukrycie, że pomagał model? Seed o to nie prosi, a `plans/` i historia gita zostają i to widać. Jeśli na przedmiocie trzeba zgłosić użycie takich narzędzi, ta inicjatywa tego nie zastępuje.
- Czy usunięcie opisów nie zabierze wiedzy? Może. Część opisów to wynik prawdziwego szukania błędu: timer, który wieszał okno na Windowsie, kilka malowań na klatkę na Waylandzie, błąd liczony bez brzegu, reset zakresu wykresu. Te zostają. Przed usunięciem każdy opis trzeba przeczytać, a nie kasować skryptem.
- Czy krótsze nazwy są zawsze lepsze? Nie. `domain.py` czy `records.py` dalej niewiele mówią. Liczy się, czy z nazwy widać, co jest w środku.
- Czy uproszczenie nie zepsuje GUI, skoro nie ma ono testów? To największe ryzyko. Okno da się narysować bez ekranu, więc zrzuty sprzed zmian i po nich można porównać automatycznie. Nie obejmuje to panelu 3D, który bez karty graficznej się nie rysuje, ani myszy.
- Czy "to samo działanie" da się sprawdzić dokładnie? Tak. Dwa niezależne przebiegi czterech scenariuszy (60 klatek, siatka 200, zmiana materiału i grubości w trakcie) dały co do bitu te same pola i energie. Porównanie ma sens tylko na tym samym komputerze.
- Czy warto upraszczać prezentację, która już się odbyła? Zysk jest mniejszy niż w aplikacji, a sprawdzenie trudniejsze. Użytkownik wybrał ją świadomie, więc zostaje w zakresie, ale na końcu. Jeśli zabraknie czasu, wypada bez szkody dla reszty.

## Reguły domenowe albo jawne TODO

Co uznajemy za ślad czatu `[agent]`:

| Ślad                                     | Przykład dziś                                                          | Co z nim robimy                        |
| ---------------------------------------- | ---------------------------------------------------------------------- | -------------------------------------- |
| opis powtarza nazwę                      | `scenario`: "Bieżący scenariusz."                                      | znika                                  |
| opis opowiada kod linia po linii         | `resolve_source_in_plate`, `MainWindow._render_frame`                  | znika                                  |
| opis mówi, dlaczego                      | `_schedule_next_frame`, `_apply_scene_changes`, `resolve_error_norms`  | zostaje, skrócony do jednego-dwóch zdań |
| wzór, który kod realizuje                | `heat2d_helpers_solver.py`, `build_heater_power`                       | zostaje, jeden raz                     |
| jednostka albo znak, których nie widać   | `PlateCoefficients`, kierunek mocy w `PowerBalance`                    | zostaje przy polu                      |
| numer z dokumentu procesu                | "kryterium 6", "wymagania 8-10 z PRD", `D-005`                         | znika                                  |
| nazwa powtarza ścieżkę                   | `heat2d/heat2d_gui/heat2d_gui_window.py`                               | `heat2d/gui/window.py`                 |
| warstwa albo rekord z jednym użytkownikiem | `_FrameHeat`, `build_crank_nicolson_solver` i konstruktor z 10 parametrami | łączymy z miejscem użycia              |
| kod na zapas                             | `resolve_heat_loss_w`, `surface.js`                                    | znika                                  |

Jawne TODO dla PRD:

- Docelowe nazwy i podział plików w `heat2d/` i w testach.
- Które uproszczenia wchodzą. Kandydaci: opis ustawienia w jednym miejscu zamiast w ośmiu, krótsza walidacja TOML, solver jako jedna klasa, mniej rekordów ciepła na klatkę, usunięcie kodu na zapas.
- Usunięcie `surface.js` odwraca decyzję 5 z `plans/prezentacja-tresc/PLAN.md`, według której plik miał zostać na stałe.
- Wzorzec do porównań, nagrany przed pierwszą zmianą: pola i energie czterech scenariuszy, komunikaty błędów konfiguracji, zrzuty okna bez licznika FPS i bez panelu 3D.
- Lista rzeczy do sprawdzenia ręcznie w oknie: panel 3D, nagrzewnica myszą, suwaki, eksport.
- Pomiar FPS po zmianach narzędziem `tools/measure_frame_rate.py`, co najmniej 30 przy siatce 750.
- Jak sprawdzić generatory filmów, skoro filmy nagrywa się na Windowsie Rafała. Najprościej porównać pliki JSON z liczbami.
- Co zostaje z `prezentacja/docs/`: `pokaz.md` opisuje dzień prezentacji, który już minął, a `decisions.md` traci odwołania z kodu.
- Ile skracać `JAK_DZIALA_SYMULACJA.md` (5354 słowa). Użytkownik prosił o niego jako o dokument dla człowieka, więc raczej poprawki języka niż cięcie treści.

## Uwagi o danych, wydajności i bezpieczeństwie

- Każdy nowy build prezentacji dokłada do historii gita około 30 MB (`dist/index.html`), więc `dist/` budujemy raz, na samym końcu.
- Sprawdzenie prezentacji u Jakuba wymaga `npm ci` i pobrania przeglądarki przez Playwrighta. Przed pobraniem trzeba zapytać.
- Zmiana nazw dotyka prawie każdego pliku, więc równoległa praca na `main` skończy się konfliktami.
- Danych osobowych ta zmiana nie dotyczy.

## Otwarte pytania

Nic nie blokuje PRD. Przed wdrożeniem trzeba ustalić z Rafałem:

1. Czy zgadza się odejść od standardów z 2026-12-10 i czy ma je u siebie włączone w `CLAUDE.md`. Jeśli tak, stary styl wróci przy jego następnej zmianie.
2. Kiedy nie pushuje na `main`, żeby zmiana nazw nie zderzyła się z jego pracą.
