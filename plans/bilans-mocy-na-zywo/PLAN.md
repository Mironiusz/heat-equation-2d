# Plan: Bilans mocy na żywo

Stan dokumentu: 2026-12-14, zaakceptowany przez autora 2026-12-14
Regulator: brak (`SEED.md` i `SHAPE.md` go nie podają)

## Cel

Dodać do okna aplikacji `heat2d` czwarty panel "Bilans mocy" z siedmioma krzywymi mocy w czasie, przełączanymi checkboxami w panelu sterowania, z bieżącymi mocami nad wykresem. Panel bierze dane z rozszerzonego `FrameResult`, który niesie składowe ciepła klatki i energię płytki na jej początku, a moce liczy czysta funkcja domenowa. Do tego testy z kryteriów 6-8, ponowny pomiar płynności i dokumentacja. Kontraktem zakresu jest [PRD.md](PRD.md). Przy okazji `make check` zaczyna działać na Linuksie (decyzje 2 i 3), bo kryterium 17 wymaga przechodzących sprawdzeń.

## Fakty

Każde ustalenie ma źródło. Surowe wyniki są w [attachments/POMIARY.md](attachments/POMIARY.md).

1. Repozytorium: gałąź `main`, czysta kopia robocza, ostatni commit `c95d689` (PRD tej inicjatywy). Katalog `plans/` jest wersjonowany, bo `.gitignore` już go nie wyklucza, a `.prettierignore` dalej wyklucza `/plans` (`git log`, `cat .gitignore .prettierignore`).
2. Komputer autora od tej inicjatywy: Linux z Waylandem (`XDG_SESSION_TYPE=wayland`), AMD Ryzen 9 9950X3D (32 wątki), dwa monitory 2560 x 1440 przy 143.87 Hz (`lscpu`, `xrandr`). Autor przestawił monitory na 144 Hz 2026-12-14. `venv/` ma Pythona 3.14.4 w `venv/bin/python` i te same wersje bibliotek, które przypina `pyproject.toml` (`pip list`).
3. `Makefile` ma `PYTHON := venv/Scripts/python.exe`, więc każdy cel `make` pada na tym komputerze (`make -n test`). Tę ścieżkę podają też `README.md` (sekcje Wymagania i Uruchomienie, bloki `powershell`) i docstring `tools/measure_frame_rate.py`.
4. Sprawdzenia wołane bezpośrednio z `venv/bin/python`: 78 testów przechodzi w 1.8 s z pokryciem 100% z gałęziami, `ruff format --check`, `mypy` i `prettier --check` przechodzą, a `ruff check .` zgłasza 2 błędy w skryptach pomiarowych pierwotnego planu: `RUF059` w `plans/rownanie-ciepla-2d/attachments/bench_solver.py:56` (nieużywane `wx`) i `RUF007` w `plans/rownanie-ciepla-2d/attachments/proto_checks.py:67` (`zip` zamiast `itertools.pairwise`).
5. Standardów `standard_*.md` nie ma na tym komputerze, bo katalog `docs/` nie istnieje. Plan opiera się na ich streszczeniu w `plans/rownanie-ciepla-2d/PLAN.md` (fakt 13) i na konwencjach obecnego kodu.
6. `FrameResult` (`heat2d/heat2d_records.py`) ma pola `energy_j`, `energy_supplied_j` i `energy_lost_j`. Tworzą go tylko dwa miejsca w `SimulationSession._build_frame` (`heat2d/heat2d_logic.py`): pozycyjnie w scenariuszu akademickim i po nazwach w scenariuszach SI. Nikt nie woła na nim `asdict`, `astuple` ani `replace` (`grep`).
7. `advance_frame` liczy moc nagrzewnicy raz na klatkę (`heater_total`), moc źródła na początku i końcu każdego kroku, a ujście trapezem z `_resolve_loss`, które woła `resolve_heat_loss_w`. Ciepło źródła i nagrzewnicy trafia do jednej sumy `supplied`. Okno stosuje zmiany na żywo w `_apply_pending` przed `advance_frame`, więc współczynniki widziane w `advance_frame` to już te obowiązujące w klatce.
8. `resolve_heat_loss_w` (`heat2d/heat2d_helpers/heat2d_helpers_domain.py`) liczy `surface` i `edges` osobno i zwraca ich sumę. Używają jej `_resolve_loss`, `test_energy_and_heat_loss` i `test_element_reaches_power_balance_at_constant_power`.
9. Pola `energy_supplied_j` i `energy_lost_j` czytają testy `test_energy_balance_holds_with_active_heater`, `test_inactive_heater_does_not_change_field`, `test_active_heater_heats_only_in_heater_mode` i `test_academic_frame_reports_error_and_fixed_unit_scale`. Kod okna ich nie czyta.
10. Okno (`heat2d/heat2d_gui/heat2d_gui_window.py`): `_build_layout` składa splitter pionowy z górnym splitterem mapa | 3D i z `TimePlotPanel` pod nim (`_SPLIT_PANELS_PLOT = (560, 390)`). Słownik `_panels` mapuje `PanelName` na widżet, a sygnał `panel_visibility_changed` woła na nim `setVisible`. `_on_frame` woła `self._time_plot.append(frame)` w każdej klatce, a `_reset_panels` przy każdej zmianie `generation`.
11. `ControlPanel` (`heat2d/heat2d_gui/heat2d_gui_controls.py`): `PanelName` ma `MAP`, `SURFACE` i `PLOT`, etykiety leżą w `_PANEL_LABELS`, a checkboxy paneli stoją w grupie "Widok" razem ze skalą kolorów. Kolejność grup: Scenariusz, Odtwarzanie, Numeryka, Materiał i płytka, Źródło elementu, Nagrzewnica, Widok, Eksport. `sync_to_session` wyszarza grupy przez `setEnabled`, co zostawia stan checkboxów bez zmian. `set_grid_limit_full` i `set_playing` naśladują użytkownika na potrzeby `tools/measure_frame_rate.py`.
12. `TimePlotPanel` (`heat2d/heat2d_gui/heat2d_gui_panels.py`): `PlotWidget` z legendą, siatką, `setClipToView(True)` i `setDownsampling(auto=True, mode="peak")`, bufor `_SeriesBuffer` z podwajaniem pojemności. `reset` czyści wykres przez `plot_item.clear()` i wraca do zakresu `[0, 1]` z autoskalowaniem.
13. Legenda pyqtgraph 0.14.0 (`pyqtgraph/graphicsItems/LegendItem.py`): kliknięcie próbki w legendzie (`ItemSample.mouseClickEvent`) przełącza widoczność krzywej, a ukryta krzywa zostaje w legendzie z ikoną przekreślonego oka. Własną klasę próbki przyjmuje parametr `sampleType`.
14. Zagnieżdżony `QSplitter` (Qt offscreen, PySide6 6.12.1): po ukryciu jednego z dwóch dzieci drugie dostaje całą szerokość, a po ukryciu obu poziomy splitter ma wysokość 0 i całą wysokość dostaje sąsiad w splitterze pionowym. Bez `setSizes` dzieci dostają 371 i 425 px z 800.
15. Prototyp [attachments/proto_balance.py](attachments/proto_balance.py) na obecnej sesji, siatka 200, wartości startowe:
    - reszta `|dE/dt - (P_d - P_o)| / max(|P_d|, |P_o|)` w pojedynczej klatce wynosi najwyżej 3.6e-11 we wszystkich przebiegach, czyli co najmniej 28 razy poniżej progu 1e-9,
    - stygnięcie, pierwsza klatka: oddana 74.103 W, z tego 71.891 W przez powierzchnie i 2.156 W przez krawędzie (kryterium 5),
    - płytka do grzania: nagrzewnica w środku daje 20.0000 W, a 3 mm od krawędzi 14.98 W (kryterium 2),
    - element przy profilu stałym: `dE/dt` w pierwszej klatce 4.99 W, a w `t = 900 s` dostarczona 5.0000 W, oddana 4.9570 W (różnica 0.86%) i `dE/dt` 0.043 W (kryterium 3),
    - stygnięcie ze zmianą stali na aluminium i grubości z 2 na 3 mm w klatce 20: `dE/dt` -72.00 W przed zmianą i -72.94 W w klatce zmiany, bez piku (kryterium 7).
