# HEAT2D

Stan dokumentu: 2026-12-15

## Rola modułu

`heat2d` to cała aplikacja projektu: okno PySide6 z symulacją nieustalonego równania ciepła w płaskiej płytce, liczoną metodą Cranka-Nicolsona i pokazywaną na żywo w czterech panelach: mapie ciepła, powierzchni 3D, wykresie w czasie i bilansie mocy. Moduł wczytuje konfigurację, trzyma stan jednej sesji symulacji, liczy klatki, rysuje je i zapisuje zrzuty PNG.

Moduł nie zapisuje pola temperatury do pliku, nie nagrywa animacji, nie rozwiązuje stanu ustalonego osobnym solverem i nie ma trwałego stanu między uruchomieniami.

## Publiczny interfejs

`heat2d/__init__.py` eksportuje jedynie entrypoint `run_app(config_path: Path = DEFAULT_CONFIG_PATH) -> int`. Funkcja tworzy `QApplication`, wczytuje konfigurację, otwiera okno i zwraca kod wyjścia pętli Qt albo 1 przy błędnej konfiguracji. `python -m heat2d` (`heat2d/__main__.py`) woła `run_app()` i przekazuje kod do `SystemExit`.

Narzędzie `tools/measure_frame_rate.py` sięga dodatkowo do `MainWindow` z `heat2d_gui/heat2d_gui_window.py` (`session`, `controls`, `queue_changes`, sygnał `frame_rendered`) i do metod `ControlPanel`, które naśladują użytkownika (`set_grid_limit_full`, `set_playing`, `set_balance_curve_checked`), bo mierzy FPS prawdziwego okna. To jedyny użytkownik tych elementów spoza modułu.

## Wejścia i wyjścia techniczne

Wejścia:

- `config/simulation.toml` - tabela pięciu materiałów (każda stała ze źródłem), wartości startowe czterech scenariuszy i nagrzewnicy,
- mysz na mapie ciepła - pozycja i stan lewego przycisku dla nagrzewnicy,
- kontrolki panelu sterowania.

Zapis:

- `output/` - zrzuty PNG całego okna, katalog zakładany przy pierwszym zapisie i ignorowany przez git,
- stderr - tekst błędu konfiguracji przy nieudanym starcie.

## Tryby pracy

- Scenariusz akademicki - bezwymiarowy kwadrat z zerową temperaturą na brzegu, wykres błędu względem rozwiązania dokładnego zamiast punktów kontrolnych, napis o scenariuszach SI zamiast wykresu bilansu, kontrolki płytki, źródła, nagrzewnicy i krzywych bilansu wyszarzone.
- Scenariusze SI (stygnięcie płytki, element z grzaniem, płytka do grzania) - płytka w jednostkach SI z materiałem z tabeli, warunkiem Robina na krawędziach i ujściem ciepła przez obie powierzchnie. Tylko element z grzaniem ma źródło.
- Tryb nagrzewnicy - działa w scenariuszach SI, włącza się sam przy wejściu do płytki do grzania i wyłącza przy wyjściu z niej. Przytrzymanie lewego przycisku na mapie grzeje płytkę w kole pod kursorem, a przesuwanie widoku mapy myszą jest wtedy wyłączone.
- Limit siatki - 200 węzłów na dłuższym boku albo pełny limit `GRID_NODES_FULL_LIMIT`, wyznaczony pomiarem `tools/measure_frame_rate.py`.
- Skala kolorów - stała (domyślna, tylko się rozszerza) albo automatyczna (min i max bieżącej klatki).
- Krzywe bilansu - siedem checkboxów, po starcie zaznaczone tylko moc dostarczona i oddana. Stan checkboxów, jak tryb skali kolorów, nie zmienia się przy restarcie ani przy zmianie scenariusza.

## Struktura plików

