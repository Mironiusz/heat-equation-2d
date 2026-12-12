# Plan: Rozwiązanie równania ciepła w 2D

Stan dokumentu: 2026-12-10, zaakceptowany przez autora 2026-12-10
Regulator: C:100 (z nagłówka `SHAPE.md`)

## Cel

Zbudować w korzeniu repozytorium desktopową aplikację w Pythonie (PySide6 + pyqtgraph), która rozwiązuje nieustalone równanie ciepła w 2D metodą Cranka-Nicolsona dla czterech scenariuszy z PRD, pozwala zmieniać wszystkie opcje na żywo, w tym grzać płytkę nagrzewnicą myszą, i pokazuje wynik w trzech panelach. Do tego automatyczne testy fizyki i numeryki, konfiguracja w `config/simulation.toml` oraz dokumentacja: `README.md`, `heat2d/MODULE.md`, `heat2d/MODULE_ALGORITHM.md` i `JAK_DZIALA_SYMULACJA.md` ze zrzutami w `img/`. Kontraktem zakresu jest `PRD.md`.

## Fakty

Każde ustalenie ma źródło. Surowe wyniki pomiarów są w [attachments/POMIARY.md](attachments/POMIARY.md).

1. Repozytorium ma jeden commit `c489a4c`, śledzony jest tylko `.gitignore` (`git ls-files`). Kopia robocza `.gitignore` jest zmieniona i niezacommitowana: ignoruje `/.claude`, `/docs`, `/venv`, `/plans` (`git diff .gitignore`). Git ostrzega o zamianie LF na CRLF w `.gitignore`, a repozytorium nie ma `.gitattributes` (`git diff`, `git ls-files`).
2. `venv/` ma Pythona 3.13.14 (`venv/pyvenv.cfg`, `venv/Scripts/python.exe --version`) i pip 26.1.2. Do pomiarów w tym przebiegu zainstalowano do `venv/` za zgodą autora: numpy 2.5.5, scipy 1.18.1, PySide6-Essentials 6.12.1, shiboken6 6.12.1, pyqtgraph 0.14.0, PyOpenGL 3.1.10, colorama 0.4.6 (wynik `pip install`). Narzędzia deweloperskie (pytest, ruff, mypy, prettier) nie są zainstalowane.
3. Najnowsze wersje na 2026-12-10 (`pip index versions`, `npm view prettier version`): numpy 2.5.5, scipy 1.18.1, PySide6-Essentials 6.12.1, pyqtgraph 0.14.0, PyOpenGL 3.1.10, pytest 9.2.0, pytest-cov 7.1.0, ruff 0.17.7, mypy 2.4.1, setuptools 84.2.1, prettier 3.10.2.
4. Pełny pakiet PySide6 6.12.1 ciągnie `PySide6_WebEngine` i `PySide6_Pdf`, a PySide6-Essentials tylko `shiboken6` (metadane PyPI). Essentials zawiera `QtOpenGL` i `QtOpenGLWidgets` (README `pyside6_essentials` w repozytorium pyside-setup) i import `PySide6.QtOpenGLWidgets` działa w `venv/`. pyqtgraph 0.14.0 wymaga `numpy>=1.25.0` i `colorama`, nie deklaruje PyOpenGL (metadane PyPI), a `pyqtgraph.opengl` po instalacji PyOpenGL ma `GLViewWidget` i `GLSurfacePlotItem`, przy `pyqtgraph.Qt.QT_LIB == "PySide6"` (komenda importu w `venv/`).
5. `py.typed` mają numpy, PySide6 i shiboken6, a nie mają scipy, pyqtgraph i OpenGL (`ls venv/Lib/site-packages/<pakiet>/py.typed`).
6. Solver, płytka N x N (`attachments/bench_solver.py`): splu liczy krok w 3.14 ms przy N=200 i 123.9 ms przy N=1000, a faktoryzacja po zmianie parametru trwa 75 ms i 5250 ms. Szybka diagonalizacja tego samego układu: krok 0.93 ms i 10.3 ms, przygotowanie 10.4 ms i 246.6 ms, przy N=1400 krok 34.8 ms. Wyniki obu metod różnią się o najwyżej 1e-11. CG z prekondycjonerem Jacobiego jest wolniejszy od splu. Iloczyn prawej strony kosztuje 4.5 ms przy N=1000.
7. Rysowanie (`attachments/bench_render.py`, okno 1600 x 900, monitor 120 Hz): przy N do 500 klatka z trzema panelami mieści się w 8.6 ms. Przy N=1000 pełna powierzchnia 3D kosztuje 21.9 ms na klatkę, a przerzedzona do 200 węzłów na bok 9.4 ms.
8. `QWidget.grab()` całego okna łapie zawartość panelu OpenGL: 281 różnych kolorów w połowie z `GLViewWidget` (`attachments/check_grab.py`).
9. Prototyp (`attachments/proto_checks.py`): scenariusz akademicki przy `dt = dx / 4` i `t = 0.125` daje rząd zbieżności 2.0002-2.0031 dla błędu maksymalnego i 2.0116-2.0504 dla RMS po węzłach liczonych przez solver. Bilans energii płytki z Robinem, ujściem przez powierzchnie i źródłem w cyklu ma po 200 krokach względną resztę 1.0e-13.
10. Materiały (wyszukiwanie w sieci 2026-12-10, szczegóły w źródłach w [attachments/simulation.toml](attachments/simulation.toml)):
    - aluminium 2702 / 903 / 237, topnienie 933 K - potwierdzone we fragmencie tabeli A.1 Incropery,
    - miedź 8933 / 385 / 401 - zgodne z tabelą C.1 w "Thermal Spreading and Contact Resistance" (Wiley), topnienie 1358 K z NIST-JANAF,
    - stal węglowa 7854 / 434 / 60.5 - częściowy OCR tabeli, topnienia w tabeli A.1 brak, przyjęte żelazo czyste 1810 K, niesprawdzone z egzemplarzem podręcznika (założenie zaakceptowane przez autora),
    - AISI 304 7900 / 477 / 14.9, topnienie 1670 K - niepotwierdzone w sieci (założenie zaakceptowane przez autora),
    - FR4: przewodność w płaszczyźnie 0.81 i w poprzek 0.29 W/(m K) (Azar, Graebner 1996; Sarvar i in. 1990 podają 1.059 i 0.343), gęstość 1850 kg/m^3 (Wikipedia FR-4), ciepło właściwe 999 J/(kg K) z dopasowania NIST dla G-10 CR w 300 K (wyliczone komendą z opublikowanych współczynników), Tg standardowego FR-4 130-140 C (JLCPCB).
