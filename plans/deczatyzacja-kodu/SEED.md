# Seed: Deczatyzacja kodu

Źródło: rozmowa z użytkownikiem
Data: 2026-12-19

## Treść dosłowna

Trzeba przeprowadzic deczatyzacje tego kodu. Wygeneruj seed

## Kontekst z rozmowy

Użytkownik nie doprecyzował, które części repozytorium obejmuje "ten kod" ani co uważa za ślad czatu. Wcześniej użył tego samego pojęcia o tekście prezentacji: w `plans/prezentacja-tresc/SEED.md` prezentacja "ma nie brzmieć na sczatowaną", a `plans/prezentacja-tresc/SHAPE.md` rozpisuje to na zasady języka (proste zdania, bez haseł, bez sztucznego budowania napięcia, bez zdań w stylu "to nie jest X, to jest Y"). Tamte zasady dotyczą slajdów i tekstu mówionego, nie kodu.

## Fakty z repozytorium (2026-12-19)

- Kod w repozytorium (bez `plans/`, `node_modules/`, `venv/`):
  - `heat2d/` - 15 plików Python, 2921 linii,
  - `tests/heat2d/` - 7 plików, 1058 linii,
  - `tools/measure_frame_rate.py` - 82 linie,
  - `prezentacja/filmy/` - 8 plików Python, 837 linii,
  - `prezentacja/src/` i `prezentacja/scripts/` - JavaScript, razem 2945 linii,
  - dokumenty: `README.md`, `JAK_DZIALA_SYMULACJA.md`, `heat2d/MODULE.md`, `heat2d/MODULE_ALGORITHM.md` i pięć plików w `prezentacja/`.
- Docstring ma każda definicja: 223 z 223 klas i funkcji w `heat2d/`, 86 z 86 w testach, 50 z 50 w `prezentacja/filmy/`, 3 z 3 w `tools/`. W `heat2d/` docstringi zajmują 441 linii, a dodatkowo 40 stałych modułu ma docstring w linii pod sobą (np. `CENTIMETERS` w `heat2d/heat2d_gui/heat2d_gui_panels.py`).
- 37 funkcji w `heat2d/`, których ciało to jedno `return`, ma docstring. Część powtarza nazwę (właściwość `scenario` w `heat2d/heat2d_logic.py`: "Bieżący scenariusz."), część tłumaczy rzeczy niewidoczne w kodzie (`_apply_scene_changes` w `heat2d/heat2d_gui/heat2d_gui_panels.py` opisuje, dlaczego bez niej okno malowało się kilka razy na klatkę na Waylandzie).
- Najdłuższe docstringi w `heat2d/` mają 450-650 znaków: `FrameResult`, `build_heater_power`, `advance_frame`, `apply_changes`, `SurfacePanel`, `_on_frame`, `MainWindow`.
- Komentarzy `#` w Pythonie praktycznie nie ma (jeden w `heat2d/`, przy `type: ignore`). W `prezentacja/src/` i `prezentacja/scripts/` jest 176 bloków `/** */` i ani jednego komentarza `//`. Całe wyjaśnienia siedzą w docstringach i blokach JSDoc.
- 26 miejsc w kodzie poza `plans/` odwołuje się do dokumentów procesu: numery kryteriów i wymagań PRD w testach (14, z czego 11 w `tests/heat2d/test_heat2d_cases.py`) i w `heat2d/heat2d_config.py:129`, numery decyzji `D-001`...`D-010` z `prezentacja/docs/decisions.md` w 11 plikach `prezentacja/`.
- Ruff nie wymaga docstringów (w `select` w `pyproject.toml` nie ma reguł `D`), więc ich obecność to konwencja, a nie wymóg lintera. Długość linii to 200 znaków w ruffie i w prettierze. Linii dłuższych niż 120 znaków jest 70 w `heat2d/`, 48 w testach i 56 w `prezentacja/filmy/`.
- Nazwy trzymają jeden schemat: funkcje `build_*` i `resolve_*`, pliki z powtórzoną nazwą pakietu (`heat2d/heat2d_helpers/heat2d_helpers_domain.py`, `heat2d/heat2d_gui/heat2d_gui_window.py`).
- Dziewięć dokumentów `.md` poza `plans/` zaczyna się od linii "Stan dokumentu: 2026-12-15".
- `make check` uruchamia ruff, prettier, mypy i pytest. Pokrycie testami pomija `heat2d/heat2d_gui/` i `heat2d/__main__.py`, więc zmian w GUI testy nie złapią.
- Zbudowana prezentacja leży w repozytorium (`prezentacja/dist/index.html` i trzy PDF-y, commit `cde0552`), więc każda zmiana w `prezentacja/src/` wymaga przebudowania `dist/`.

## Do rozstrzygnięcia w SHAPE

- Zakres: `heat2d/` z testami i `tools/`, czy też `prezentacja/filmy/`, silnik prezentacji w JavaScripcie i dokumenty `.md`.
- Co jest śladem czatu: tylko komentarze i docstringi, czy też nazwy, podział na pliki, długie linie i nagłówki dokumentów.
- Czy zmiana ma być czysto kosmetyczna (zachowanie aplikacji i wyniki testów bez zmian), czy dopuszcza przebudowę kodu.
- Co zostaje z wyjaśnień, których nie da się odczytać z kodu, i co zostaje z odwołań do PRD i decyzji `D-xxx`.