```text
heat2d/
  __init__.py
  __main__.py
  heat2d_config.py
  heat2d_records.py
  heat2d_logic.py
  heat2d_helpers/
    __init__.py
    heat2d_helpers_config_file.py
    heat2d_helpers_builders.py
    heat2d_helpers_solver.py
    heat2d_helpers_domain.py
  heat2d_gui/
    __init__.py
    heat2d_gui_window.py
    heat2d_gui_controls.py
    heat2d_gui_panels.py
    heat2d_gui_export.py
  MODULE.md
  MODULE_ALGORITHM.md
tools/
  measure_frame_rate.py
tests/heat2d/
  conftest.py
  test_heat2d_config_file_units.py
  test_heat2d_builders_units.py
  test_heat2d_solver_units.py
  test_heat2d_domain_units.py
  test_heat2d_logic_units.py
  test_heat2d_cases.py
```

## Odpowiedzialności plików

`__init__.py` - eksport `run_app` i nic więcej.

`__main__.py` - uruchomienie `python -m heat2d`.

`heat2d_config.py` - stałe polityki: ścieżki, scenariusz startowy, polskie nazwy scenariuszy i krzywych bilansu, krzywe widoczne po starcie, zegar klatek, limity siatki, granica Biota, szerokość Gaussa nagrzewnicy, parametry skal kolorów, punkty kontrolne, skutek zmiany każdego ustawienia i zakresy wszystkich suwaków. Wartości startowe scenariuszy tu nie leżą.

`heat2d_records.py` - typowany model danych: enumy (scenariusz, profil źródła, rodzaj temperatury granicznej, tryb skali, krzywa bilansu, skutek zmiany, klucz ustawienia) i zamrożone rekordy konfiguracji, siatki, współczynników równania, wyniku klatki i bilansu mocy klatki.

`heat2d_logic.py` - `SimulationSession`, jedyne miejsce stanu symulacji. Trzyma ustawienia każdego scenariusza osobno, bieżące pole, czas, licznik reszty kroków i solver, stosuje zmiany ustawień (restart, przebudowa solvera albo tylko zapamiętanie) i składa `FrameResult` każdej klatki, razem z energią płytki na początku klatki i ciepłem kroków rozbitym na źródło, nagrzewnicę, powierzchnie i krawędzie.

`heat2d_helpers/heat2d_helpers_config_file.py` - jedyne miejsce, które zna format `config/simulation.toml`: ścisłe klucze, przeliczenie cm i mm na m, walidacja zakresów i `SimulationConfigError` ze ścieżką pola i wartością.

`heat2d_helpers/heat2d_helpers_builders.py` - rzutowanie ustawień na węzły siatki: siatka z wagami trapezowymi, współczynniki równania, operatory sztywności 1D, rozkład mocy źródła i nagrzewnicy, pole startowe i punkty kontrolne. Bez decyzji domenowych.

`heat2d_helpers/heat2d_helpers_solver.py` - `CrankNicolsonSolver` i jego builder: rozkład układu Cranka-Nicolsona na dwa uogólnione problemy własne 1D i krok czasu przez mnożenia macierzy. Nie wie nic o Qt ani o scenariuszach.

`heat2d_helpers/heat2d_helpers_domain.py` - czyste reguły domenowe bez stanu: granica `h` z liczby Biota, dociąganie źródła do płytki, profil mocy źródła, liczba kroków na klatkę, rozwiązanie dokładne i błąd, energia, moc oddawana osobno przez powierzchnie i krawędzie, moce bilansu klatki (`resolve_power_balance`), ostrzeżenie o temperaturze granicznej, obie skale kolorów i reguła trybu nagrzewnicy przy zmianie scenariusza.

`heat2d_gui/heat2d_gui_window.py` - `run_app` i `MainWindow`: układ okna (mapa i 3D u góry, wykres w czasie i bilans mocy w dolnym pasie, każda para we własnym splitterze), timer klatek z jedną rundą malowania okna na klatkę, kolejka zmian ustawień stosowana na początku klatki, pasek stanu (ostrzeżenie, czas, kroki na klatkę, FPS, maksimum) i eksport.