11. Liczba Biota (komenda w `venv/`): dla FR4 granica `h = 0.1 * k_poprzek / d` wynosi 5.8 przy 5 mm, 14.5 przy 2 mm, 18.1 przy 1.6 mm i 145 przy 0.2 mm, więc przy górnym limicie 100 dolna granica suwaka `h` (2) zawsze leży pod granicą Biota. Dla metali przy wartościach startowych `Bi` wynosi najwyżej 3.3e-4.
12. Skale czasu (komenda w `venv/`, `h = 10`, `d = 2 mm`): stygnięcie przez powierzchnie `rho * c * d / (2 * h)` to 341 s dla stali, 244 s dla aluminium, 344 s dla miedzi, 185 s dla FR4. Wyrównanie na 10 cm `L^2 / alpha` to 563 s dla stali, 86 s dla miedzi i 22817 s dla FR4. `dx^2 / alpha` przy `dx = 1 mm`: 0.056 s stal, 0.0086 s miedź, 2.28 s FR4. Średnie przegrzanie elementu przy 5 W: `5 / (2 * 10 * 0.01) = 25 K`, stała czasowa 195 s.
13. Standardy, które obowiązują w wersji lekkiej (`SHAPE.md`, sekcja Najmniejszy sensowny zakres): `standard_formatting.md` (ruff `line-length = 200`, cudzysłów podwójny, magic trailing comma, prettier z `.prettierrc` i `package.json`, `.gitattributes` z `* text=auto eol=lf`, znaki zakazane), `standard_code_quality.md` (lista `select` ruffa, `C901` z progiem 15, mypy w trybie podstawowym, brak komentarzy linijkowych, docstringi), `standard_naming.md` (sufiksy `_config`, `_records`, `_logic`, `_helpers_<rola>`, prefiksy `fetch_`, `build_`, `resolve_`, `apply_`), `standard_tests.md` (pliki `test_<moduł>_<warstwa>_units.py` i `_cases.py`, `conftest.py` lokalny, pokrycie 95% z gałęziami), `standard_module.md` (mały publiczny interfejs, `records`, typowany wynik, `MY_MODULE.md` i `MY_MODULE_ALGORITHM.md`), `standard_documentation.md` (sekcje `MODULE_ALGORITHM.md` i `MODULE.md`), `standard_errors.md` (wyjątek `<Opis>Error` dziedziczący po `ValueError` z informacją w atrybutach).
14. Maszyna autora: GNU Make 4.4.1, node v24.18.0, npm 12.2.0 (`SHAPE.md`, sekcja Stan obecny).

## Miejsce poprawki

Nie dotyczy: nowa funkcjonalność (`SHAPE.md`, sekcja Przyczyna źródłowa i historia łatek). W repozytorium nie ma kodu, który liczyłby źle, ani wcześniejszych warstw kompensujących. Plan nie dodaje żadnej warstwy obok metody głównej: walidacja `config/simulation.toml` jest kontraktem wejścia z PRD (wymaganie 30), a reguła najbliższego węzła dla bardzo małego źródła albo koła nagrzewnicy jest częścią dyskretyzacji, nie poprawką wyniku po fakcie.

## Decyzje

Decyzje autora (wszystkie 2026-12-10, odpowiedzi w tym przebiegu):

1. Solver: szybka diagonalizacja układu Cranka-Nicolsona (rozkład na dwa uogólnione problemy własne 1D i mnożenia macierzy gęstych). splu na macierzy rzadkiej zostaje jako niezależny wzorzec w testach. To zmienia decyzję z `SHAPE.md` o rozwiązywaniu układu na macierzy rzadkiej w aplikacji.
2. Kroki na klatkę bez limitu: każda klatka przesuwa czas dokładnie o tempo, licznik reszty przenosi ułamek `dt` na następną klatkę. Gdy kroków jest za dużo, spada FPS, a pasek stanu pokazuje kroki na klatkę i FPS.
3. Zegar klatek: stałe 60 FPS (timer co 16 ms). Próg 30 FPS z PRD dla pełnego limitu siatki zostaje bez zmian.
4. Siatka: suwak N to liczba węzłów na dłuższym boku, krótszy bok dostaje `round((N - 1) * krótszy / dłuższy) + 1` węzłów, oczka prawie kwadratowe. Limit 200 x 200 oznacza najwyżej 200 węzłów na dłuższym boku.
5. Liczba Biota: górna granica suwaka `h` wynosi `min(100, 0.1 * k_poprzek / d)`. Po zmianie materiału albo grubości wartość `h` powyżej nowej granicy jest obcinana do granicy (zmiana na żywo, bez restartu). Tabela materiałów dostaje pole `conductivity_through_w_mk`, dla metali równe `conductivity_w_mk`.
6. Struktura: jeden pakiet `heat2d` z solverem bez Qt w `heat2d_helpers/` i interfejsem w `heat2d_gui/`, publiczny entrypoint `run_app`.
7. `MODULE.md` wchodzi do zakresu. `PRD.md` został w tym przebiegu uzupełniony o ten dokument (Zakres, wymaganie 33, kryterium 17).
8. Tabela materiałów jak w [attachments/simulation.toml](attachments/simulation.toml): stal węglowa i AISI 304 z adnotacją "niesprawdzone z egzemplarzem podręcznika", topnienie stali węglowej przyjęte jako żelazo czyste 1810 K, ciepło właściwe FR4 z G-10 CR, Tg FR4 = 130 C.
9. Format `config/simulation.toml`: jednostki w nazwach kluczy, przy każdej wartości materiału `{ value, source }`, ścisła walidacja z komunikatem ze ścieżką pola i wartością. Wartości startowe siatki, `dt` i tempa są w pliku, zakresy suwaków w kodzie.
10. Zakresy suwaków i wartości startowe jak w sekcji Zakres zmian, punkt `heat2d_config.py`, oraz w [attachments/simulation.toml](attachments/simulation.toml). `dt`, tempo, moc źródła i moc nagrzewnicy w skali logarytmicznej.
11. Gauss nagrzewnicy: `sigma = R / 2`.
12. Nagrzewnica przy krawędzi: część mocy ucieka. Normalizacja jest po całym kole na nieskończonej siatce o tym samym kroku, a płytka dostaje tylko część przypadającą na jej węzły. Gdy koło nie obejmuje żadnego węzła siatki, cała moc idzie do najbliższego węzła. `PRD.md` został w tym przebiegu doprecyzowany (wymaganie 19 i reguła bilansu).
13. Skala stała: zakres startowy od `min(T_ot, T_pocz)` do `max(T_ot, T_pocz)`, co najmniej 10 K szerokości, potem tylko się rozszerza, w obie strony. W akademickim `[0, 1]`. `PRD.md` został w tym przebiegu uzupełniony o rozszerzanie w dół (wymaganie 23).
14. Tolerancje: rząd zbieżności z każdej pary siatek N = 17, 33, 65, 129 przy `dt = dx / 4` w przedziale [1.9, 2.1]. Bilans energii po 200 krokach z resztą względną najwyżej 1e-9. Równowaga elementu przy stałej mocy: symulacja do `|dE/dt| / P < 1e-9`, potem `|P_oddana - P| / P <= 1e-6`.
15. Eksport PNG zapisuje całe okno, razem ze sterowaniem.
16. Pakiet drobnych decyzji, przyjęty w całości:
    - wersje przypięte przez `==`, PySide6-Essentials zamiast pełnego PySide6,
    - mypy: `ignore_missing_imports` tylko dla `scipy.*` i `pyqtgraph.*`,
    - błąd konfiguracji: `QMessageBox.critical`, ten sam tekst na stderr, kod wyjścia 1, okno symulacji się nie otwiera,
    - zmiany suwaków zbierane i stosowane raz na początku następnej klatki,
    - powierzchnia 3D przerzedzona do najwyżej 200 węzłów na bok, mapa ciepła pełna,
    - obliczenia w wątku GUI,
    - punkty kontrolne: najbliższy węzeł do środka płytki, środka prawej krawędzi, prawego górnego rogu i w elemencie środka źródła,
    - źródło kwadratowe: suwak boku i suwaki środka ograniczone tak, żeby źródło leżało w płytce,
    - pełny limit mierzy skrypt `tools/measure_frame_rate.py`,
    - bilans energii sprawdzają testy, okno go nie pokazuje,
    - wykres błędu z osią Y w skali logarytmicznej, historia wykresu od ostatniego restartu w całości,
    - `MODULE.md` i `MODULE_ALGORITHM.md` w katalogu `heat2d/`, uruchamianie `python -m heat2d` albo `make run`.

Decyzje agenta (każda wynika z decyzji autora albo standardu, opisana powodem):

