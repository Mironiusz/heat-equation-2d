# Plan: Deczatyzacja kodu

Stan dokumentu: 2026-12-19, zaakceptowany przez autorów 2026-12-19
Regulator: brak (`SEED.md` i `SHAPE.md` go nie podają)

## Cel

Przepisać kod i dokumenty repozytorium tak, żeby autorzy umieli wytłumaczyć każdy fragment, a ktoś z zewnątrz czytał je jak zwykły projekt, bez żadnej zmiany w działaniu. Zakres ustala [PRD.md](PRD.md). Ten plan ustala to, co PRD zostawił: nazwy, kolumny tabeli ustawień, podział na commity i sposób sprawdzenia każdego etapu.

## Fakty

Sprawdzone 2026-12-19 na commicie `3091b8d`, na komputerze Jakuba. Surowe wyniki są w [attachments/POMIARY.md](attachments/POMIARY.md).

1. `make check` przechodzi: 88 testów, 100% pokrycia poza GUI. `main` jest o jeden commit przed `origin/main` (PRD).
2. Wzorzec działa. [attachments/wzorzec.py](attachments/wzorzec.py) zapisuje 400 klatek czterech scenariuszy, 893 wczytania poprawnej i zepsutej konfiguracji oraz 9 stanów okna (zrzut, wszystkie napisy, zakresy i pozycje suwaków). Dwa przebiegi dały pliki identyczne co do bajtu. Jeden trwa około 4 s.
3. Wynik co do bitu zależy od liczby wątków biblioteki BLAS. Przy innej liczbie wątków pola różnią się na ostatnich bitach, dlatego skrypt ustala ją na 8.
4. Tabela ustawień wystarcza. Prototyp [attachments/proto_ustawienia.py](attachments/proto_ustawienia.py) ma 17 wierszy, które zgadzają się z dzisiejszym oknem, zakresami, skutkami zmian i kluczami TOML. Odczyt pliku prowadzony z tabeli daje te same 893 komunikaty.
5. Ten odczyt potrzebuje dwóch wyjątków: `h`, bo jego góra zależy od materiału i grubości, oraz środka źródła, który nie ma własnego zakresu, tylko musi leżeć na płytce.
6. Jednostce wystarcza jeden przelicznik. Dla każdej pozycji każdego suwaka etykieta jest taka sama, gdy wartość dzielimy przez 0.01, jak gdy mnożymy ją przez 100.
7. `SliderRange.log_scale` nikt nie czyta. O skali decyduje klasa suwaka wybrana w panelu sterowania.
8. Po zmianie długości linii na 120 ruff sam przełamuje 23 pliki. Zostaje 66 za długich linii, głównie opisów: 45 w `heat2d/`, `tests/` i `tools/`, 21 w `prezentacja/filmy/`. Ruff ich nie zgłasza, bo reguła `E501` jest wyłączona.
9. Prettier z szerokością 120 zmienia 22 pliki JavaScriptu i żadnego dokumentu `.md`. `prettier --debug-check` potwierdza, że kod znaczy to samo. Zostaje 40 za długich linii: komentarze i napisy szablonowe.
10. Żaden slajd nie używa opcji `frame` we wzorach. Służy ona tylko do `trace`, więc razem z nim nieużywane stają się `frameAround`, `FRAME_GAP_EM`, pole `box` w `formula.js` i klasa `.trace` w `theme.css`.
11. Reguły z usuwanych części `MODULE_ALGORITHM.md` są już w kodzie albo w `JAK_DZIALA_SYMULACJA.md`, więc nic nie trzeba przenosić. `JAK_DZIALA_SYMULACJA.md` linkuje do dokumentu trzy razy, z czego dwa razy do sekcji "Wyprowadzenie modelu" i "Dyskretyzacja i stabilność". Obie zostają.
12. Instalacja pakietu wskazuje na katalog `heat2d/`, więc zmiana nazw podkatalogów nie wymaga ponownego `make install`.
13. Skrypty w `plans/*/attachments/` importują stare nazwy modułów. Po etapie 1 przestaną się uruchamiać. Mypy nie obejmuje `plans/`, a ruff rozpoznaje pakiet po plikach na dysku i chciałby przestawić te importy, dlatego `pyproject.toml` dostaje `known-first-party = ["heat2d"]` (poprawione w etapie 1).
14. Dane filmów da się policzyć na Linuksie, bez ffmpega i ekranu ([attachments/filmy_json.py](attachments/filmy_json.py)). Cztery z sześciu plików wychodzą takie same jak w repozytorium. Dwa pliki filmu `laminat` nie zgadzają się już dziś: pierwszy ma inne liczby, a drugi wcale nie powstaje, bo kontrola wymaga 60-65 tysięcy stopni, a wychodzi 66 187. Mysz trafia w cały piksel mapy, więc palnik o promieniu 2 mm staje około 0.2 mm obok punktu ze skryptu, a to zmienia wynik z 59 na 66 tysięcy stopni. Wynik zależy więc od rozmiaru mapy w oknie, czyli od komputera.
15. Opisy zajmują 18.8% linii w `heat2d/`, 9.1% w testach, 24.4% w `tools/` i 16.8% w `prezentacja/filmy/` ([attachments/opisy.py](attachments/opisy.py)). 63 opisy w `heat2d/` mają więcej niż trzy linie.
16. U Jakuba nie ma `prezentacja/node_modules`, przeglądarki Playwrighta ani logowania w `gh`. Jest node 24 i prettier z katalogu głównego.

