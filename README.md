# Równanie ciepła 2D

Okienkowa symulacja grzania i stygnięcia cienkiej płytki. Równania i metoda są w [heat2d/MODEL_I_METODA.md](heat2d/MODEL_I_METODA.md), a slajdy w [prezentacja/README.md](prezentacja/README.md).

## Instalacja

Potrzebne: Python 3.13 lub nowszy, GNU Make, node z npm.

```bash
python -m venv venv
make install
```

Na Linuksie zamiast `python` może być `python3`. Make na Windowsa: `winget install ezwinports.make`.

## Uruchomienie

```bash
make run
```

1. Wybierz scenariusz i kliknij "Start".
2. Przytrzymaj lewy przycisk myszy na mapie ciepła, żeby grzać płytkę. W "Stygnięciu płytki" i "Elemencie z grzaniem" zaznacz najpierw "Tryb nagrzewnicy".
3. "Zapisz widok do PNG" zapisuje zrzut okna do `output/`.

Zmiana scenariusza, siatki, wymiarów płytki oraz boku i środka źródła zaczyna symulację od nowa. Temperatura początkowa działa od następnego resetu, reszta od razu.

## Polecenia

| Polecenie                  | Co robi                                                           |
| -------------------------- | ----------------------------------------------------------------- |
| `make run`                 | uruchamia aplikację                                               |
| `make check`               | lint, typy i testy, do puszczenia przed każdym commitem           |
| `make format`              | poprawia formatowanie Pythona i markdownu                         |
| `make films`               | nagrywa od nowa wszystkie filmy do prezentacji                    |
| `make films FILMS="nazwa"` | nagrywa wybrane filmy, nazwy są w `prezentacja/filmy/__main__.py` |

## Gdzie co zmienić

| Co                                                | Gdzie                               |
| ------------------------------------------------- | ----------------------------------- |
| stałe materiałów, wartości startowe scenariuszy   | `config/simulation.toml`            |
| zakresy suwaków, limit siatki, punkty na wykresie | `heat2d/settings.py`                |
| straty, energia, bilans mocy                      | `heat2d/physics.py`                 |
| siatka, rozkład mocy źródła i nagrzewnicy         | `heat2d/grid.py`                    |
| krok czasu                                        | `heat2d/solver.py`                  |
| przebieg klatki i restart symulacji               | `heat2d/simulation.py`              |
| panel sterowania                                  | `heat2d/gui/controls.py`            |
| mapa ciepła, powierzchnia 3D, wykresy             | `heat2d/gui/panels.py`              |
| okno i pasek stanu                                | `heat2d/gui/window.py`              |
| tekst i czasy slajdów                             | `prezentacja/TRESC.md`, potem slajd |

Nowy materiał: skopiuj sekcję `[materials.*]` w `config/simulation.toml` pod nowym kluczem i podaj wartości ze źródłem. Na liście w oknie pojawi się sam, a w `tests/heat2d/test_config_file.py` trzeba go dopisać do sprawdzanej listy.

Nowy suwak:

1. Klucz w `SettingKey` i wiersz w tabeli `SLIDERS`, oba w `heat2d/settings.py`.
2. Pole w rekordzie z `heat2d/model.py`.
3. Wartość startowa w `config/simulation.toml`, w każdym scenariuszu, którego dotyczy, albo w sekcji `[heater]`.

Opis w kodzie dodaj tylko wtedy, gdy mówi coś, czego z kodu nie widać: powód, wzór, jednostkę albo pułapkę.

## Gdy coś nie działa

| Objaw                                     | Co zrobić                                                                                                                            |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `make install` zatrzymuje się na `npm ci` | Brakuje node. Aplikacja już działa, node jest potrzebny do `make lint` i prezentacji.                                                |
| Na starcie wyskakuje "Błąd konfiguracji"  | Popraw w `config/simulation.toml` pole z komunikatu, np. `materials.aluminum.conductivity_w_mk.value = -237.0: liczba większa od 0`. |
| Na Linuksie Qt nie ładuje wtyczki `xcb`   | Zainstaluj `libxcb-cursor0`.                                                                                                         |
| Mysz przesuwa mapę, zamiast grzać         | Zaznacz "Tryb nagrzewnicy". W scenariuszu akademickim nagrzewnicy nie ma.                                                            |
| Animacja się tnie                         | Zmniejsz tempo albo siatkę, zwiększ krok czasu lub wyłącz powierzchnię 3D.                                                           |
| Wokół grzanego miejsca miga szachownica   | Zmniejsz krok czasu.                                                                                                                 |
| Suwak h kończy się poniżej 100            | Tak ma być przy laminacie, dla większego h model cienkiej płytki przestaje być ważny.                                                |