16. `GRID_NODES_FULL_LIMIT = 750` zmierzono 2026-12-10 na Windowsie przy monitorze 120 Hz (docstring w `heat2d/heat2d_config.py`). Na tym komputerze pomiaru nie było. Zrzut okna z panelem OpenGL przez `QWidget.grab()` sprawdzono tylko na Windowsie (`plans/rownanie-ciepla-2d/PLAN.md`, fakt 8).
17. Dokumentacja, która mówi o trzech panelach albo o energii tylko dla testów: `README.md` (pierwszy akapit), `JAK_DZIALA_SYMULACJA.md` (opis okna pod zrzutem startowym w sekcji 2 i lista paneli w "Widok i eksport"), `heat2d/MODULE.md` (Rola modułu, odpowiedzialność `heat2d_gui_panels.py`, Summary), `heat2d/MODULE_ALGORITHM.md` (krok 5 mapy procesu, "Szczegółowa kolejność klatki" w punktach 4-6, akapit "Okno ich nie pokazuje, służą testom bilansu energii" w Diagnostyce i summary).

## Miejsce poprawki

Nie dotyczy: nowa funkcjonalność (`SHAPE.md`, sekcja Przyczyna źródłowa i historia łatek). Zmiana `Makefile` i dwóch skryptów w `plans/` dostosowuje projekt do nowego komputera i nowego `.gitignore`. Nie poprawia żadnego wyniku symulacji i nie dodaje warstwy kompensującej.

## Decyzje

Decyzje autora (2026-12-14, odpowiedzi w tym przebiegu):