## Decyzje

Decyzje autorów są w `SHAPE.md` i `PRD.md`. Poniższe podjął agent, a autorzy mogą je zmienić przy akceptacji.

1. [agent] Funkcje, których tabela w PRD nie przypisuje do pliku, trafiają tam, gdzie pasują tematem. Liczba kroków na klatkę, skale kolorów i włączanie nagrzewnicy przy zmianie scenariusza to przebieg symulacji, więc idą do `simulation.py`. Współczynniki równania idą do `physics.py`, a klasy `Grid` i `ProbePoint` do `grid.py`, obok funkcji, które je tworzą.
2. [agent] Nazwy `SimulationSession`, `SimulationConfigError`, `SettingKey` i `FrameResult` zostają. Mówią, czym są, a ich zmiana powiększyłaby etap 1 o setki linii bez zysku.
3. [agent] Prywatne pola okna, których używają filmy i wzorzec, zachowują nazwy: `_heat_map._plot`, `_plot_item`, `_timer`, `_on_frame`, `_fps_label`.
4. [agent] Reguła `E501` wchodzi dopiero w etapie 4, a dla filmów w etapie 6. Większość za długich linii to opisy, które i tak wtedy znikają (fakt 8).
5. [agent] Formatowanie ruffa pomija `plans/`, a sprawdzanie błędów zostaje. Inaczej zmiana długości linii przepisałaby pięć skryptów z zamkniętych inicjatyw.
6. [agent] Solver jest przebudowywany wtedy, gdy zmieniły się współczynniki równania albo krok czasu, przez zwykłe porównanie. Znika lista ustawień `_SOLVER_KEYS`, którą trzeba było pamiętać przy dodawaniu suwaka.
7. [agent] `LinearSlider`, `LogSlider` i ich klasa bazowa stają się jedną klasą `ValueSlider`, która dostaje wiersz tabeli.
8. [agent] Pliki w `prezentacja/filmy/` tracą przedrostek `filmy_`, z tego samego powodu co `heat2d_` w aplikacji.
9. [agent] W JavaScripcie razem z `trace` znika opcja `frame` i to, co jej służy (fakt 10).
10. [agent] Wzorzec okna i filmów leży w `output/`, poza gitem, bo jest ważny tylko na jednym komputerze.
11. [agent] Kryterium 12 PRD mówi o plikach JSON z repozytorium. Porównujemy zamiast tego z plikami policzonymi na tym samym komputerze przed etapem 1, bo `laminat` nie zgadza się z repozytorium już dziś (fakt 14). Dzięki temu danych filmów nie trzeba porównywać u Rafała, jak zakładał PRD. Samego filmu nie poprawiamy, bo ta inicjatywa nie zmienia działania.

## Etapy 1-5: aplikacja

Każdy etap to gałąź od aktualnego `main` i jeden pull request. Każdy commit osobno przechodzi `make check`. Następny etap zaczyna się po scaleniu poprzedniego.

Zmiana z 2026-12-19, decyzja Jakuba: następny etap może ruszyć przed scaleniem, na osobnej gałęzi odbitej od gałęzi poprzedniego. Pull requesty scalamy dalej po kolei, a poprawki z czytania wcześniejszego etapu trzeba potem wciągnąć do późniejszych gałęzi.

### Przygotowanie

