# Równanie ciepła 2D

Interaktywna aplikacja okienkowa, która rozwiązuje nieustalone równanie ciepła w płaskiej płytce metodą Cranka-Nicolsona i pokazuje wynik na żywo w czterech panelach: mapie ciepła, powierzchni 3D, wykresie w czasie i bilansie mocy. Każdą opcję da się zmienić w trakcie animacji, a płytkę można grzać myszą jak palnikiem.

## Wymagania

- Linux albo Windows (Makefile woła `venv/bin/python` na Linuksie i `venv/Scripts/python.exe` na Windowsie),
- Python 3.13 albo nowszy,
- node i npm (tylko do sprawdzania formatowania markdownu prettierem),
- GNU Make.

## Instalacja

Na Linuksie:

```bash
python3 -m venv venv
make install
```

Na Windowsie:

```bash
python -m venv venv
make install
```

`make install` instaluje pakiet `heat2d` w trybie edytowalnym razem z narzędziami deweloperskimi (`pip install -e ".[dev]"`) oraz prettiera z `package-lock.json` (`npm ci`). Wersje bibliotek są przypięte w `pyproject.toml`.

## Uruchomienie

```bash
make run
```

To samo robi `python -m heat2d` w aktywnym `venv/`. Aplikacja startuje w scenariuszu "Płytka do grzania", w pauzie, z włączoną nagrzewnicą. Przycisk "Start" puszcza animację, a przytrzymanie lewego przycisku myszy na mapie ciepła grzeje płytkę.

## Konfiguracja

Tabela materiałów i wartości startowe scenariuszy leżą w `config/simulation.toml`. Plik da się edytować bez zmiany kodu:

- każda stała materiałowa ma postać `{ value = ..., source = "..." }`, czyli wartość razem ze źródłem,
- jednostki są w nazwach kluczy (`plate_width_cm`, `thickness_mm`, `time_step_s`), aplikacja sama przelicza je na SI,
- zakresy suwaków nie są częścią pliku, leżą w `heat2d/settings.py`.

Plik jest walidowany ściśle przy starcie. Brakujący albo nadmiarowy klucz, zły typ, wartość poza zakresem suwaka albo brak pliku kończy się oknem z komunikatem i tym samym tekstem na stderr, a aplikacja wychodzi z kodem 1 bez otwierania okna symulacji. Komunikat ma postać `pole = wartość: oczekiwanie`, na przykład:

```text
materials.aluminum.conductivity_w_mk.value = -237.0: liczba większa od 0
```

Aplikacja nie ma zapasowych wartości w kodzie, więc trzeba poprawić wskazane pole.

## Eksport PNG

Przycisk "Zapisz widok do PNG" w grupie "Eksport" zapisuje zrzut całego okna do katalogu `output/` w repozytorium (ignorowanego przez git, zakładanego przy pierwszym zapisie). Nazwa pliku to `heat2d_<data>_<godzina>-<milisekundy>_<scenariusz>.png`. Eksport nie zatrzymuje symulacji.

## Sprawdzenie

```bash
make check
```

`make check` uruchamia kolejno:

- `make lint`: ruff (lint i formatowanie) oraz prettier dla plików `.md`,
- `make typecheck`: mypy dla `heat2d/`, `tests/`, `tools/` i `prezentacja/filmy/`,
- `make test`: pytest z pokryciem gałęzi dla logiki i numeryki (interfejs jest sprawdzany ręcznie).

`make format` poprawia formatowanie Pythona i markdownu.

## Budowa programu

Kod aplikacji jest w katalogu `heat2d/`. Plik korzysta tylko z tych, które są w tabeli nad nim.

| Plik                         | Co w nim jest                                                                               |
| ---------------------------- | ------------------------------------------------------------------------------------------- |
| `settings.py`                | Stałe i tabela `SLIDERS`, w której każdy suwak ma jeden wiersz.                             |
| `model.py`                   | Rekordy z ustawieniami, materiałami i wynikiem klatki.                                      |
| `grid.py`                    | Siatka węzłów, rozkład mocy źródła i nagrzewnicy, pole startowe i punkty kontrolne.         |
| `physics.py`                 | Współczynniki równania, granica Biota, energia, straty, bilans mocy i rozwiązanie dokładne. |
| `config_file.py`             | Odczyt i sprawdzenie `config/simulation.toml`.                                              |
| `solver.py`                  | Krok czasu metodą Cranka-Nicolsona.                                                         |
| `simulation.py`              | Stan symulacji (`SimulationSession`): stosuje zmiany ustawień i liczy klatki.               |
| `gui/export.py`              | Zapis okna do PNG.                                                                          |
| `gui/panels.py`              | Mapa ciepła, powierzchnia 3D, wykres w czasie i bilans mocy.                                |
| `gui/controls.py`            | Panel sterowania z suwakami.                                                                |
| `gui/window.py`              | Okno, timer klatek i pasek stanu.                                                           |
| `__init__.py`, `__main__.py` | Start programu przez `python -m heat2d`. Plik `gui/__init__.py` jest pusty.                 |