1. Decyzje `[agent]` z PRD przyjęte w całości: podział dolnego pasa po połowie z przeciąganym podziałem, linia odniesienia na 0 W, kolory i style krzywych z tabeli wymagania 5, `dE/dt` z energii liczonych tymi samymi współczynnikami, grupa "Krzywe bilansu" pod checkboxami paneli, dwa miejsca po przecinku i kreska po restarcie, istniejące pola energii i `resolve_heat_loss_w` zostają jako sumy, bez wspólnego przybliżania osi czasu.
2. `Makefile` wybiera interpreter według systemu: `venv/Scripts/python.exe` na Windowsie, `venv/bin/python` na pozostałych.
3. Błędy `ruff check` w `plans/rownanie-ciepla-2d/attachments/` są poprawiane w skryptach, a `plans/` dalej podlega ruffowi. Dotyczy to też załącznika tego planu.
4. Kryterium 16 jest mierzone na tym komputerze, przy monitorach przestawionych przez autora na 144 Hz.

Decyzje agenta (każda wynika z decyzji autora, z PRD albo z faktu, opisana powodem):

5. [agent] `energy_supplied_j` i `energy_lost_j` przestają być polami i stają się właściwościami `FrameResult`: sumą ciepła ze źródła i z nagrzewnicy oraz sumą ujścia przez powierzchnie i krawędzie. Jedno źródło prawdy zamiast pól, które mogłyby się rozjechać. Testy czytają je przez atrybut, więc przechodzą bez zmian (fakt 9), a nikt nie kopiuje klatki przez `asdict` ani `replace` (fakt 6).
6. [agent] `FrameResult` dostaje `duration_s = steps * dt`, czyli czas fizyczny kroków klatki. Moc z wymagania 6 PRD wynika wtedy z samej klatki, bez pytania sesji o `dt`, które zmienia się na żywo.
7. [agent] Moce liczy czysta funkcja domenowa `resolve_power_balance`, która dla klatki bez kroków zwraca `None` (wymaganie 8). Woła ją panel bilansu, tak jak okno woła dziś `resolve_auto_color_range`. Dzięki temu obliczenie mocy ma testy jednostkowe bez okna.
8. [agent] Próg reszty z kryterium 6 odnosi się do `max(|P_d|, |P_o|)`, a nie do `|dE/dt|`, bo w równowadze `dE/dt` dąży do zera i reszta względna wobec niego traci sens. W prototypie ta reszta wynosi najwyżej 3.6e-11 (fakt 15).
9. [agent] Test kryterium 7 sprawdza też brak piku: `dE/dt` w klatce zmiany różni się od poprzedniej klatki o mniej niż 5%. W prototypie różnica wynosi 1.3%, a liczenie z różnicy `energy_j` między klatkami dałoby pik rzędu kilkunastu kW (PRD, Ryzyka).
10. [agent] `BalanceCurve` to `StrEnum` w `heat2d_records.py`, obok `ColorScaleMode`, bo dzielą go panel sterowania, panel bilansu i rekord `PowerBalance`. Kolejność wyliczenia to kolejność z tabeli wymagania 5 i obowiązuje w checkboxach, legendzie i etykiecie. Polskie etykiety i krzywe startowe leżą w `heat2d_config.py` obok `SCENARIO_LABELS`, a pióra w `heat2d_gui_panels.py`, bo są szczegółem rysowania.
11. [agent] Legenda panelu bilansu pokazuje tylko widoczne krzywe, a kliknięcie próbki w legendzie nic nie robi (własny `sampleType`). Domyślne zachowanie pyqtgraph (fakt 13) przełączałoby krzywą obok checkboxa, czyli rozjeżdżałoby stan z panelem sterowania, a PRD wyłącza przełączanie kliknięciem w legendę z zakresu. Pięć ukrytych krzywych z ikoną oka zaśmiecałoby legendę.
12. [agent] Panel bilansu dopisuje punkt do historii w każdej klatce z krokami, także gdy sam jest ukryty, tak jak wykres w czasie. `setData` woła tylko dla widocznych krzywych, a krzywa włączona checkboxem dostaje całą historię z bufora od razu. To realizuje wskazówkę z ryzyka PRD o kryterium 16 (rysować tylko widoczne krzywe).
13. [agent] Pióra: czerwień `#d62728` dla dostarczonej i jej składowych, błękit `#1f77b4` dla oddanej i jej składowych, zieleń `#2ca02c` dla `dE/dt`. Krzywe bazowe 3 px ciągłe, składowe 2 px (`Qt.PenStyle.DashLine` dla źródła i powierzchni, `Qt.PenStyle.DotLine` dla nagrzewnicy i krawędzi), `dE/dt` 1 px ciągła. Linia 0 W szara (`#808080`), przerywana, 1 px, poza legendą.
14. [agent] Kreska w etykiecie po restarcie to zwykły łącznik `-`, jak w osiach bezwymiarowych w obecnym interfejsie (`DIMENSIONLESS`).
15. [agent] `heat2d/MODULE_ALGORITHM.md` też jest aktualizowany, choć wymaganie 19 PRD go nie wymienia, bo zdanie "Okno ich nie pokazuje, służą testom bilansu energii" stanie się nieprawdziwe, a opis kolejności klatki nie obejmie energii na początku klatki.
16. [agent] `README.md` dostaje w sekcjach Wymagania i Uruchomienie Linuksa obok Windowsa, Pythona "3.13 albo nowszy" (`requires-python = ">=3.13"`, `venv/` ma 3.14.4) i polecenia bez ścieżki interpretera, jako skutek decyzji 2.
17. [agent] Procedura kryterium 16. Najpierw pomiar bazowy N = 750 na obecnym oknie (krok 1), potem pomiar N = 750 z czterema panelami i siedmioma krzywymi (krok 6).
    - Po zmianach co najmniej 30 FPS: limit zostaje, docstring `GRID_NODES_FULL_LIMIT` dostaje nowy pomiar z datą i opisem komputera.
    - Po zmianach mniej niż 30 FPS, a bazowo co najmniej 30: panel jest do poprawki, a jeśli poprawka nie wystarczy, limit spada procedurą z kroku 8 pierwotnego planu (N co 50), zgodnie z ryzykiem w PRD.
    - Już bazowo mniej niż 30 FPS: przyczyną jest nowy komputer, a nie panel, więc decyzję o limicie podejmuje autor.