1. Ustalenia z Rafałem (Otwarte pytania).
2. Wypchnięcie PRD i tego planu na `origin/main`.
3. Nagranie wzorca na `main`, przed pierwszą zmianą: `wzorzec.py zapisz output/wzorzec` i `filmy_json.py zapisz output/filmy`.
4. Sześć pomiarów FPS przy siatce 750 jako punkt odniesienia, zapisanych w `POMIARY.md`. Pomiar otwiera okno na cały ekran, więc w tym czasie nie używamy komputera.

Do końca etapu 4 nie aktualizujemy bibliotek ani fontów, bo zmieniłoby to zrzuty.

### Etap 1: pliki i nazwy (`deczatyzacja-1-pliki`)

Commity:

1. Przeniesienie plików (`git mv`) i poprawione importy, bez innych zmian.
2. Przeniesienie klas i funkcji między plikami (decyzja 1).
3. Nowe nazwy funkcji.
4. Testy: nowe nazwy plików i testy przy swoich modułach.
5. Długość linii 120: `pyproject.toml`, oba `.prettierrc`, potem sam wynik `ruff format` i prettiera.

Pliki:

| Dziś                            | Po zmianie        | Dodatkowo                                                                    |
| ------------------------------- | ----------------- | ---------------------------------------------------------------------------- |
| `heat2d_config.py`              | `settings.py`     | wyliczenia scenariuszy, ustawień, krzywych i skali kolorów z `heat2d_records.py` |
| `heat2d_records.py`             | `model.py`        | bez `Grid`, `ProbePoint` i `PlateCoefficients`                               |
| `heat2d_helpers_builders.py`    | `grid.py`         | `Grid`, `ProbePoint`                                                         |
| `heat2d_helpers_domain.py`      | `physics.py`      | `PlateCoefficients` i funkcje, które je składają                             |
| `heat2d_helpers_solver.py`      | `solver.py`       | `operator_1d`                                                                |
| `heat2d_logic.py`               | `simulation.py`   | kroki na klatkę, skale kolorów, reguła nagrzewnicy                           |
| `heat2d_helpers_config_file.py` | `config_file.py`  |                                                                              |
| `heat2d_gui/heat2d_gui_*.py`    | `gui/*.py`        |                                                                              |

Importy idą w jedną stronę: `settings`, `model`, `grid`, `physics`, `solver`, `simulation`, `gui`. `config_file` korzysta z pierwszych czterech. Katalog `heat2d_helpers/` znika.

Publiczne funkcje:

| Dziś                           | Po zmianie                | Plik          |
| ------------------------------ | ------------------------- | ------------- |
| `fetch_simulation_config`      | `load_config`             | `config_file` |
| `build_grid`                   | bez zmian                 | `grid`        |
| `_build_trapezoid_weights`     | `trapezoid_weights`       | `grid`        |
| `build_source_distribution`    | `source_distribution`     | `grid`        |
| `build_heater_power`           | `heater_power_w`          | `grid`        |
| `build_initial_field`          | `initial_field`           | `grid`        |
| `build_probe_points`           | `probe_points`            | `grid`        |
| `build_plate_coefficients`     | `plate_coefficients`      | `physics`     |
| `build_academic_coefficients`  | `academic_coefficients`   | `physics`     |
| `resolve_heat_transfer_max`    | `max_heat_transfer`       | `physics`     |
| `resolve_source_in_plate`      | `fit_source_to_plate`     | `physics`     |
| `resolve_source_power_w`       | `source_power_w`          | `physics`     |
| `resolve_exact_academic`       | `exact_academic_field`    | `physics`     |
| `resolve_error_norms`          | `error_norms`             | `physics`     |
| `resolve_plate_energy_j`       | `plate_energy_j`          | `physics`     |
| `resolve_heat_loss_split_w`    | `surface_and_edge_loss_w` | `physics`     |
| `resolve_heat_loss_w`          | `heat_loss_w`             | `physics`     |
| `resolve_power_balance`        | `power_balance`           | `physics`     |
| `resolve_over_limit`           | `is_over_limit`           | `physics`     |
| `build_operator_1d`            | `operator_1d`             | `solver`      |
| `resolve_steps_for_frame`      | `steps_for_frame`         | `simulation`  |
| `resolve_fixed_color_range`    | `fixed_color_range`       | `simulation`  |
| `resolve_auto_color_range`     | `auto_color_range`        | `simulation`  |
| `resolve_heater_mode`          | `next_heater_mode`        | `simulation`  |
| `apply_png_export`             | `save_png`                | `gui/export`  |