17. [agent, C:100] Test rzędu liczy błąd w `t = 0.125` zamiast `t = 0.1` z pytania o tolerancje, bo `0.125` jest całkowitą wielokrotnością `dt = dx / 4` dla wszystkich czterech siatek (8, 16, 32 i 64 kroki), a `0.1` nie jest.
18. [agent, C:100] Błąd maksymalny i RMS w scenariuszu akademickim liczone po węzłach, które liczy solver (wnętrze kwadratu). Węzły brzegowe mają wartość zadaną 0, nie wnoszą błędu solvera, a ich doliczenie rozcieńczałoby RMS zależnie od N.
19. [agent, C:100] Źródło elementu na siatce: węzły ze środkiem w kwadracie źródła dostają moc proporcjonalną do pola swojej komórki, znormalizowaną do sumy dokładnie `P`. Bez tej normalizacji równowaga z kryterium 7 nie spełniłaby tolerancji 1e-6. Gdy w kwadracie nie ma węzła, moc idzie do najbliższego węzła, tak samo jak przy nagrzewnicy (decyzja 12).
20. [agent, C:100] Skala automatyczna: `[min, max]` bieżącej klatki, a gdy rozpiętość jest mniejsza od 0.01 K (pole jednorodne), zakres jest symetrycznie poszerzany do 0.01 K. Bez tego jednorodne pole daje zerową rozpiętość, której pyqtgraph nie narysuje.
21. [agent, C:100] Referencyjne splu w testach jest składane w samym pliku testowym z tych samych operatorów 1D, a nie w kodzie produkcyjnym, bo aplikacja go nie używa.
22. [agent, C:100] `package-lock.json` jest wersjonowany, bo `standard_formatting.md` każe instalować prettiera przez `npm ci`, który wymaga pliku lock. Decyzja "bez pliku lock" z `SHAPE.md` dotyczyła zależności Pythona.
23. [agent, C:100] Plik `.prettierignore` wyklucza `/venv`, `/node_modules`, `/plans`, `/docs`, `/.claude`, `/output`, żeby `make lint` sprawdzał tylko wersjonowany markdown niezależnie od domyślnego zachowania prettiera wobec `.gitignore`.
24. [agent, C:100] Budowanie pakietu przez setuptools 84.2.1 (`pip install -e ".[dev]"`), bo testy, `tools/` i `python -m heat2d` potrzebują importowalnego pakietu.
25. [agent, C:100] Nazwa pliku eksportu: `heat2d_<RRRR-MM-DD>_<GG-MM-SS>-<milisekundy>_<scenariusz>.png`. Milisekundy chronią przed nadpisaniem przy dwóch kliknięciach w tej samej sekundzie.
26. [agent, C:100] Nagrzewnica działa tylko, gdy kursor leży w prostokącie płytki na mapie ciepła. Mapa ma osie w centymetrach, kolormapa `inferno`. Mysz na mapie obsługuje filtr zdarzeń na viewport wykresu, a w trybie nagrzewnicy przesuwanie widoku myszą jest wyłączone.
27. [agent, C:100] Makefile używa ścieżki `venv/Scripts/python.exe`, bo projekt robi jedna osoba na Windowsie (`SHAPE.md`).
28. [agent, C:100] Reguła nagrzewnicy przy zmianie scenariusza (wejście do płytki do grzania włącza tryb, wyjście wyłącza, akademicki zawsze wyłączony, pozostałe przejścia zachowują stan) leży w warstwie domeny, żeby dało się ją testować bez okna.

Decyzje autora z przeglądu kompletności w `plan-implement` (2026-12-10):

29. Źródło po zmianie wymiarów płytki albo boku źródła obcina sesja, tak jak `h`: bok do `min(0.10, szerokość, wysokość)`, środek do `[bok / 2, wymiar - bok / 2]`. Reguła to publiczna funkcja domenowa `resolve_source_in_plate`, której używa też walidacja pliku konfiguracyjnego.
30. Minimalna rozpiętość skali stałej poszerza zakres w górę od dolnej granicy: `[min, max(max, min + 10 K)]`, np. `[20, 30]` C w płytce do grzania.
31. `build_initial_field(grid, scenario)` bez trzeciego parametru: temperatura początkowa z `scenario.plate.initial_temperature_c`.

## Zakres zmian

Nazwy w backtickach są kontraktem dla `plan-implement`. Funkcje z prefiksem `_` są prywatne i mogą powstać według potrzeby, publiczne nazwy są wiążące.

### Pliki w korzeniu repozytorium

- `pyproject.toml`:
  - `[build-system]`: `requires = ["setuptools==84.2.1"]`, `build-backend = "setuptools.build_meta"`.
  - `[project]`: `name = "heat2d"`, `version = "0.1.0"`, `requires-python = ">=3.13"`, `dependencies = ["numpy==2.5.5", "scipy==1.18.1", "PySide6-Essentials==6.12.1", "pyqtgraph==0.14.0", "PyOpenGL==3.1.10"]`.
  - `[project.optional-dependencies] dev = ["pytest==9.2.0", "pytest-cov==7.1.0", "ruff==0.17.7", "mypy==2.4.1"]`.
  - `[tool.setuptools.packages.find] include = ["heat2d*"]`.
  - `[tool.ruff]`: `line-length = 200`, `target-version = "py313"`. `[tool.ruff.lint] select = ["E4", "E7", "E9", "F", "I", "B", "UP", "SIM", "C4", "A", "N", "RUF", "PGH004", "C901"]`, `[tool.ruff.lint.mccabe] max-complexity = 15`, `[tool.ruff.lint.pep8-naming] extend-ignore-names = ["eventFilter"]` (nadpisanie metody Qt). `[tool.ruff.format] quote-style = "double"`, `skip-magic-trailing-comma = false`.
  - `[tool.mypy]`: `python_version = "3.13"`, `files = ["heat2d", "tests"]` (krok 8 dopisuje `"tools"`, gdy katalog powstaje), `[[tool.mypy.overrides]] module = ["scipy.*", "pyqtgraph.*"]`, `ignore_missing_imports = true`.
  - `[tool.pytest.ini_options]`: `testpaths = ["tests"]`, `addopts = "-ra"`. `[tool.coverage.run]`: `branch = true`, `source = ["heat2d"]`, `omit = ["heat2d/heat2d_gui/*", "heat2d/__main__.py"]`.
- `Makefile` z `PYTHON := venv/Scripts/python.exe` i celami:
  - `install`: `$(PYTHON) -m pip install -e ".[dev]"` i `npm ci`,
  - `run`: `$(PYTHON) -m heat2d`,
  - `test`: `$(PYTHON) -m pytest --cov --cov-report=term-missing`,
  - `lint`: `$(PYTHON) -m ruff check .`, `$(PYTHON) -m ruff format --check .`, `npx --no-install prettier --check "**/*.md"`,
  - `format`: `$(PYTHON) -m ruff format .`, `npx --no-install prettier --write "**/*.md"`,
  - `typecheck`: `$(PYTHON) -m mypy`,
  - `check`: `lint`, `typecheck`, `test`,
  - `measure-fps`: `$(PYTHON) tools/measure_frame_rate.py`.