18. [agent] Nowy zrzut do dokumentu objaśniającego nazywa się `img/element_bilans_rownowaga.png`.

## Zakres zmian

Nazwy w backtickach są kontraktem dla wdrożenia. Funkcje i stałe z prefiksem `_` są prywatne i mogą powstać według potrzeby, publiczne nazwy są wiążące. Publiczny interfejs pakietu zostaje jeden: `run_app`.

### Pliki w korzeniu repozytorium

- `Makefile` (decyzja 2): zamiast `PYTHON := venv/Scripts/python.exe` blok `ifeq ($(OS),Windows_NT)` z `PYTHON := venv/Scripts/python.exe` i gałęzią `else` z `PYTHON := venv/bin/python`. Cele bez zmian.
- `README.md`: decyzja 16 oraz pierwszy akapit z czterema panelami: mapa ciepła, powierzchnia 3D, wykres w czasie i bilans mocy (wymaganie 19). Bloki poleceń jako `bash` zamiast `powershell`. Tworzenie `venv/` dla obu systemów osobno, bo na tym komputerze jest tylko `python3` (`which python python3`): `python3 -m venv venv` na Linuksie, `python -m venv venv` na Windowsie. "Stan dokumentu" na datę wdrożenia.

### `plans/rownanie-ciepla-2d/attachments/` (decyzja 3)

- `bench_solver.py`: `a, b, (mx, kx, _wx) = build_2d(n, dt)` albo usunięcie nieużywanej zmiennej tak, żeby `RUF059` znikło bez zmiany wyniku skryptu.
- `proto_checks.py`: `for a, b in itertools.pairwise(errs):` z importem `itertools`.

### `heat2d/heat2d_records.py`

- `BalanceCurve(StrEnum)`: `SUPPLIED = "supplied"`, `SOURCE = "source"`, `HEATER = "heater"`, `LOST = "lost"`, `SURFACE = "surface"`, `EDGES = "edges"`, `ENERGY_RATE = "energy_rate"` (decyzja 10).
- `FrameResult`:
  - nowe pole `duration_s: float` zaraz po `steps` (decyzja 6),
  - po `energy_j` nowe pola `energy_start_j: float` (energia płytki na początku klatki, po zmianach na żywo), `heat_source_j: float`, `heat_heater_j: float`, `heat_surface_j: float`, `heat_edges_j: float` (ciepło kroków tej klatki),
  - pola `energy_supplied_j` i `energy_lost_j` zastąpione właściwościami: `heat_source_j + heat_heater_j` i `heat_surface_j + heat_edges_j` (decyzja 5),
  - docstring: w akademickim wszystkie energie i ciepła są równe 0, `duration_s` to `steps * dt` we wszystkich scenariuszach, klatka bez kroków ma `duration_s = 0`, zerowe ciepła i `energy_start_j == energy_j`.
- `PowerBalance(time: float, supplied_w: float, source_w: float, heater_w: float, lost_w: float, surface_w: float, edges_w: float, energy_rate_w: float)`, `@dataclass(frozen=True)`: moce średnie jednej klatki w W, moc oddana dodatnia, gdy ciepło płynie do otoczenia. Metoda `values() -> tuple[float, ...]` zwraca moce w kolejności `BalanceCurve`.

### `heat2d/heat2d_config.py`

- `BALANCE_CURVE_LABELS: Mapping[BalanceCurve, str]`: "Dostarczona", "Źródło elementu", "Nagrzewnica", "Oddana", "Przez powierzchnie", "Przez krawędzie", "dE/dt".
- `BALANCE_CURVES_AT_START = frozenset({BalanceCurve.SUPPLIED, BalanceCurve.LOST})` (wymaganie 9).
- `GRID_NODES_FULL_LIMIT`: wartość i docstring według decyzji 17 w kroku 6.

### `heat2d/heat2d_helpers/heat2d_helpers_domain.py`