Funkcje prywatne tracą przedrostek tak samo: `_resolve_loss` to `_heat_loss`, `_resolve_energy` to `_energy`, `_build_frame` to `_frame`, `_resolve_positions` to `_position_count`. Funkcje składające okno (`_build_layout`, `_build_status_bar`, `_build_combo`, `_build_*_group`) zachowują `_build_`. Prywatnych funkcji odczytu TOML i `build_crank_nicolson_solver` nie ruszamy, bo przepisują je etapy 2 i 3.

Testy w `tests/heat2d/`: `test_grid.py`, `test_physics.py`, `test_solver.py` (z dwoma testami operatora), `test_simulation.py`, `test_config_file.py` i `test_scenarios.py` (dzisiejsze `test_heat2d_cases.py`). Nadal jest ich 88.

W `pyproject.toml` zmienia się też ścieżka bez pokrycia na `heat2d/gui/*` i dochodzi `exclude = ["plans/**"]` w `[tool.ruff.format]`. Importy w `tools/`, `prezentacja/filmy/` i ścieżki w `README.md` poprawiamy od razu.

Sprawdzenie: `wzorzec.py porownaj output/wzorzec`, `make check`, `filmy_json.py porownaj output/filmy`, a w katalogu `prezentacja/` `../node_modules/.bin/prettier --check .`, bo `make lint` sprawdza tylko dokumenty `.md`. W następnych etapach piszemy krótko "wzorzec" i "dane filmów".

### Etap 2: ustawienia (`deczatyzacja-2-ustawienia`)

Commity: tabela z odczytem TOML, sesja, panel sterowania.

`settings.py` dostaje tabelę `SLIDERS: Mapping[SettingKey, Slider]`. Kolejność wierszy to kolejność w oknie. Kolumny:

| Kolumna           | Znaczenie                                                                          |
| ----------------- | ---------------------------------------------------------------------------------- |
| `section`         | `scenario`, `plate`, `source` albo `heater`, czyli rekord, w którym leży wartość   |
| `field`           | nazwa pola w tym rekordzie                                                         |
| `label`           | podpis w oknie                                                                     |
| `low`, `high`     | zakres w SI                                                                        |
| `toml_key`        | klucz w `simulation.toml`                                                          |
| `unit`            | `Unit(name, to_si)`, np. `Unit("cm", 0.01)`                                        |
| `decimals`        | miejsca po przecinku w etykiecie, a `None` oznacza skalę logarytmiczną i trzy cyfry znaczące |
| `restarts`        | czy zmiana zaczyna symulację od nowa                                               |

Wiersz wygląda tak:

```python
SettingKey.HEATER_RADIUS: Slider("heater", "radius_m", "Promień", 0.002, 0.030, "radius_mm", MM, decimals=1),
```

Scenariusz, materiał i profil źródła to listy, a nie suwaki, więc są obsłużone wprost, poza tabelą.

Granice zależne od innych ustawień, każda w jednym miejscu:

| Granica                                          | Gdzie                                                         |
| ------------------------------------------------ | ------------------------------------------------------------- |
| krok czasu i tempo w akademickim, siatka         | `settings.slider_range(key, scenario, full_grid)`             |
| `h`                                              | `physics.max_heat_transfer`                                   |
| bok i środek źródła                              | `physics.max_source_size`, `physics.source_center_range`      |
| wszystkie razem, dla bieżącego stanu             | `SimulationSession.slider_range(key, full_grid)`              |

`fit_source_to_plate` korzysta z tych samych dwóch funkcji co panel.

Zmiany w plikach:

- `config_file.py`: pola płytki, źródła i nagrzewnicy czyta wspólna funkcja po wierszach tabeli. Osobno zostają `h` i środek źródła (fakt 5), siatka, bo jest liczbą całkowitą, oraz klucze akademickie bez `_s`. Dla `h` i środka źródła wzorem jest prototyp. Klucze dozwolone w pliku wynikają z tabeli. Wartość z pliku jest mnożona przez `to_si`, tak jak dziś.
- `simulation.py`: znikają `_SCENARIO_FIELDS`, `_PLATE_FIELDS`, `_SOURCE_FIELDS`, `_HEATER_FIELDS`, `_SOLVER_KEYS` (decyzja 6). Restart wynika z `restarts` albo ze zmiany scenariusza.
- `gui/controls.py`: grupy płytki, źródła i nagrzewnicy dodają suwaki w pętli po wierszach swojej sekcji, a `sync_to_session` ustawia wszystkie w jednej pętli. Zostaje jedna klasa `ValueSlider` (decyzja 7).
- Znikają `CHANGE_EFFECTS`, `ChangeEffect`, stałe `*_RANGE`, `*_RANGES` i `SliderRange.log_scale`. `SliderRange` zmienia nazwę na `Range`.