`heat2d_gui/heat2d_gui_controls.py` - `ControlPanel` z suwakami liniowymi i logarytmicznymi w jednostkach wyświetlania, wysyła zmiany jako pary klucz-wartość w SI i odbija stan sesji (wartości, dynamiczne zakresy, wyszarzenie). Grupa "Krzywe bilansu" wysyła przełączenie krzywej sygnałem `balance_curve_toggled` prosto do panelu bilansu, bez udziału sesji.

`heat2d_gui/heat2d_gui_panels.py` - cztery panele wizualizacji: `HeatMapPanel` (mapa ciepła, pasek kolorów, koło nagrzewnicy i obsługa myszy), `SurfacePanel` (powierzchnia 3D przerzedzona do 200 węzłów na bok, ukryta do pierwszych danych), `TimePlotPanel` (punkty kontrolne albo błąd w skali logarytmicznej, z bieżącymi wartościami nad wykresem) i `PowerBalancePanel` (siedem krzywych mocy liczonych przez `resolve_power_balance`, linia 0 W, bieżące moce widocznych krzywych nad wykresem, legenda tylko z widocznymi krzywymi, w akademickim napis zamiast wykresu). Historia bilansu obejmuje wszystkie krzywe, a dane wykresu dostają tylko widoczne.

`heat2d_gui/heat2d_gui_export.py` - zapis zrzutu okna do PNG z nazwą z datą, godziną, milisekundami i scenariuszem oraz `ExportError` przy nieudanym zapisie.

`tools/measure_frame_rate.py` - pomiar FPS prawdziwego okna dla listy rozmiarów siatki, podstawa wartości `GRID_NODES_FULL_LIMIT`.

## Główne rekordy i kontrakty

- `SimulationConfig` - wynik wczytania pliku: `Material` po kluczu, `ScenarioSettings` po `ScenarioKind` i `HeaterSettings`.
- `Material` - stałe materiałowe jako `SourcedValue` (wartość ze źródłem), z przewodnością w płaszczyźnie i w poprzek płytki oraz temperaturą graniczną.
- `ScenarioSettings` - siatka, krok czasu, tempo, `PlateSettings` (`None` w akademickim) i `SourceSettings` (tylko w elemencie z grzaniem).
- `Grid` - współrzędne węzłów, wagi trapezowe 1D, pola komórek i długości krawędzi przypadające na węzły.
- `PlateCoefficients` - współczynniki równania węzłowego: pojemność cieplna na jednostkę pola, przewodność razy grubość, ujście przez powierzchnie i krawędzie, temperatura otoczenia.
- `HeaterInput` - stan myszy w klatce: czy grzeje i gdzie, w metrach płytki.
- `FrameResult` - wynik klatki dla okna, razem ze składowymi bilansu energii klatki.
- `PowerBalance` - moce średnie jednej klatki w W, w kolejności `BalanceCurve` przez `values()`. Liczy je `resolve_power_balance` z `FrameResult`, a klatka bez kroków nie ma bilansu (`None`).
- `BalanceCurve` - siedem krzywych bilansu, a kolejność wyliczenia obowiązuje w checkboxach, legendzie i etykiecie wartości.
- `SettingKey` i `CHANGE_EFFECTS` - kontrakt zmian ustawień między panelem sterowania a sesją.

Przepływ danych:

```text
config/simulation.toml
  -> SimulationConfig
  -> SimulationSession (ScenarioSettings -> Grid, PlateCoefficients, CrankNicolsonSolver)
  -> FrameResult w każdej klatce
  -> panele (bilans mocy przez resolve_power_balance -> PowerBalance), pasek stanu, eksport PNG
```

## Decyzje architektoniczne

