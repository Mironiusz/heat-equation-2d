# Pomiary: Deczatyzacja kodu

Wyniki z 2026-12-19 na commicie `3091b8d`, komputer Jakuba: Linux, Wayland, 32 wątki procesora, Python 3.14.4, PySide6 6.12.1. Skrypty uruchamia się z katalogu głównego przez `venv/bin/python plans/deczatyzacja-kodu/attachments/<skrypt>`.

## Wzorzec

`wzorzec.py zapisz`, potem `wzorzec.py porownaj`:

| Plik                | Zawartość                                                             |
| ------------------- | --------------------------------------------------------------------- |
| `symulacja.txt`     | 400 klatek, po 100 na scenariusz, ze zmianą każdego ustawienia na żywo |
| `konfiguracja.txt`  | 893 wczytania: poprawny plik i po jednym zepsutym polu                |
| `okno.txt`          | 862 linie: napisy, zakresy i pozycje suwaków w 9 stanach              |
| 9 plików PNG        | zrzuty okna, bez licznika FPS i z pustym panelem 3D                   |

Dwa przebiegi z 8 wątkami BLAS: "Bez różnic.", po 4 s każdy. Przebieg z 8 wątkami porównany z nagranym na 32 różnił się na ostatnich bitach.

Komunikat "QOpenGLWidget: No fbo, cannot render" jest normalny, bo skrypt działa bez ekranu.

## Dane filmów

`filmy_json.py zapisz`, potem `filmy_json.py porownaj`: "Bez różnic.", po 37 s każdy.

| Plik                  | Wobec pliku w repozytorium                                     |
| --------------------- | -------------------------------------------------------------- |
| `bilans.json`         | taki sam                                                       |
| `materialy.json`      | taki sam                                                       |
| `odleglosc.json`      | taki sam                                                       |
| `wentylator.json`     | taki sam                                                       |
| `laminat.json`        | inne liczby, najwyżej o 0.4 stopnia                            |
| `laminat-rekord.json` | nie powstaje, kontrola odrzuca 66 187.5 stopni (dozwolone 60-65 tysięcy) |

Skąd różnica w `laminat`: po 1 s grzania z mocą 200 W, promieniem 2 mm i grubością 0.2 mm najwyższa temperatura zależy od tego, jak palnik leży względem węzłów siatki (oczko 1.005 mm).

| Przesunięcie palnika | Tylko w poziomie | Po skosie |
| -------------------- | ---------------- | --------- |
| 0.0 mm               | 59 316           | 59 316    |
| 0.1 mm               | 61 568           | 62 559    |
| 0.2 mm               | 60 791           | 66 282    |
| 0.3 mm               | 62 094           | 69 438    |
| 0.4 mm               | 63 090           | 74 865    |
| 0.5 mm               | 66 441           | 79 807    |

W repozytorium jest 61 127.5, w oknie bez ekranu wychodzi 66 187.5. Piksel mapy to 0.48 mm, a mysz trafia w cały piksel, czyli w punkt (99.83, 99.77) mm zamiast (100, 100). Symulacja bez okna z palnikiem w tym punkcie daje dokładnie 66 187.5. Podwójna skala okna, której używa nagrywanie, niczego tu nie zmienia.

## Tabela ustawień

`proto_ustawienia.py`: 17 wierszy zgodnych z dzisiejszymi podpisami, jednostkami, miejscami po przecinku, zakresami, skutkami zmian i kluczami TOML. Dzielenie przez przelicznik zamiast mnożenia zmienia 0 etykiet. Odczyt TOML z tabeli: 893 przypadki, 0 innych komunikatów.

## Opisy

`opisy.py`, opis to docstring albo komentarz:

| Katalog              | Linie opisów | Wszystkie linie | Udział | Opisy dłuższe niż 3 linie |
| -------------------- | ------------ | --------------- | ------ | ------------------------- |
| `heat2d/`            | 550          | 2921            | 18.8%  | 63                        |
| `tests/`             | 96           | 1058            | 9.1%   | 1                         |
| `tools/`             | 20           | 82              | 24.4%  | 3                         |
| `prezentacja/filmy/` | 141          | 837             | 16.8%  | 19                        |

## Długość linii 120

Próba na kopii repozytorium:

- ruff: 23 pliki zmienione, 4898 linii rośnie do 5342, zostaje 66 za długich linii (`heat2d/` 27, `tests/` 17, `tools/` 1, `prezentacja/filmy/` 21),
- prettier 3.10.2 w `prezentacja/`: 22 pliki `.js` zmienione, `--debug-check` bez błędów, zostaje 40 za długich linii w 25 plikach.

## Sprawdzenia

`make check`: ruff, prettier i mypy bez uwag, 88 testów, 100% pokrycia `heat2d/` poza GUI.

## Płynność

`make measure-fps N="750"`, sześć razy. Pomiar otwiera okno na cały ekran.

| Kiedy                             | Wyniki                             | Mediana |
| --------------------------------- | ---------------------------------- | ------- |
| `main` przed etapem 1, 2026-12-19 | 31.7, 33.2, 33.1, 33.2, 33.1, 35.1 | 33.2    |
| po etapie 3                       |                                    |         |
| po etapie 4                       |                                    |         |