Nowy plik `test_settings.py` sprawdza `slider_range` (akademicki, pełny limit siatki), a w `test_simulation.py` dochodzi test granic zależnych od płytki. Poza tym testy się nie zmieniają.

Sprawdzenie: wzorzec, `make check`, dane filmów, ręcznie każdy suwak, przełączenie limitu siatki w obie strony i przejście przez cztery scenariusze.

### Etap 3: solver i rekordy (`deczatyzacja-3-solver`)

Commity: solver, ciepło klatki, nieużywany kod.

- `solver.py`: `CrankNicolsonSolver(grid, coefficients, time_step)` sam liczy rozkład w konstruktorze. Znika `build_crank_nicolson_solver`, a testy wołają konstruktor. Kolejność działań zostaje bez zmian, bo wzorzec porównuje bity.
- `simulation.py`: znika `_FrameHeat`. `_frame(steps, energy_start, source, heater, surface, edges)` składa `FrameResult` jednym wywołaniem dla obu rodzajów scenariuszy. Zostają dwa rekordy: `FrameResult` i `PowerBalance`.
- `physics.py`: `academic_coefficients()` staje się stałą `ACADEMIC_COEFFICIENTS`. Znika `heat_loss_w`, a testy dodają parę z `surface_and_edge_loss_w`.
- `settings.py`, `model.py`: znikają `FRAME_RATE_THRESHOLD`, pole `kind` w `ScenarioSettings` i `SourcedValue`. Stałe w `Material` są zwykłymi liczbami, a `config_file.py` dalej wymaga niepustego źródła i go nie przechowuje.
- Testy i `prezentacja/filmy/` przechodzą z `material.density.value` na `material.density`. Z testu prawdziwego pliku znika sprawdzenie źródeł (wymaganie 12 PRD).

Sprawdzenie: wzorzec, `make check`, dane filmów, sześć pomiarów FPS przy siatce 750 (mediana co najmniej 30).

### Etap 4: opisy (`deczatyzacja-4-opisy`)

Commity: `heat2d/` bez GUI, `heat2d/gui/`, testy i `tools/`, `E501` ze stylem w `README.md`.

Każdy opis czytamy przed usunięciem. Opis funkcji albo klasy to docstring, wszystko inne to komentarz `#`. Zostają:

| Miejsce                              | Co mówi opis                                                                       |
| ------------------------------------ | ---------------------------------------------------------------------------------- |
| `gui/window.py`, następna klatka     | jednorazowy timer, bo cykliczny zawieszał okno na Windowsie                        |
| `gui/window.py`, `_on_frame`         | zamrożenie paneli daje jedno malowanie na klatkę na Waylandzie                     |
| `gui/panels.py`, zmiany sceny        | dlaczego wołamy `prepareForPaint` i wysyłamy zdarzenia od razu                     |
| `gui/panels.py`, powierzchnia 3D     | po co `smooth=True` i ukrycie do pierwszych danych                                 |
| `gui/panels.py`, `reset` wykresu     | stary zakres osi zostawiałby pustą krzywą                                          |
| `gui/panels.py`, etykieta wartości   | twarde spacje, żeby nie rozdzielić liczby i jednostki                              |
| `gui/panels.py`, legenda bilansu     | kliknięcie nic nie robi, bo widocznością rządzą checkboxy                          |
| `gui/controls.py`, `ValueSlider`     | krok suwaka liniowego to najmniejsza zmiana widoczna w etykiecie                   |
| `simulation.py`, `advance_frame`     | energia na początku klatki liczona współczynnikami po zmianach na żywo             |
| `simulation.py`, `steps_for_frame`   | reszta przechodzi na następną klatkę, tolerancja na zaokrąglenia                   |
| `simulation.py`, `apply_changes`     | kolejność zmian ma znaczenie, bo scenariusz kieruje następne do siebie             |
| `simulation.py`, `fixed_color_range` | skala tylko się rozszerza                                                          |
| `physics.py`, `error_norms`          | brzeg pominięty, bo ma zadane 0 i rozcieńczałby RMS                                |
| `physics.py`, `PlateCoefficients`    | wzór i jednostka przy każdym polu                                                  |
| `physics.py`, `max_heat_transfer`    | granica Biota                                                                      |
| `model.py`, `PowerBalance`           | moc oddana dodatnia, gdy ciepło płynie z płytki                                    |
| `model.py`, `Material`               | przewodność w poprzek służy tylko do liczby Biota                                  |
| `grid.py`, `heater_power_w`          | wzór na wagę i normalizację po nieskończonej siatce                                |
| `solver.py`, początek pliku          | opis metody, może mieć więcej niż trzy linie                                       |
| `solver.py`, `_solve`                | dlaczego jeden kierunek liczy macierz rzadka, a drugi gęsta                        |
| `settings.py`, `GRID_NODES_FULL_LIMIT` | skąd 750, kiedy i czym zmierzone                                                 |
| `tools/measure_frame_rate.py`        | wspólny kontekst OpenGL dla kolejnych okien                                        |