- Numeryka, reguły domenowe i stan sesji nie importują Qt, więc testy sprawdzają fizykę bez okna. Interfejs jest sprawdzany ręcznie.
- Solver to szybka diagonalizacja zamiast rozwiązywania macierzy rzadkiej: operator jest separowalny, więc przygotowanie to dwa problemy własne 1D, a krok to cztery mnożenia macierzy gęstych, które numpy liczy wielowątkowo. Faktoryzacja `splu` istnieje tylko w testach jako niezależny wzorzec.
- Moc źródła i nagrzewnicy wchodzi tylko do prawej strony układu, więc ruch myszy nie wymaga przebudowy solvera. Przebudowę wymuszają materiał, `h`, grubość, temperatura otoczenia i krok czasu, a restart scenariusz, siatka, wymiary płytki i położenie źródła.
- Obliczenia idą w wątku GUI. Timer najczęściej co 16 ms stosuje zmiany zebrane od poprzedniej klatki, liczy klatkę i rysuje widoczne panele. Ciężkie ustawienia obniżają FPS zamiast gubić czas fizyczny.
- Timer klatek jest jednorazowy, a następną klatkę umawia koniec poprzedniej. Cykliczny timer przy klatkach dłuższych niż 16 ms wołał o nową klatkę bez przerwy, a na Windowsie takie wywołania mają pierwszeństwo przed myszą, klawiaturą i zwykłymi timerami, więc okno po kilku sekundach przestawało odpowiadać.
- Okno maluje się raz na klatkę. Na czas klatki obszar wizualizacji i pasek stanu nie odświeżają się, a sceny wykresów pyqtgraph od razu przeliczają autoskalowanie i odłożone zmiany (`apply_scene_changes`). Bez tego na Waylandzie każda scena malowała i składała całe okno osobno, pięć razy na klatkę. Powierzchnia 3D bez cieniowania używa `smooth=True`, które rysuje tak samo, ale nie rozwija siatki na wierzchołki każdego trójkąta w każdej klatce. Pomiary są w `plans/bilans-mocy-na-zywo/attachments/POMIARY.md`.
- Licznik reszty kroków przenosi ułamek kroku czasu na następną klatkę, więc czas symulacji płynie średnio dokładnie z tempem.
- `SimulationSession` pamięta ustawienia każdego scenariusza osobno i pilnuje ograniczeń płytki po każdej zmianie (obcięcie `h` do granicy Biota, dociągnięcie źródła), więc panel sterowania tylko odbija jej stan.
- Plik konfiguracyjny jest walidowany ściśle i nie ma wartości zapasowych w kodzie. Zakresy suwaków leżą w `heat2d_config.py`.
- `__init__.py` w podpakietach jest pusty, publiczny jest tylko `run_app`.

## Summary

Modułowy wynik jednej klatki to `FrameResult`, zwracany przez `SimulationSession.advance_frame` i `current_frame`. Najważniejsze pola:

- `generation` - numer startu symulacji, zmiana oznacza restart i czyszczenie wykresu,
- `time`, `steps`, `duration_s` - czas symulacji, liczba kroków w tej klatce i ich czas fizyczny `steps * dt`,
- `field`, `max_temperature`, `probe_values` - pole, maksimum i wartości w punktach kontrolnych,
- `error` - błąd maksymalny i RMS (tylko akademicki),
- `over_limit`, `fixed_color_range` - ostrzeżenie i bieżąca skala stała,
- `energy_j`, `energy_start_j` - energia płytki na końcu i na początku klatki, obie liczone współczynnikami obowiązującymi w tej klatce, czyli po zmianach na żywo,
- `heat_source_j`, `heat_heater_j`, `heat_surface_j`, `heat_edges_j` - ciepło kroków tej klatki ze źródła elementu, z nagrzewnicy, oddane przez powierzchnie i przez krawędzie,
- właściwości `energy_supplied_j` i `energy_lost_j` - sumy ciepła dostarczonego i oddanego w tej klatce.

W scenariuszu akademickim energie i ciepła są równe 0. Klatka bez kroków ma `duration_s = 0`, zerowe ciepła i `energy_start_j == energy_j`. Z tych pól panel bilansu liczy moce przez `resolve_power_balance`, a testy sprawdzają nimi bilans energii.

## Relacja z MODULE_ALGORITHM.md

Ten dokument opisuje konstrukcję modułu. Model fizyczny, dyskretyzacja, stabilność, przebieg klatki i reguły domenowe są opisane w `MODULE_ALGORITHM.md`.