- `resolve_heat_loss_split_w(field: np.ndarray, grid: Grid, coefficients: PlateCoefficients) -> tuple[float, float]`: ujście przez powierzchnie `suma(2h * w * (u - T_ot))` i przez krawędzie `suma(h d * l * (u - T_ot))`, w W, wzory przeniesione z `resolve_heat_loss_w`.
- `resolve_heat_loss_w`: zostaje z tą samą sygnaturą i zwraca sumę pary z `resolve_heat_loss_split_w` (decyzja 1).
- `resolve_power_balance(frame: FrameResult) -> PowerBalance | None`: `None` przy `frame.steps == 0`. Inaczej każde ciepło klatki podzielone przez `frame.duration_s`, `energy_rate_w = (frame.energy_j - frame.energy_start_j) / frame.duration_s` i `time = frame.time` (reguły domenowe PRD).

### `heat2d/heat2d_logic.py`

- `advance_frame`:
  - przed krokami `energy_start = self._resolve_energy(self._field)`, czyli współczynnikami po zmianach zastosowanych przed klatką (wymaganie 7, fakt 7),
  - cztery osobne sumy w każdym kroku: `heat_source += dt * (source_start + source_end) / 2`, `heat_heater += dt * heater_total`, `heat_surface` i `heat_edges` trapezem z pary zwracanej przez `_resolve_loss`,
  - docstring opisuje składowe i energię na początku klatki.
- `_resolve_loss(field) -> tuple[float, float]`: para z `resolve_heat_loss_split_w`, w akademickim `(0.0, 0.0)`.
- `_resolve_energy(field) -> float`: `resolve_plate_energy_j` w scenariuszach SI, 0 w akademickim.
- `current_frame`: `duration_s = 0`, zerowe ciepła, `energy_start_j` równe energii bieżącego pola.
- `_build_frame`: przyjmuje `duration_s`, energię na początku i cztery ciepła (sposób przekazania jest prywatny, np. prywatny rekord) i wypełnia nowe pola w obu gałęziach.

### `heat2d/heat2d_gui/heat2d_gui_controls.py`

- `PanelName.BALANCE = "balance"` i `_PANEL_LABELS[PanelName.BALANCE] = "Bilans mocy"`, po "Wykres w czasie" (wymaganie 1).
- Sygnał `balance_curve_toggled = Signal(object, bool)`: krzywa (`BalanceCurve`) i nowy stan.
- `_build_balance_group() -> QGroupBox`: grupa "Krzywe bilansu" dodana w `__init__` zaraz po grupie "Widok". Siedem checkboxów z `BALANCE_CURVE_LABELS` w kolejności `BalanceCurve`, zaznaczone według `BALANCE_CURVES_AT_START`, `toggled` emituje `balance_curve_toggled` (wymagania 9 i 10).
- `sync_to_session`: `self._balance_group.setEnabled(settings.plate is not None)`, więc w akademickim grupa jest wyszarzona, a stan checkboxów zostaje (wymagania 11 i 16, fakt 11).
- `set_balance_curve_checked(curve: BalanceCurve, checked: bool) -> None`: przestawia checkbox tak, jakby zrobił to użytkownik, dla `tools/measure_frame_rate.py`.
- Docstring `_build_view_group`: cztery panele.

### `heat2d/heat2d_gui/heat2d_gui_panels.py`

- `class PowerBalancePanel(QWidget)`, docstring modułu wymienia cztery panele:
  - budowa: etykieta wartości nad stosem dwóch stron (`QStackedWidget`): `pg.PlotWidget` z siatką, `setClipToView(True)` i `setDownsampling(auto=True, mode="peak")` jak w `TimePlotPanel`, oraz `QLabel` z napisem "Bilans mocy dotyczy scenariuszy SI: stygnięcia, elementu z grzaniem i płytki do grzania." (wymaganie 16), wyśrodkowany, z zawijaniem,
  - legenda z `sampleType` równym prywatnej klasie próbki, której `mouseClickEvent` tylko akceptuje zdarzenie (decyzja 11),
  - widoczność startowa krzywych z `BALANCE_CURVES_AT_START`,
  - `reset(si_scenario: bool) -> None`: czyści bufor (`_SeriesBuffer(len(BalanceCurve))`) i wykres, zakłada siedem krzywych z piórami z decyzji 13 i nazwami z `BALANCE_CURVE_LABELS`, poziomą linię 0 W (`pg.InfiniteLine(pos=0.0, angle=0)`) poza legendą, osie "t [s]" i "P [W]", zakres `[0, 1]` z autoskalowaniem, a etykietę ustawia na kreski (wymagania 4 i 14). Gdy `si_scenario` jest fałszywe, pokazuje stronę z napisem i pustą etykietę,
  - `append(frame: FrameResult) -> None`: w scenariuszu akademickim nic nie robi. Woła `resolve_power_balance(frame)`, a przy `None` nic nie robi (wymaganie 8, liczby zostają z ostatniej klatki z krokami, wymaganie 14). Inaczej dopisuje `values()` do bufora, odświeża dane widocznych krzywych i etykietę (decyzja 12),
  - `set_curve_visible(curve: BalanceCurve, visible: bool) -> None`: chowa albo pokazuje krzywą, przy pokazaniu wgrywa historię z bufora, przebudowuje legendę z widocznych krzywych w kolejności `BalanceCurve` i odświeża etykietę z ostatniego punktu (wymaganie 10),
  - etykieta: `"<etykieta>: <moc:.2f> W"` dla każdej widocznej krzywej w kolejności `BalanceCurve`, rozdzielone jak w `TimePlotPanel`, przed pierwszym punktem `"<etykieta>: -"` (wymaganie 13, decyzja 14).