Gdy przy czytaniu wyjdzie inny opis, który mówi "dlaczego", też zostaje. Testy zachowują opis tylko tam, gdzie nazwa nie mówi, skąd wzięła się liczba albo tolerancja. Znikają z nich numery kryteriów.

`README.md` dostaje sekcję "Styl kodu": opis piszemy tylko wtedy, gdy mówi coś, czego nie widać w kodzie, pliki nazywamy od tematu bez powtarzania katalogu, funkcje od tego, co zwracają albo robią, nowy suwak to klucz w `SettingKey`, wiersz w `SLIDERS` i pole w rekordzie, a linia ma do 120 znaków.

Reguła `E501` wchodzi do `select`, z wyjątkiem dla `plans/**` na stałe i dla `prezentacja/filmy/**` do etapu 6.

Sprawdzenie: wzorzec, `make check`, `opisy.py` (poniżej 8% w `heat2d/`, dłuższe niż trzy linie tylko na początku `solver.py`), sześć pomiarów FPS, lista ręczna z kryterium 6 PRD i czytanie przez obu autorów.

### Etap 5: dokumenty aplikacji (`deczatyzacja-5-dokumenty`)

- `heat2d/MODULE.md`: usunięty. Do `README.md` przechodzi lista plików `heat2d/` po jednym zdaniu i cztery decyzje: liczenie w wątku okna, jednorazowy timer, jedno malowanie na klatkę, szybka diagonalizacja.
- `heat2d/MODULE_ALGORITHM.md`: zostają "Wyprowadzenie modelu" i "Dyskretyzacja i stabilność", z tymi samymi nagłówkami, bo prowadzą do nich odsyłacze (fakt 11). Symbole z "Pojęć domenowych", których używają wzory, dostają krótką listę na początku.
- `JAK_DZIALA_SYMULACJA.md`: treść zostaje, poprawiamy zdania, które brzmią sztucznie. Zmianę zatwierdza autor zdanie po zdaniu w pull requeście.
- `README.md`: odsyłacz do `MODULE.md` znika, ścieżki wskazują nowe pliki.
- Linia "Stan dokumentu" znika z tych trzech dokumentów i z pięciu w `prezentacja/`: `README.md`, `TRESC.md` i trzech w `docs/`. Dziewiąty to usuwany `MODULE.md`.

Sprawdzenie: `make lint`, każdy odsyłacz prowadzi do istniejącego pliku i nagłówka, lista plików w `README.md` zgadza się z `ls heat2d heat2d/gui`, czytanie.

## Etapy 6-7: prezentacja

### Etap 6: generatory filmów (`deczatyzacja-6-filmy`)

Commity: nazwy plików i funkcji, uproszczenie z opisami i `E501`.

- Pliki: `aplikacja.py`, `encoder.py`, `palnik.py`, `panele.py`, `program.py`, `zjawisko.py`, a `filmy_solver.py` to `sesja.py`, bo daje sesję i obraz pola, a nie solver.
- Funkcje: `resolve_ffmpeg` to `find_ffmpeg`, `resolve_mark_s` to `film_second`, `build_session` to `start_session`, `build_heat_image` i `build_heat_row` to `heat_image` i `heat_row`, `build_heater_path` to `heater_path`, a pozostałe `build_*` i `_resolve_*` tracą przedrostek tak samo.
- Opisy według reguł z etapu 4. Zostają powody: ukryty licznik FPS, zatrzymany timer okna, osie ustawione na sztywno, palnik od drugiej klatki.
- Nazwy plików poprawiamy też w `prezentacja/docs/`.