- `package.json`: `{"private": true, "devDependencies": {"prettier": "3.10.2"}}` oraz wygenerowany `package-lock.json`.
- `.prettierrc`: `{"endOfLine": "lf", "proseWrap": "preserve", "printWidth": 200, "tabWidth": 2}`.
- `.prettierignore`: `/venv`, `/node_modules`, `/plans`, `/docs`, `/.claude`, `/output`.
- `.gitattributes`: `* text=auto eol=lf`.
- `.gitignore`: do obecnej treści kopii roboczej (zostaje bez zmian) dopisane `/output/`, `/node_modules/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `*.egg-info/`, `.coverage`.
- `config/simulation.toml`: treść 1:1 z [attachments/simulation.toml](attachments/simulation.toml).

### `heat2d/heat2d_records.py`

Typy wyliczeniowe (`enum.StrEnum`):

- `ScenarioKind`: `ACADEMIC = "academic"`, `COOLING = "cooling"`, `HEATED_ELEMENT = "heated_element"`, `HEATING_PLATE = "heating_plate"`.
- `SourceProfile`: `CONSTANT = "constant"`, `CYCLE = "cycle"`.
- `LimitKind`: `MELTING = "topnienie"`, `GLASS_TRANSITION = "zeszklenie"`.
- `ColorScaleMode`: `FIXED = "stala"`, `AUTO = "automatyczna"`.
- `ChangeEffect`: `RESTART`, `LIVE`, `NEXT_START`.
- `SettingKey`: `SCENARIO`, `MATERIAL`, `GRID_NODES`, `TIME_STEP`, `TEMPO`, `PLATE_WIDTH`, `PLATE_HEIGHT`, `THICKNESS`, `INITIAL_TEMPERATURE`, `AMBIENT_TEMPERATURE`, `HEAT_TRANSFER`, `SOURCE_PROFILE`, `SOURCE_POWER`, `SOURCE_SIZE`, `SOURCE_CENTER_X`, `SOURCE_CENTER_Y`, `CYCLE_ON`, `CYCLE_OFF`, `HEATER_POWER`, `HEATER_RADIUS`.

Rekordy (`@dataclass(frozen=True)`, wszystkie wielkości wewnątrz w SI: m, s, W, stopnie C dla temperatur):

- `SliderRange(low: float, high: float, log_scale: bool)`.
- `SourcedValue(value: float, source: str)`.
- `Material(key: str, name: str, limit_kind: LimitKind, density: SourcedValue, specific_heat: SourcedValue, conductivity: SourcedValue, conductivity_through: SourcedValue, temperature_limit_c: SourcedValue)`.
- `PlateSettings(material_key: str, width_m: float, height_m: float, thickness_m: float, initial_temperature_c: float, ambient_temperature_c: float, heat_transfer_w_m2k: float)`.
- `SourceSettings(power_w: float, profile: SourceProfile, size_m: float, center_x_m: float, center_y_m: float, cycle_on_s: float, cycle_off_s: float)`.
- `ScenarioSettings(kind: ScenarioKind, grid_nodes: int, time_step: float, tempo: float, plate: PlateSettings | None, source: SourceSettings | None)`: `plate is None` tylko dla akademickiego, `source` tylko dla elementu.
- `HeaterSettings(power_w: float, radius_m: float)`.
- `SimulationConfig(materials: Mapping[str, Material], scenarios: Mapping[ScenarioKind, ScenarioSettings], heater: HeaterSettings)`.
- `Grid(x_m: np.ndarray, y_m: np.ndarray, weights_x: np.ndarray, weights_y: np.ndarray, dirichlet: bool)`: współrzędne węzłów i wagi trapezowe 1D. Właściwości: `shape`, `spacing_x`, `spacing_y`, `area_weights` (iloczyn zewnętrzny wag, m^2), `edge_lengths` (długość brzegu przypisana węzłowi, m, róg dostaje sumę z obu krawędzi).
- `PlateCoefficients(heat_capacity: float, conductance: float, surface_loss: float, edge_loss: float, ambient_c: float)`: odpowiednio `rho * c * d` [J/(m^2 K)], `k * d` [W/K], `2 * h` [W/(m^2 K)], `h * d` [W/(m K)], `T_ot`. Dla akademickiego `(1, 1, 0, 0, 0)`.
- `ProbePoint(label: str, index_x: int, index_y: int)`.
- `HeaterInput(active: bool, x_m: float, y_m: float)`.
- `ErrorNorms(max_abs: float, rms: float)`.
- `ColorRange(low: float, high: float)`.
- `FrameResult(generation: int, time: float, steps: int, field: np.ndarray, max_temperature: float, probe_values: tuple[float, ...], error: ErrorNorms | None, over_limit: bool, fixed_color_range: ColorRange, energy_j: float, energy_supplied_j: float, energy_lost_j: float)`: `generation` rośnie przy każdym restarcie, `error` tylko w akademickim, energie tylko w scenariuszach SI (w akademickim 0), `energy_supplied_j` i `energy_lost_j` dotyczą kroków tej klatki.

### `heat2d/heat2d_config.py`

Stałe polityki modułu, każda z docstringiem:

- `REPO_ROOT = Path(__file__).resolve().parents[1]`, `DEFAULT_CONFIG_PATH = REPO_ROOT / "config" / "simulation.toml"`, `OUTPUT_DIR = REPO_ROOT / "output"`.
- `STARTUP_SCENARIO = ScenarioKind.HEATING_PLATE`, `HEATER_SCENARIOS = frozenset({COOLING, HEATED_ELEMENT, HEATING_PLATE})`, `SCENARIO_LABELS` (polskie nazwy scenariuszy).
- `FRAME_INTERVAL_MS = 16` (timer `Qt.TimerType.PreciseTimer`), `FRAME_RATE_THRESHOLD = 30.0`.
- `GRID_NODES_LIMIT_DEFAULT = 200`, `GRID_NODES_FULL_LIMIT` (krok 2 wpisuje szacunek 1000 z [attachments/POMIARY.md](attachments/POMIARY.md), krok 8 zastępuje go zmierzoną wartością i datą pomiaru w docstringu).
- `HEAT_TRANSFER_MAX_W_M2K = 100.0`, `BIOT_LIMIT = 0.1`.
- `HEATER_SIGMA_RATIO = 0.5`, `COLOR_SPAN_MIN_K = 10.0`, `AUTO_COLOR_SPAN_MIN = 0.01`, `ACADEMIC_COLOR_RANGE = ColorRange(0.0, 1.0)`, `SURFACE_MAX_NODES = 200`, `COLORMAP_NAME = "inferno"`.
- `PROBE_LAYOUT`: `("środek", 0.5, 0.5)`, `("środek prawej krawędzi", 1.0, 0.5)`, `("prawy górny róg", 1.0, 1.0)` jako ułamki wymiarów płytki, plus `"środek źródła"` w elemencie.
- `CHANGE_EFFECTS: Mapping[SettingKey, ChangeEffect]`: `RESTART` dla `SCENARIO`, `GRID_NODES`, `PLATE_WIDTH`, `PLATE_HEIGHT`, `SOURCE_SIZE`, `SOURCE_CENTER_X`, `SOURCE_CENTER_Y`. `NEXT_START` dla `INITIAL_TEMPERATURE`. `LIVE` dla pozostałych (wymagania 8-10 z PRD).
- Zakresy (`SliderRange`), dla scenariuszy SI:
  - `HEAT_TRANSFER_RANGE = (2, 100, liniowo)` z dynamiczną górą z decyzji 5,
  - `AMBIENT_TEMPERATURE_RANGE = (-20, 50)`, `INITIAL_TEMPERATURE_RANGE = (-20, 500)` w stopniach C,
  - `PLATE_SIZE_RANGE = (0.02, 0.50)` m dla każdego boku, `THICKNESS_RANGE = (0.0002, 0.005)` m,
  - `SOURCE_POWER_RANGE = (0.1, 50, log)` W, `SOURCE_SIZE_RANGE = (0.005, 0.10)` m z górą `min(0.10, szerokość, wysokość)`, środek źródła w `[bok / 2, wymiar - bok / 2]`,
  - `CYCLE_RANGE = (1, 600)` s dla czasu włączenia i wyłączenia,
  - `HEATER_POWER_RANGE = (1, 200, log)` W, `HEATER_RADIUS_RANGE = (0.002, 0.030)` m,
  - `GRID_NODES_MIN = {ACADEMIC: 10, pozostałe: 20}`,
  - `TIME_STEP_RANGES = {ACADEMIC: (1e-6, 1e-2, log), COOLING, HEATED_ELEMENT, HEATING_PLATE: (1e-3, 10, log)}`,
  - `TEMPO_RANGES = {ACADEMIC: (1e-6, 1e-2, log), COOLING, HEATED_ELEMENT, HEATING_PLATE: (1e-3, 100, log)}`.

### `heat2d/heat2d_helpers/heat2d_helpers_config_file.py`

- `class SimulationConfigError(ValueError)` z atrybutami `field_path: str`, `value: object`, `expected: str` i komunikatem `"<field_path> = <value>: <expected>"`.
- `fetch_simulation_config(path: Path) -> SimulationConfig`: czyta plik przez `tomllib`, przelicza cm i mm na m. Zgłasza `SimulationConfigError`, gdy:
  - pliku brak (ścieżka pliku jako `field_path`) albo TOML ma błąd składni (pozycja z `tomllib.TOMLDecodeError`),
  - brakuje klucza albo jest klucz nieznany, w tym scenariusz spoza czterech i materiał spoza sekcji `materials`,
  - typ jest zły: `grid_nodes` musi być `int`, liczby `int` albo `float`, `source` niepusty `str`, `limit_kind` i `source_profile` z typów wyliczeniowych,
  - wartość jest poza zakresem: stałe materiałowe dodatnie, `temperature_limit_c > -273.15`, wartości startowe w zakresach z `heat2d_config.py`, `grid_nodes <= GRID_NODES_LIMIT_DEFAULT`, `heat_transfer_w_m2k <= resolve_heat_transfer_max(...)` dla materiału i grubości scenariusza, źródło mieszczące się w płytce.
- Odczyt jest jedynym miejscem, które zna format pliku, a reszta kodu dostaje `SimulationConfig`.

### `heat2d/heat2d_helpers/heat2d_helpers_builders.py`

- `build_grid(width_m: float, height_m: float, grid_nodes: int, dirichlet: bool) -> Grid`: reguła z decyzji 4, co najmniej 2 węzły na krótszym boku (3 przy `dirichlet`).
- `build_plate_coefficients(material: Material, plate: PlateSettings) -> PlateCoefficients` i `build_academic_coefficients() -> PlateCoefficients`.
- `build_operator_1d(coordinates: np.ndarray, robin_ratio: float, dirichlet: bool) -> tuple[np.ndarray, np.ndarray]`: wagi trapezowe i gęsta trójdiagonalna macierz sztywności 1D (`1/dx` na sąsiadach), z `robin_ratio = h / k` dodanym na końcach. Przy `dirichlet` tylko węzły wewnętrzne.
- `build_source_distribution(grid: Grid, source: SourceSettings) -> np.ndarray`: udział mocy w węzłach, suma 1 (decyzja 19).
- `build_heater_power(grid: Grid, heater: HeaterInput, settings: HeaterSettings) -> np.ndarray`: moc w W na węzeł. Waga węzła `g = exp(-r^2 / (2 * sigma^2))` w kole `r <= R`, `sigma = HEATER_SIGMA_RATIO * R`. Normalizacja: suma `g * dx * dy` po wszystkich punktach nieskończonej siatki o kroku płytki w kole. Węzeł płytki dostaje `P_n * g * area_weight / normalizacja`, więc przy kole w całości na płytce suma wynosi `P_n`, a przy kole wystającym część ucieka (decyzja 12). Gdy koło nie obejmuje żadnego punktu siatki, najbliższy węzeł dostaje `P_n * area_weight / (dx * dy)`. Przy `active = False` zwraca zera.
- `build_initial_field(grid: Grid, scenario: ScenarioSettings) -> np.ndarray` (decyzja 31): akademicki `sin(pi * x) * sin(pi * y)`, scenariusze SI pole jednorodne.
- `build_probe_points(grid: Grid, scenario: ScenarioSettings) -> tuple[ProbePoint, ...]`: najbliższe węzły do punktów z `PROBE_LAYOUT`, w akademickim pusta krotka.

### `heat2d/heat2d_helpers/heat2d_helpers_solver.py`

- `class CrankNicolsonSolver` tworzony przez `build_crank_nicolson_solver(grid: Grid, coefficients: PlateCoefficients, time_step: float) -> CrankNicolsonSolver`. Przygotowanie: `scipy.linalg.eigh(K_x, diag(w_x))` i `eigh(K_y, diag(w_y))`, przekątna `D = (C + dt/2 * 2h) + dt/2 * k d * (lambda_x[i] + lambda_y[j])`.
- `CrankNicolsonSolver.advance(field: np.ndarray, power_start: np.ndarray, power_end: np.ndarray) -> np.ndarray`: jeden krok dla równania węzłowego `C * w_i * du_i/dt = -k d * (K u)_i - 2h * w_i * (u_i - T_ot) - h d * l_i * (u_i - T_ot) + p_i`. Prawa strona: `(M - dt/2 * K) u + dt * ((p_start + p_end) / 2 + (2h * w + h d * l) * T_ot)`, rozwiązanie `V_x [(V_x^T R V_y) / D] V_y^T`. Przy `dirichlet` liczy tylko wnętrze, brzeg zostaje 0.

### `heat2d/heat2d_helpers/heat2d_helpers_domain.py`

- `resolve_heat_transfer_max(material: Material, thickness_m: float) -> float`: `min(HEAT_TRANSFER_MAX_W_M2K, BIOT_LIMIT * k_poprzek / d)`.
- `resolve_source_power_w(source: SourceSettings, time_s: float) -> float`: `CONSTANT` -> `P`, `CYCLE` -> `P`, gdy `time_s mod (on + off) < on`, inaczej 0.
- `resolve_steps_for_frame(time_debt: float, tempo: float, time_step: float) -> tuple[int, float]`: licznik reszty z decyzji 2. Zwraca liczbę kroków `floor((dług + tempo) / dt)` z tolerancją `1e-9 * dt` na błąd zaokrąglenia i nowy dług.
- `resolve_exact_academic(grid: Grid, time: float) -> np.ndarray` i `resolve_error_norms(field: np.ndarray, exact: np.ndarray) -> ErrorNorms` (decyzja 18).
- `resolve_plate_energy_j(field, grid, coefficients) -> float` = `C * suma(w * u)` i `resolve_heat_loss_w(field, grid, coefficients) -> float` = `suma(2h * w * (u - T_ot)) + suma(h d * l * (u - T_ot))`.
- `resolve_over_limit(max_temperature_c: float, material: Material) -> bool`: `max > T_graniczna`.
- `resolve_fixed_color_range(previous: ColorRange | None, field: np.ndarray, ambient_c: float, initial_c: float) -> ColorRange` (decyzja 13) i `resolve_auto_color_range(field: np.ndarray) -> ColorRange` (decyzja 20).
- `resolve_heater_mode(previous_mode: bool, old_kind: ScenarioKind | None, new_kind: ScenarioKind) -> bool` (decyzja 28).
- `resolve_source_in_plate(source: SourceSettings, plate: PlateSettings) -> SourceSettings` (decyzja 29).

### `heat2d/heat2d_logic.py`

`class SimulationSession`, jedyne miejsce stanu symulacji:

- `__init__(self, config: SimulationConfig)`: kopiuje ustawienia startowe scenariuszy i nagrzewnicy, startuje `STARTUP_SCENARIO`, ustawia `heater_mode` przez `resolve_heater_mode`.
- `apply_changes(self, changes: Mapping[SettingKey, float | str]) -> bool`: wpisuje wartości do ustawień bieżącego scenariusza (zmiana `SCENARIO` przełącza scenariusz). Efekt bierze z `CHANGE_EFFECTS`: jakikolwiek `RESTART` daje jeden restart, `LIVE` dotyczący materiału, `h`, grubości, `T_ot` albo `dt` przebudowuje współczynniki i solver bez ruszania pola i czasu, `NEXT_START` tylko zapamiętuje wartość. Po zmianie materiału albo grubości obcina `h` do `resolve_heat_transfer_max`, a po zmianie wymiarów płytki albo boku albo środka źródła dociąga źródło przez `resolve_source_in_plate` (decyzja 29). Zwraca, czy był restart.
- `set_heater_mode(self, enabled: bool) -> None`: odrzuca włączenie w akademickim wyjątkiem `ValueError`.
- `restart(self) -> None`: siatka, współczynniki, solver, rozkład źródła, punkty kontrolne, pole startowe, czas 0, dług 0, `generation += 1`, skala stała od nowa.
- `advance_frame(self, heater: HeaterInput) -> FrameResult`: kroki z `resolve_steps_for_frame`. W każdym kroku moc źródła z `resolve_source_power_w` w `t` i `t + dt` plus moc nagrzewnicy z `build_heater_power` (stała w obrębie klatki, zero poza trybem nagrzewnicy), `solver.advance`, sumy energii dostarczonej i oddanej liczone trapezem w czasie.
- `current_frame(self) -> FrameResult`: wynik bez kroku, do odświeżenia po pauzie i restarcie.
- Właściwości tylko do odczytu: `scenario`, `settings`, `material`, `grid`, `time`, `heater_mode`, `heater_settings`.

### `heat2d/heat2d_gui/`

- `heat2d_gui_window.py`:
  - `run_app(config_path: Path = DEFAULT_CONFIG_PATH) -> int`: tworzy `QApplication`, woła `fetch_simulation_config`. Przy `SimulationConfigError` pokazuje `QMessageBox.critical` z komunikatem błędu, pisze go na stderr i zwraca 1. W przeciwnym razie otwiera `MainWindow` i zwraca wynik `app.exec()`.
  - `class MainWindow(QMainWindow)` z sygnałem `frame_rendered = Signal(float)` (czas klatki w sekundach). Timer `FRAME_INTERVAL_MS` woła `_on_frame`: zastosuj zebrane zmiany, `advance_frame`, jeśli animacja leci, inaczej `current_frame`, odśwież panele, pasek stanu (czas z jednostką, kroki na klatkę, FPS średnie z ostatniej sekundy, maksymalna temperatura) i etykietę ostrzeżenia. Stan odtwarzania należy do okna i nie zmienia się przy restarcie. Przycisk eksportu woła `apply_png_export(self, ...)`, a błąd zapisu pokazuje w pasku stanu.
- `heat2d_gui_controls.py`:
  - `class LogSlider(QWidget)` i `class LinearSlider(QWidget)` z sygnałem `value_changed(float)`, metodami `set_range(SliderRange)`, `set_value(float)`, `value()` i etykietą wartości z jednostką.
  - `class ControlPanel(QWidget)` z grupami: Scenariusz, Odtwarzanie (start/pauza, reset, tempo), Numeryka (siatka, przełącznik "200 x 200 / pełny", `dt`), Materiał i płytka, Źródło, Nagrzewnica (tryb, moc, promień), Widok (trzy checkboxy paneli, skala), Eksport. Sygnały: `setting_changed(SettingKey, object)`, `play_toggled(bool)`, `reset_requested()`, `export_requested()`, `panel_visibility_changed(str, bool)`, `color_mode_changed(ColorScaleMode)`, `grid_limit_changed(bool)`, `heater_mode_changed(bool)`. Metoda `sync_to_session(session: SimulationSession, grid_limit_full: bool)` ustawia wartości, dynamiczne zakresy (`h`, bok i środek źródła, siatka) i wyszarzenie: w akademickim wszystko poza siatką, `dt`, tempem, odtwarzaniem, widokiem i eksportem, w stygnięciu i płytce do grzania kontrolki źródła. Powrót przełącznika na 200 przy siatce powyżej 200 wysyła `GRID_NODES = 200`.
- `heat2d_gui_panels.py`:
  - `class HeatMapPanel(QWidget)`: `pg.PlotWidget` z `ImageItem` w prostokącie płytki w cm, kolormapa `COLORMAP_NAME`, koło podświetlenia (`QGraphicsEllipseItem`) widoczne w trybie nagrzewnicy, filtr zdarzeń na viewport (ruch przesuwa koło, wciśnięty lewy przycisk w prostokącie płytki włącza grzanie, puszczenie wyłącza). Metody `update_field(field, color_range, grid)`, `set_heater_mode(enabled: bool, radius_m: float)`, `heater_input() -> HeaterInput`.
  - `class SurfacePanel(QWidget)`: `GLViewWidget` z `GLSurfacePlotItem`, pole przerzedzone do `SURFACE_MAX_NODES` na bok, kolory z tej samej kolormapy i zakresu co mapa, wysokość znormalizowana zakresem kolorów. Metoda `update_field(field, color_range, grid)`.
  - `class TimePlotPanel(QWidget)`: tryb punktów kontrolnych albo błędu (oś Y logarytmiczna, krzywe błędu max i RMS). Historia od ostatniej zmiany `generation`, `setClipToView(True)` i `setDownsampling(auto=True)`. Metody `reset(mode, labels)`, `append(frame: FrameResult)`.
- `heat2d_gui_export.py`: `apply_png_export(widget: QWidget, scenario: ScenarioKind, output_dir: Path, now: datetime) -> Path`. Zakłada katalog (`mkdir(parents=True, exist_ok=True)`), zapisuje `widget.grab()` pod nazwą z decyzji 25, a gdy `QPixmap.save` zwróci `False`, zgłasza `ExportError(RuntimeError)` z atrybutem `path`.

### Pozostałe pliki pakietu

- `heat2d/__init__.py`: `from heat2d.heat2d_gui.heat2d_gui_window import run_app`, `__all__ = ["run_app"]`.
- `heat2d/__main__.py`: `raise SystemExit(run_app())`.
- `heat2d/heat2d_helpers/__init__.py` i `heat2d/heat2d_gui/__init__.py`: puste, bez re-eksportów (`standard_module.md` 8.2, wariant 1).

### `tools/measure_frame_rate.py`

`measure_frame_rate(grid_nodes: int, warmup_s: float = 2.0, measure_s: float = 10.0) -> float` i `main()` przyjmujący listę N z wiersza poleceń. Dla każdego N: prawdziwe `MainWindow` z `config/simulation.toml`, scenariusz płytka do grzania, `apply_changes` z `GRID_NODES = N` i `TEMPO = dt` (1 krok na klatkę, z pominięciem limitu suwaka), trzy panele widoczne, nagrzewnica nieaktywna, skala stała, okno zmaksymalizowane, animacja leci, średnie FPS z sygnału `frame_rendered` przez 10 s po 2 s rozgrzewki. Wypisuje tabelę N i FPS.

### Testy w `tests/heat2d/`

- `conftest.py`: fixture `simulation_config` (prawdziwy `config/simulation.toml`) i fixture `config_text` (tekst pliku do modyfikacji w testach błędów, zapis do `tmp_path`).
- `test_heat2d_config_file_units.py`: prawdziwy plik się wczytuje i ma pięć materiałów z niepustym źródłem każdej wartości oraz cztery scenariusze (kryterium 15). Błędy z `field_path` i `value`: brak pliku, błąd składni, brak klucza, nieznany klucz, zły typ, ujemna przewodność (kryterium 2), wartość poza zakresem, `h` powyżej granicy Biota dla FR4, źródło poza płytką, nieznany materiał.
- `test_heat2d_builders_units.py`: wymiary siatki i `dx` prawie równe `dy`, suma `area_weights` równa polu płytki, suma `edge_lengths` równa obwodowi, rozkład źródła sumuje się do 1, nagrzewnica w całości na płytce daje sumę `P_n`, przy krawędzi mniej niż `P_n` i więcej niż 0, przy promieniu mniejszym od oczka cała moc w najbliższym węźle, zero przy `active = False`.
- `test_heat2d_solver_units.py`: `advance` zgodne z referencyjnym splu złożonym w teście (`scipy.sparse.kron` z tych samych operatorów 1D) z różnicą względną najwyżej 1e-10, osobno dla Robina na płytce prostokątnej i dla Dirichleta.
- `test_heat2d_domain_units.py`: granica `h` dla metali i FR4, profil cyklu na granicach przedziałów, licznik reszty (tempo nie jest wielokrotnością `dt`, suma kroków równa `tempo * klatki / dt`), skala stała (start, minimalna rozpiętość, rozszerzanie w górę i w dół, brak zawężania), skala automatyczna przy polu jednorodnym, `resolve_over_limit`, `resolve_heater_mode` dla wszystkich przejść.
- `test_heat2d_logic_units.py`: stan startowy sesji (płytka do grzania, aluminium, 20 C wszędzie, czas 0, nagrzewnica włączona, kryterium 1 w części bez okna), restart przy zmianach z `RESTART`, brak zerowania czasu przy `LIVE`, temperatura początkowa działa dopiero przy następnym starcie, obcinanie `h` po zmianie na FR4, `set_heater_mode(True)` w akademickim zgłasza `ValueError`, nagrzewnica nieaktywna nie zmienia pola.
- `test_heat2d_cases.py`, każdy przypadek jako opis zachowania:
  - rząd zbieżności z decyzji 14 i 17 (kryterium 5),
  - bilans energii w stygnięciu, elemencie i płytce do grzania po 200 krokach z aktywną nagrzewnicą (kryterium 6),
  - równowaga elementu przy stałej mocy (kryterium 7),
  - miedź po przełączeniu w stygnięciu: czas się nie zeruje, a rozrzut temperatury po 300 s jest co najmniej dwa razy mniejszy niż na stali (kryterium 4),
  - cykl 60 s w elemencie: temperatura w środku źródła rośnie w `[0, 60]` i `[120, 180]` s i spada w `[60, 120]` s (kryterium 8),
  - ostrzeżenie: stygnięcie na FR4 przy 200 C od razu `over_limit`, które gaśnie, gdy maksimum spadnie poniżej 130 C, a na stali przy 200 C ostrzeżenia brak (kryterium 11).

### Dokumentacja

- `README.md`: wymagania (Python 3.13, node i npm, GNU Make), instalacja (`python -m venv venv`, `make install`), uruchomienie (`make run`), sprawdzenie (`make check`), pomiar pełnego limitu (`make measure-fps`), gdzie jest konfiguracja i co oznacza błąd przy starcie, odnośniki do `heat2d/MODULE.md`, `heat2d/MODULE_ALGORITHM.md` i `JAK_DZIALA_SYMULACJA.md`.
- `heat2d/MODULE.md` według `standard_documentation.md` rozdz. 4.2: rola modułu, publiczny interfejs (`run_app`), wejścia i wyjścia techniczne (`config/simulation.toml`, `output/`), tryby pracy (scenariusze, limit siatki, nagrzewnica), struktura plików, odpowiedzialności plików, główne rekordy, decyzje architektoniczne (szybka diagonalizacja, wątek GUI, licznik reszty), summary (`FrameResult`), relacja z `MODULE_ALGORITHM.md`.
- `heat2d/MODULE_ALGORITHM.md` według `standard_documentation.md` rozdz. 2.2: cel algorytmu, pojęcia domenowe, ogólna mapa procesu, szczegółowa kolejność klatki, reguły domenowe, diagnostyka i summary. Wymaganie 33 z PRD dokłada dwie sekcje: "Wyprowadzenie modelu" (bilans energii elementu płytki, model cienkiej płytki, warunek Robina, liczba Biota) oraz "Dyskretyzacja i stabilność" (siatka węzłowa z wagami trapezowymi, Crank-Nicolson, bezwarunkowa stabilność, oscylacje przy dużym `alpha * dt / dx^2`, szybka diagonalizacja). Sekcja "Reconcile i deduplikacja" jest pominięta, bo moduł nie zapisuje trwałego stanu.
- `JAK_DZIALA_SYMULACJA.md` w korzeniu: cztery części z wymagania 34. Każdy wzór w `$...$` rozpisany słowami symbol po symbolu, zrzuty z `img/`, odesłania do `heat2d/MODULE_ALGORITHM.md` zamiast powtórzeń. W części o opcjach: sekunda trzymania nagrzewnicy to około FPS z paska stanu razy tempo, więc przy 60 FPS i tempie 0.05 s to 3 s fizyczne. Do tego, co oznacza ostrzeżenie, dlaczego `h` ma zmienną górną granicę (Biot) i dlaczego przy ciężkich ustawieniach spada FPS.
- `img/` (kopie z `output/` pod nazwami opisowymi): `plytka_do_grzania_start.png`, `plytka_do_grzania_slad_nagrzewnicy.png`, `stygniecie_stal.png`, `stygniecie_miedz.png`, `stygniecie_fr4_ostrzezenie.png`, `element_cykl_wykres.png`, `akademicki_blad.png`, `skala_stala.png`, `skala_automatyczna.png`, `siatka_rzadka.png` (N = 20).

## Kolejność wdrożenia

1. Szkielet repozytorium. Wejście: decyzje 16, 22-24, 27. Wyjście: pliki z sekcji "Pliki w korzeniu repozytorium" (bez `config/simulation.toml`), pakiet `heat2d/` z pustymi `__init__.py`, `tests/heat2d/`. Sprawdzenie: `make install` przechodzi, `make lint` i `make typecheck` przechodzą na pustym pakiecie.
2. Rekordy, stałe i konfiguracja. Wejście: krok 1, [attachments/simulation.toml](attachments/simulation.toml). Wyjście: `heat2d_records.py`, `heat2d_config.py` (z `GRID_NODES_FULL_LIMIT = 1000` jako szacunkiem), `heat2d_helpers_config_file.py`, `config/simulation.toml`, `conftest.py`, `test_heat2d_config_file_units.py`. Sprawdzenie: testy przechodzą. `resolve_heat_transfer_max` powstaje w tym kroku w `heat2d_helpers_domain.py`, bo walidacja jej używa.
3. Buildery. Wejście: krok 2. Wyjście: `heat2d_helpers_builders.py`, `test_heat2d_builders_units.py`. Sprawdzenie: testy przechodzą.
4. Solver. Wejście: krok 3. Wyjście: `heat2d_helpers_solver.py`, `test_heat2d_solver_units.py`. Sprawdzenie: zgodność z splu do 1e-10.
5. Domena. Wejście: kroki 2-4. Wyjście: pozostałe funkcje `heat2d_helpers_domain.py`, `test_heat2d_domain_units.py`. Sprawdzenie: testy przechodzą.
6. Sesja i scenariusze. Wejście: kroki 2-5. Wyjście: `heat2d_logic.py`, `test_heat2d_logic_units.py`, `test_heat2d_cases.py`. Sprawdzenie: `make check` przechodzi, pokrycie części bez GUI co najmniej 95% z gałęziami.
7. Interfejs. Wejście: krok 6. Wyjście: `heat2d_gui/` cały, `heat2d/__init__.py`, `heat2d/__main__.py`. Sprawdzenie: `make run` otwiera okno, ręczna lista z Definition of Done przechodzi w punktach niewymagających pomiaru.
8. Pełny limit. Wejście: krok 7. Wyjście: `tools/measure_frame_rate.py`, `"tools"` dopisane do `files` w `[tool.mypy]`, pomiar dla N = 500, 550, ..., aż dwa kolejne N dadzą mniej niż 30 FPS. Największe N co 50 z FPS co najmniej 30 trafia do `GRID_NODES_FULL_LIMIT` z datą i wynikiem w docstringu. Sprawdzenie: kryterium 13.
9. Dokumentacja techniczna. Wejście: kroki 1-8. Wyjście: `README.md`, `heat2d/MODULE.md`, `heat2d/MODULE_ALGORITHM.md`. Sprawdzenie: `make lint` (prettier) przechodzi, treść zgodna z kodem.
10. Dokument objaśniający. Wejście: krok 9 i działająca aplikacja. Wyjście: zrzuty przez przycisk eksportu skopiowane do `img/` pod nazwami z sekcji Dokumentacja, `JAK_DZIALA_SYMULACJA.md`. Sprawdzenie: autor czyta dokument i akceptuje go jako zrozumiały (kryterium 17).
11. Odbiór. Wejście: kroki 1-10. Wyjście: `make check` bez błędów, wypełniona ręczna lista z Definition of Done, opis zmian dla autora.

## Status wdrożenia

| Krok | Stan                                                |
| ---- | --------------------------------------------------- |
| 1    | zrobione                                            |
| 2    | zrobione                                            |
| 3    | zrobione                                            |
| 4    | zrobione                                            |
| 5    | zrobione                                            |
| 6    | zrobione                                            |
| 7    | zrobione                                            |
| 8    | zrobione                                            |
| 9    | zrobione                                            |
| 10   | zrobione, czeka na akceptację autora (kryterium 17) |
| 11   | zrobione poza kryterium 17                          |

Uwagi z wdrożenia (2026-12-11):

- Pełny limit siatki z pomiaru to 750, a nie szacowane 1000 (N = 750: 31.1 i 30.2 FPS w dwóch przebiegach, 800: 28.6, 850: 28.2). Przy zmaksymalizowanym oknie na monitorze 120 Hz klatka to około 8 ms solvera, 7 ms rysowania 2D, 4 ms OpenGL i czekanie na odświeżenie ekranu, więc czasy klatek wypadają jako wielokrotności 8.3 ms. Punkt o N = 1000 w sekcji Ryzyka jest przez to nieaktualny.
- `tools/measure_frame_rate.py` włącza `Qt.ApplicationAttribute.AA_ShareOpenGLContexts`, bo pyqtgraph trzyma skompilowane shadery w globalnym cache i drugie okno w tym samym procesie dostawało błąd OpenGL. Cel `measure-fps` w Makefile przyjmuje listę N jako `N="..."`.
- Dodatki poza nazwami z planu, potrzebne interfejsowi albo narzędziu pomiaru: `ACADEMIC_SIDE`, `SURFACE_HEIGHT_RATIO`, `SOURCE_PROBE_LABEL` w `heat2d_config.py`, `SimulationSession.materials` i `probe_points`, `MainWindow.session`, `controls`, `queue_changes`, `ControlPanel.set_grid_limit_full` i `set_playing`, parametr `time_unit` w `TimePlotPanel.reset`, `set_length_unit` w panelach mapy i 3D, pole `description` w `pyproject.toml`. `SimulationSession.apply_changes` zgłasza `ValueError` dla ustawień, które nie dotyczą bieżącego scenariusza.
- Błędy znalezione przy sprawdzaniu okna i poprawione: powrót limitu siatki na 200 nie zmniejszał większej siatki, a wykres błędu był pusty po przejściu do scenariusza akademickiego z innego scenariusza (stary zakres widoku i automatyczne przerzedzanie w pyqtgraph).
- Kryteria ręczne 1, 2, 3, 9, 10, 12, 13 i 14 sprawdzone skryptami sterującymi prawdziwym oknem (kontrolki, sygnały, QTest). Kryterium 17 czeka na autora.

## Definition of Done

Automatycznie (`make check`):

- `ruff check`, `ruff format --check`, `prettier --check`, `mypy` bez błędów (kryterium 16),
- wszystkie testy z sekcji Testy przechodzą (kryteria 2, 4-8, 11, 15, 16),
- pokrycie `heat2d` poza `heat2d_gui/` i `__main__.py` co najmniej 95% z gałęziami (`standard_tests.md`).

Ręcznie, w działającej aplikacji:

- kryterium 1: start z poprawną konfiguracją,
- kryterium 2: start z ujemną przewodnością w kopii pliku (komunikat z polem i wartością, brak okna symulacji, brak pliku w `output/`),
- kryterium 3: każda opcja z wymagania 7 zmieniona przy lecącej animacji, restart tylko przy opcjach z wymagania 8,
- kryterium 9: grzanie, ślad przy przeciąganiu, brak grzania w pauzie,
- kryterium 10: wyszarzona nagrzewnica w akademickim, automatyczne włączenie i wyłączenie,
- kryterium 12: skala stała i automatyczna w stygnięciu,
- kryterium 13: wynik `tools/measure_frame_rate.py` zapisany w `heat2d_config.py`,
- kryterium 14: eksport bez katalogu `output/` i przy lecącej animacji,
- kryterium 17: trzy dokumenty istnieją, autor zaakceptował `JAK_DZIALA_SYMULACJA.md`.

Zgodność ze standardami: brak komentarzy linijkowych, docstringi funkcji publicznych i nieoczywistych prywatnych, brak znaków zakazanych w kodzie i dokumentacji, nazwy zgodne z `standard_naming.md`, publiczny interfejs tylko `run_app`.

## Ryzyka

- Stałe stali węglowej i AISI 304 nie są sprawdzone z egzemplarzem podręcznika, a temperatura graniczna stali węglowej to topnienie czystego żelaza (1810 K), czyli trochę za wysoko. Ciepło właściwe FR4 pochodzi z pokrewnego G-10 CR. Wszystko to stoi w polu `source`, więc poprawka to edycja `config/simulation.toml`.
- Przy 60 FPS czas fizyczny na sekundę oglądania to FPS razy tempo, więc przy ciężkich ustawieniach nagrzewnica grzeje wolniej w czasie rzeczywistym. Pasek stanu pokazuje FPS, a dokument objaśniający to tłumaczy.
- Brak limitu kroków na klatkę plus obliczenia w wątku GUI: przy dużym tempie i małym `dt` okno reaguje wolno, także na mysz. To świadoma decyzja (2 i 16). Pasek stanu pokazuje kroki na klatkę.
- Szybka diagonalizacja działa tylko dla prostokąta z jednorodnym materiałem i jednym `h` na wszystkich krawędziach. PRD wyklucza inne przypadki, a gdyby weszły później, potrzebny jest inny solver. Referencyjne splu w testach już istnieje.
- Przy dużym `alpha * dt / dx^2` Crank-Nicolson daje oscylacje przy ostrych zmianach. Gładki Gauss nagrzewnicy i jednorodne pola startowe je ograniczają, ale skrajne kombinacje suwaków (miedź, gęsta siatka, `dt = 10 s`) mogą je pokazać. Dokument objaśniający opisuje to zjawisko.
- Pełny limit siatki zależy od sprzętu autora (szacunek ok. 1000). Zmiana materiału przy N = 1000 zatrzymuje obraz na ok. 0.25 s. Na słabszym komputerze zostaje przełącznik 200 x 200.
- Połączenie pyqtgraph 0.14.0 i PySide6 6.12.1 jest sprawdzone tylko importem i pomiarem rysowania. Regresje interfejsu wyjdą dopiero przy ręcznym sprawdzeniu.
- `plans/` i `docs/` są w `.gitignore`, więc ten plan i standardy istnieją tylko lokalnie.
- `.gitattributes` z `eol=lf` zmieni końce linii plików przy następnym zapisie przez gita. Dotyczy to tylko nowych plików i `.gitignore`.

## Otwarte pytania

Brak.

## Pliki uzupełniające

- [attachments/POMIARY.md](attachments/POMIARY.md): wyniki pomiarów solvera, rysowania, zrzutu okna, prototypu tolerancji i sprawdzenia bibliotek.
- [attachments/simulation.toml](attachments/simulation.toml): pełna treść `config/simulation.toml` z wartościami i źródłami.
- [attachments/bench_solver.py](attachments/bench_solver.py), [attachments/bench_render.py](attachments/bench_render.py), [attachments/check_grab.py](attachments/check_grab.py), [attachments/proto_checks.py](attachments/proto_checks.py): skrypty, którymi powstały pomiary.