### `heat2d/heat2d_gui/heat2d_gui_window.py`

- `self._balance = PowerBalancePanel()` i `PanelName.BALANCE` w `_panels`.
- `_build_layout`: dolny poziomy `QSplitter` z `self._time_plot` po lewej i `self._balance` po prawej, `_SPLIT_PLOT_BALANCE = (585, 585)` (wymaganie 2, fakt 14). Ukrycie jednego panelu daje drugiemu cały pas bez dodatkowego kodu (fakt 14).
- `_connect_controls`: `balance_curve_toggled` do `self._balance.set_curve_visible`.
- `_on_frame`: `self._balance.append(frame)` w każdej klatce, obok wykresu w czasie.
- `_reset_panels`: `self._balance.reset(not academic)`.
- Docstringi klasy i `_build_layout`: cztery panele.

### `tools/measure_frame_rate.py`

- Przed startem pomiaru `window.controls.set_balance_curve_checked(curve, True)` dla każdej `BalanceCurve`. Cztery panele są widoczne domyślnie.
- Docstringi: cztery panele i siedem krzywych bilansu, uruchomienie przez `make measure-fps N="..."` bez ścieżki interpretera.

### Testy w `tests/heat2d/`

Istniejące testy zostają bez zmian i muszą przejść (PRD, Zależności). Nowe:

- `test_heat2d_domain_units.py`:
  - `test_heat_loss_split_separates_surfaces_and_edges`: pole jednorodne 30 C na płytce z `test_energy_and_heat_loss` daje `2 * 10 * 0.008 * 10` W przez powierzchnie i `10 * 0.002 * 0.36 * 10` W przez krawędzie, a suma pary równa się `resolve_heat_loss_w`,
  - `test_power_balance_divides_frame_heat_by_duration`: klatka złożona w teście z `steps = 4`, `duration_s = 0.4` i znanymi ciepłami i energiami daje moce równe ciepło przez 0.4 s, `energy_rate_w` z różnicy energii, a `values()` w kolejności `BalanceCurve`,
  - `test_power_balance_is_none_for_frame_without_steps`.
- `test_heat2d_logic_units.py`:
  - `test_frame_splits_supplied_and_lost_heat`: płytka do grzania, siatka 41, nagrzewnica aktywna w środku: `duration_s == steps * dt`, `heat_heater_j == 20 * duration_s`, `heat_source_j == 0`, `energy_start_j` równe `energy_j` klatki sprzed kroku, a `heat_surface_j` i `heat_edges_j` sumują się do `energy_lost_j`,
  - `test_current_frame_has_no_heat_and_starts_at_its_energy`: `steps == 0`, `duration_s == 0`, ciepła równe 0, `energy_start_j == energy_j`.
- `test_heat2d_cases.py`:
  - `test_power_balance_closes_in_every_frame`, parametryzowany stygnięciem, elementem i płytką do grzania, z ustawieniami jak w `test_energy_balance_holds_with_active_heater` (siatka 60, `dt = 0.5`, tempo 5, aktywna nagrzewnica). W każdej klatce: źródło plus nagrzewnica równe dostarczonej i powierzchnie plus krawędzie równe oddanej z resztą względną najwyżej 1e-12, a `|dE/dt - (P_d - P_o)| <= 1e-9 * max(|P_d|, |P_o|)` (kryterium 6, decyzja 8),
  - `test_live_material_and_thickness_change_keeps_power_balance`: stygnięcie, kilka klatek, potem zmiana materiału na aluminium i grubości na 3 mm. W klatce zmiany bilans domyka się w tolerancji z kryterium 6, a `dE/dt` różni się od poprzedniej klatki o mniej niż 5% (kryterium 7, decyzja 9),
  - `test_frame_without_steps_has_no_power_point_and_academic_heat_is_zero`: `current_frame` i klatka z tempem mniejszym od `dt` dają `resolve_power_balance(...) is None`, a klatka akademicka z krokami ma `energy_j`, `energy_start_j` i wszystkie cztery ciepła równe 0 (kryterium 8).

### Dokumentacja

- `JAK_DZIALA_SYMULACJA.md`:
  - sekcja 2: opis okna pod zrzutem startowym mówi o czterech panelach i panelu bilansu obok wykresu w czasie, zrzut `img/plytka_do_grzania_start.png` zrobiony od nowa (wymaganie 19),
  - "Widok i eksport": lista paneli z "Bilans mocy" i nowy punkt o grupie "Krzywe bilansu" (co przełączają checkboxy, wyszarzenie w akademickim),
  - sekcja 3: nowa podsekcja "Wykres bilansu mocy" po "Wykres punktów kontrolnych", z treścią wymagania 17 i zrzutem `img/element_bilans_rownowaga.png` (wymaganie 18): element z grzaniem, profil stały, po dojściu do równowagi, wszystkie siedem krzywych. Każdy wzór w `$...$` rozpisany słowami symbol po symbolu. Liczby z tabeli modelu skupionego w PRD i z faktu 15.