Nazwy `RENDERERS`, `FilmWriter`, `compose_panels` i `ApplicationRecorder` zostają, bo podmienia je `filmy_json.py`.

Sprawdzenie: dane filmów i `make check`. Samego zapisu wideo to nie obejmuje. Dlatego jeden film (`make films FILMS=aplikacja`) nagrywa się u Rafała albo u Jakuba po pobraniu ffmpega, na co agent pyta o zgodę. Nagranie nie trafia do repozytorium.

### Etap 7: silnik prezentacji (`deczatyzacja-7-prezentacja`)

Przed startem agent pyta o zgodę na `npm ci` i `npx playwright install chromium` w `prezentacja/`.

1. Na `main`, przed zmianami: `npm run lint`, bo etap 1 formatuje prettierem 3.10.2 z katalogu głównego, a `prezentacja/` ma własny 3.9.9. Potem `npm run build`, `npm run snapshots`, katalog `snapshots/` skopiowany do `output/`. Potem `git restore prezentacja/dist`.
2. Nieużywany kod: `surface.js`, `trace` z opcją `frame` (decyzja 9), `createRod`, `hotSpot`, `drawAxes`, `faded`.
3. Opisy, odwołania `D-xxx`, linie do 120 znaków. Długie napisy szablonowe łamiemy tylko wewnątrz `${...}`, a wzory LaTeX sklejamy z części, żeby wynik był taki sam.
4. `style-check.mjs`: znika zakaz `//` i odwołania do standardów spoza repozytorium, kontrola znaków zostaje.
5. Dokumenty: `README.md` i `docs/conventions.md` bez usuniętych funkcji, w `docs/decisions.md` przy D-008 jedno zdanie, że powierzchnia 3D na żywo została usunięta.
6. Na końcu, w osobnym commicie, jeden `npm run build` i `npm run pdf`. Każdy build dokłada do historii około 30 MB.

Sprawdzenie: `npm run lint`, `npm run snapshots` bez błędów, `diff -r` starych i nowych zrzutów pokazuje 46 takich samych plików.

Etap można pominąć bez szkody dla reszty. W `prezentacja/src/` i `prezentacja/scripts/` zostają wtedy odwołania `D-xxx`, nieużywany kod i 40 za długich linii, więc wymagania 11 i 16-18 PRD nie są spełnione dla JavaScriptu.

## Opis pull requesta

1. Co się zmieniło, w kilku zdaniach.
2. Wynik `make check` i porównań z tabeli w "Definition of Done", a w etapach 3 i 4 także pomiary FPS.
3. Lista plików w kolejności do czytania.

Pull request scala się, gdy obaj autorzy go przeczytali. Przy każdym pliku czytający odpowiada sobie, co plik robi i dlaczego tak. Fragment, którego nie umie wytłumaczyć, wraca do uproszczenia w tym samym pull requeście.

## Status wdrożenia

| Etap           | Stan                                                                             |
| -------------- | -------------------------------------------------------------------------------- |
| Przygotowanie  | wzorzec, dane filmów i FPS z `main` zapisane 2026-12-19                          |
| 1 pliki        | zrobione 2026-12-19, wszystkie porównania bez różnic, czeka na przeczytanie      |
| 2 ustawienia   | zrobione 2026-12-19 na gałęzi od etapu 1, porównania bez różnic, nieprzeczytane  |
| 3 solver       | zrobione 2026-12-19 na gałęzi od etapu 2, porównania bez różnic, FPS 34.0, nieprzeczytane |
| 4 opisy        | zrobione 2026-12-19 na gałęzi od etapu 3, opisy 5.9%, kod bez zmian, FPS 32.1, nieprzeczytane |
| 5 dokumenty    | zrobione 2026-12-20 na gałęzi od etapu 4, odsyłacze i lista plików sprawdzone, nieprzeczytane |
| 6 filmy        | zrobione 2026-12-20 na gałęzi od etapu 5, dane, klatki i próbne nagranie `materialy` bez różnic, nieprzeczytane |
| 7 prezentacja  | zrobione 2026-12-20 na gałęzi od etapu 6, zrzuty, HTML slajdów i PDF-y bez różnic, nieprzeczytane |

## Definition of Done