Cztery decyzje, których nie widać od razu w kodzie:

- **Obliczenia idą w wątku okna.** Przy dużej siatce albo dużym tempie spada przez to liczba klatek na sekundę, ale żaden krok czasu nie jest pomijany.
- **Timer klatek jest jednorazowy.** Następną klatkę umawia koniec poprzedniej. Cykliczny timer przy klatkach dłuższych niż 16 ms ciągle zgłaszał nową klatkę i na Windowsie okno przestawało reagować na mysz i klawiaturę.
- **Okno maluje się raz na klatkę.** W trakcie klatki panele się nie odświeżają, a na końcu malują się razem. Bez tego na Waylandzie okno malowało się pięć razy na klatkę. Pomiary są w [POMIARY.md](plans/bilans-mocy-na-zywo/attachments/POMIARY.md).
- **Układ równań rozwiązuje szybka diagonalizacja.** Płytka jest prostokątem z jednego materiału, więc zamiast dużego układu wystarczą dwa małe problemy własne po zmianie ustawień i cztery mnożenia macierzy w każdym kroku. Moc nagrzewnicy jest tylko po prawej stronie układu, więc ruch myszy nie wymaga nowych przygotowań.

## Styl kodu

- Opis piszemy tylko wtedy, gdy mówi coś, czego nie widać w kodzie: powód, wzór, jednostkę albo pułapkę. Opis funkcji i klasy to docstring, wszystko inne to komentarz `#`.
- Plik nazywamy od tematu, bez powtarzania nazwy katalogu, a funkcję od tego, co zwraca albo robi.
- Nowy suwak to klucz w `SettingKey`, wiersz w tabeli `SLIDERS` (oba w `heat2d/settings.py`) i pole w rekordzie z `heat2d/model.py`.
- Linia ma do 120 znaków.

## Pomiar pełnego limitu siatki

Przełącznik "Limit siatki" ma dwie pozycje: 200 węzłów na dłuższym boku i pełny limit. Pełny limit to największa siatka (co 50 węzłów), przy której okno trzyma co najmniej 30 klatek na sekundę na sprzęcie autora. Wyznacza go skrypt:

```bash
make measure-fps N="700 750 800 850"
```

Dla każdego N skrypt otwiera prawdziwe, zmaksymalizowane okno z płytką do grzania, czterema panelami i wszystkimi siedmioma krzywymi bilansu mocy, ustawia jeden krok czasu na klatkę i przez 10 s (po 2 s rozgrzewki) liczy klatki. Wynik trzeba wpisać ręcznie do `GRID_NODES_FULL_LIMIT` w `heat2d/settings.py` razem z datą i wynikiem pomiaru w komentarzu. Bieżąca wartość 750 pochodzi z pomiaru z 2026-12-10 na Windowsie z monitorem 120 Hz i została potwierdzona 2026-12-15 na Linuksie z Waylandem i monitorem 144 Hz. Na innym komputerze może być inna.

## Prezentacja

Katalog `prezentacja/` to osobny silnik slajdów w stylu filmów 3Blue1Brown, z własnym `package.json`. Filmy do slajdów renderuje z solvera i z okna aplikacji polecenie `make films`. Start i polecenia opisuje [prezentacja/README.md](prezentacja/README.md).

## Dokumentacja

- [JAK_DZIALA_SYMULACJA.md](JAK_DZIALA_SYMULACJA.md) - fizyka, opcje, czytanie wykresów i metoda numeryczna, ze zrzutami z aplikacji.
- [heat2d/MODULE_ALGORITHM.md](heat2d/MODULE_ALGORITHM.md) - wyprowadzenie modelu, dyskretyzacja i stabilność.