- `heat2d/MODULE.md`: Rola modułu z czterema panelami, odpowiedzialności `heat2d_helpers_domain.py` (podział ujścia, moce bilansu), `heat2d_gui_controls.py` (grupa krzywych) i `heat2d_gui_panels.py` (`PowerBalancePanel`), główne rekordy (`BalanceCurve`, `PowerBalance`), Summary z nowymi polami i właściwościami `FrameResult`, bez "używane przez testy bilansu" (wymaganie 19).
- `heat2d/MODULE_ALGORITHM.md` (decyzja 15): krok 5 mapy procesu, punkty 4-6 szczegółowej kolejności klatki (energia na początku klatki, cztery sumy ciepła, panel bilansu), akapit o polach energii i lista testów w Diagnostyce i summary (bilans na klatkę z progiem z decyzji 8).
- `README.md`: jak w sekcji "Pliki w korzeniu repozytorium". Gdy krok 6 zmieni pełny limit, także wzmianki o 750 w `README.md` i `JAK_DZIALA_SYMULACJA.md`.

## Kolejność wdrożenia

1. Środowisko i pomiar bazowy. Wejście: decyzje 2-4, 16, 17. Wyjście: `Makefile`, poprawki dwóch skryptów w `plans/rownanie-ciepla-2d/attachments/`, sekcje Wymagania i Uruchomienie w `README.md`, docstring uruchomienia w `tools/measure_frame_rate.py`, wynik `make measure-fps N="750"` na obecnym oknie i sprawdzenie, że eksport PNG z obecnego okna zawiera powierzchnię 3D na Waylandzie, oba zapisane w [attachments/POMIARY.md](attachments/POMIARY.md). Sprawdzenie: `make check` przechodzi bez błędów.
2. Dane klatki. Wejście: krok 1. Wyjście: zmiany w `heat2d_records.py`, `heat2d_config.py` (bez limitu siatki), `heat2d_helpers_domain.py`, `heat2d_logic.py` oraz nowe testy w `test_heat2d_domain_units.py` i `test_heat2d_logic_units.py`. Sprawdzenie: `make check`, istniejące testy bez zmian, pokrycie części bez GUI co najmniej 95% z gałęziami.
3. Testy bilansu. Wejście: krok 2. Wyjście: trzy nowe testy w `test_heat2d_cases.py`. Sprawdzenie: `make check`, kryteria 6-8.
4. Panel i sterowanie. Wejście: krok 3. Wyjście: zmiany w `heat2d_gui_controls.py`, `heat2d_gui_panels.py`, `heat2d_gui_window.py`. Sprawdzenie: `make check`, `make run` otwiera okno z czterema panelami.
5. Sprawdzenie okna. Wejście: krok 4. Wyjście: kryteria 1-5 i 9-15 sprawdzone w działającym oknie, tak jak w pierwotnym projekcie skryptami sterującymi prawdziwym oknem (kontrolki, sygnały, QTest) i eksportem PNG, z poprawkami znalezionych błędów. Sprawdzenie: lista ręczna z Definition of Done.
6. Płynność. Wejście: kroki 1 i 5. Wyjście: zmiany w `tools/measure_frame_rate.py`, pomiar N = 750 z czterema panelami i siedmioma krzywymi w [attachments/POMIARY.md](attachments/POMIARY.md), `GRID_NODES_FULL_LIMIT` i jego docstring według decyzji 17. Sprawdzenie: kryterium 16.
7. Dokumentacja techniczna. Wejście: kroki 1-6. Wyjście: `heat2d/MODULE.md`, `heat2d/MODULE_ALGORITHM.md`, pierwszy akapit `README.md`. Sprawdzenie: `make lint` (prettier) przechodzi, treść zgodna z kodem.
8. Dokument objaśniający. Wejście: krok 7 i działająca aplikacja. Wyjście: zrzuty przez przycisk eksportu skopiowane do `img/plytka_do_grzania_start.png` i `img/element_bilans_rownowaga.png`, zmiany w `JAK_DZIALA_SYMULACJA.md`. Sprawdzenie: autor czyta nową podsekcję i akceptuje ją jako zrozumiałą (kryterium 18).
9. Odbiór. Wejście: kroki 1-8. Wyjście: `make check` bez błędów, wypełniona lista ręczna, uzupełniony Status wdrożenia, opis zmian dla autora.

## Status wdrożenia