| Kryterium PRD                    | Czym sprawdzone                                                    | Po etapie  |
| -------------------------------- | ------------------------------------------------------------------ | ---------- |
| 1, 2, 3: wyniki, okno, komunikaty | `wzorzec.py porownaj output/wzorzec` kończy się "Bez różnic."     | 1, 2, 3, 4 |
| 4: sprawdzenia i pokrycie        | `make check`                                                       | każdym     |
| 5: płynność                      | `make measure-fps N="750"`, mediana z 6                            | 3, 4       |
| 6: 3D, mysz, podział i chowanie paneli, eksport | ręcznie w oknie                                     | 2, 3, 4    |
| 7: brak odwołań                  | pierwsze polecenie pod tabelą nic nie znajduje                     | 4 (aplikacja), 7 |
| 8: nazwy                         | dwa następne polecenia nic nie znajdują                            | 1          |
| 9: suwak w jednym wierszu        | próbna zmiana zakresu i podpisu jednego suwaka, bez commita        | 2          |
| 10: opisy                        | `opisy.py` i czytanie                                              | 4          |
| 11: odsyłacze                    | sprawdzenie linków i listy plików                                  | 5          |
| 12: dane filmów                  | `filmy_json.py porownaj output/filmy` (decyzja 11)                 | 1, 2, 3, 6 |
| 13: zrzuty slajdów               | `diff -r`                                                          | 7          |
| 14: zrozumienie                  | pull request przeczytany przez obu autorów                         | każdym     |

```bash
git grep -InE "PRD|kryteri|D-0" -- heat2d tests tools prezentacja ':!*.md' ':!prezentacja/dist'
git grep -nE "def _?resolve_" -- heat2d tests
git ls-files heat2d tests | grep heat2d_
```

W pierwszym wyłączony jest też `prezentacja/dist/`, bo w zakodowanych filmach takie ciągi trafiają się przypadkiem.

## Ryzyka

- Wzorzec nie widzi panelu 3D, płynności ani prawdziwej myszy na Waylandzie. Zostają lista ręczna i pomiar FPS.
- Wzorzec wykrywa też zmianę kolejności tworzenia kontrolek, nawet gdy okno wygląda tak samo. Wtedy rozstrzygają zrzuty PNG, a wzorzec nagrywa się od nowa dopiero po sprawdzeniu, że to jedyna różnica.
- Wzorzec wczytuje po jednym zepsutym polu. Gdy w pliku są dwa błędy naraz, po etapie 2 program może zgłosić najpierw ten drugi. Treść komunikatu się nie zmienia.
- Film `laminat` nagrany na innym komputerze niż ten, na którym powstał, może nie przejść własnej kontroli (fakt 14). Dotyczy to dzisiejszego kodu i wyjdzie dopiero przy nagrywaniu od nowa.
- Wyniki FPS wahają się o kilka klatek między przebiegami, a poprzednia mediana przy 750 to 33. Jeśli wynik spadnie poniżej 30, najpierw powtarzamy pomiar na `main`.
- Poprawka Rafała na `main` w trakcie etapu oznacza konflikty. W etapie 1 taką poprawkę nanosimy ręcznie w nowym pliku.
- Stary styl wróci, jeśli standardy z 2026-12-10 zostaną włączone na którymś komputerze (PRD, Ryzyka).

## Otwarte pytania

Plan można zaakceptować bez odpowiedzi, ale etap 1 na nie czeka. Do ustalenia z Rafałem:

1. Czy odchodzi od standardów z 2026-12-10, także w swoim `CLAUDE.md`.
2. Kiedy robi przerwę w pushach na `main` i czy czyta pull requesty.
3. Czy zgadza się usunąć `surface.js` (potrzebne dopiero w etapie 7). Zgodził się 2026-12-19.

## Pliki uzupełniające

- [attachments/wzorzec.py](attachments/wzorzec.py): nagranie i porównanie wzorca, działa na starych i nowych nazwach.
- [attachments/filmy_json.py](attachments/filmy_json.py): dane filmów bez nagrywania, zapis i porównanie.
- [attachments/opisy.py](attachments/opisy.py): udział opisów i lista za długich.
- [attachments/proto_ustawienia.py](attachments/proto_ustawienia.py): prototyp tabeli ustawień, działa tylko przed etapem 1.
- [attachments/POMIARY.md](attachments/POMIARY.md): wyniki z 2026-12-19 i miejsce na pomiary z wdrożenia.