| Krok | Stan |
| ---- | ---- |
| 1    | zrobione 2026-12-14: `make check` przechodzi, eksport PNG na Waylandzie zawiera powierzchnię 3D, pomiar bazowy N = 750 daje 21.4-25.9 FPS, czyli poniżej 30 już przed zmianą |
| 2    | zrobione 2026-12-15 |
| 3    | zrobione 2026-12-15: kryteria 6-8 przechodzą |
| 4    | zrobione 2026-12-15 |
| 5    | zrobione 2026-12-15: kryteria 1-5 i 9-15 sprawdzone skryptem na prawdziwym oknie. Poprawka spoza Zakresu zmian: etykieta wartości `TimePlotPanel` zawija się (wspólna funkcja `_join_readout` z twardymi spacjami i łącznikiem po ukośniku), bo bez tego cztery punkty kontrolne elementu rozpychały lewą połowę dolnego pasa do 676 px |
| 6    | zrobione 2026-12-15. Bez poprawek kryterium 16 nie przechodziło przy żadnej siatce, także przy N = 200 (26.8 FPS), bo na Waylandzie okno malowało się pięć razy na klatkę. To trzeci przypadek decyzji 17. Autor zdecydował o poprawce malowania spoza Zakresu zmian: jedna runda malowania na klatkę (`MainWindow._on_frame`, `apply_scene_changes` w trzech panelach pyqtgraph) i `smooth=True` w `SurfacePanel`. Po poprawce mediana N = 750 to 33.0 FPS (9 z 10 przebiegów co najmniej 30), a N = 800 to 29.6 FPS. `GRID_NODES_FULL_LIMIT` zostaje 750, a jego docstring opisuje nowy pomiar |
| 7    | zrobione 2026-12-15 |
| 8    | zrobione 2026-12-15, czeka na akceptację autora (kryterium 18) |
| 9    | `make check` bez błędów, wyniki listy ręcznej w [attachments/POMIARY.md](attachments/POMIARY.md). Otwarte: kryterium 18 |

## Definition of Done

Automatycznie (`make check` na tym komputerze):

- `ruff check` (razem z `plans/`), `ruff format --check`, `prettier --check`, `mypy` bez błędów (kryterium 17),
- wszystkie istniejące testy bez zmian i nowe testy z sekcji Testy przechodzą (kryteria 6-8),
- pokrycie `heat2d` poza `heat2d_gui/` i `__main__.py` co najmniej 95% z gałęziami.

Ręcznie, w działającej aplikacji:

- kryterium 1: start, cztery checkboxy paneli, zaznaczone tylko "Dostarczona" i "Oddana", pusty wykres i kreski,
- kryteria 2-5: płytka do grzania z nagrzewnicą w środku i przy krawędzi, element przy profilu stałym do 900 s i przy cyklu, stygnięcie z podziałem oddanej,
- kryteria 9-11: pauza, przełączanie krzywych w trakcie animacji, restart z każdej przyczyny z wymagania 15 i zmiana materiału na żywo,
- kryterium 12: scenariusz akademicki i powrót do SI,
- kryterium 13: oddana pod zerem po podniesieniu temperatury otoczenia,
- kryterium 14: ukrywanie paneli dolnego pasa,
- kryterium 15: eksport PNG z panelem bilansu,
- kryterium 16: wynik pomiaru w `attachments/POMIARY.md` i w docstringu `GRID_NODES_FULL_LIMIT`,
- kryterium 18: autor zaakceptował nową podsekcję `JAK_DZIALA_SYMULACJA.md`.

Zgodność z konwencjami kodu: brak komentarzy linijkowych, docstringi funkcji publicznych i nieoczywistych prywatnych, nazwy z prefiksami `resolve_`, `build_`, `apply_`, `fetch_` i sufiksami modułów jak w obecnym pakiecie, publiczny interfejs pakietu tylko `run_app`.

## Ryzyka

- Zrzut okna z panelem OpenGL przez `QWidget.grab()` jest sprawdzony tylko na Windowsie (fakt 16). Jeśli na Waylandzie powierzchnia 3D wyjdzie na zrzucie czarna, cierpią kryterium 15 i zrzuty do dokumentu. Krok 1 to sprawdza na obecnym oknie, a przy błędzie wdrożenie wraca do autora z wariantami (XWayland przez `QT_QPA_PLATFORM=xcb` albo zmiana eksportu).
- Pełny limit 750 pochodzi z innego komputera i systemu (fakt 16). Pomiar bazowy z kroku 1 oddziela wpływ nowego komputera od wpływu panelu (decyzja 17). Timer klatek co 16 ms i tak ogranicza animację do około 60 FPS.
- Krzywa krawędzi leży prawie płasko przy zerze, bo to 2-3% mocy oddanej. Dokładną wartość pokazuje etykieta, a osobna oś jest poza zakresem (PRD).
- Interfejs nie ma testów automatycznych, więc regresje panelu, legendy i checkboxów wychodzą dopiero w kroku 5.
- Standardów `standard_*.md` nie ma na tym komputerze (fakt 5). Jeśli zawierają regułę, której streszczenie i obecny kod nie oddają, wyjdzie to dopiero przy przeglądzie autora.
- Historia siedmiu krzywych rośnie bez limitu, około 14 MB na godzinę animacji przy 60 FPS, tak jak historia wykresu w czasie (PRD).

## Otwarte pytania

Brak blokujących. Decyzje `[agent]` z tego planu autor może zmienić przy akceptacji.

## Pliki uzupełniające

- [attachments/POMIARY.md](attachments/POMIARY.md): wyniki prototypu bilansu, sprawdzenia splittera, stan sprawdzeń przed zmianą i miejsce na pomiary płynności.
- [attachments/proto_balance.py](attachments/proto_balance.py): prototyp bilansu mocy na klatkę na obecnej sesji.
