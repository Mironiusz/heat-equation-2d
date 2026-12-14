# Pomiary: Bilans mocy na żywo

Stan: 2026-12-14. Komputer autora: Linux, Wayland, AMD Ryzen 9 9950X3D, dwa monitory 2560 x 1440 przy 143.87 Hz, `venv/bin/python` 3.14.4.

## Prototyp bilansu na klatkę

Skrypt: [proto_balance.py](proto_balance.py), uruchomiony z korzenia repozytorium na kodzie z commita `c95d689`, bez zmian w pakiecie. Siatka 200, wartości startowe z `config/simulation.toml`. Reszta to `|dE/dt - (P_d - P_o)| / max(|P_d|, |P_o|)` w pojedynczej klatce, najgorsza w przebiegu.

```
stygnięcie, 400 klatek: reszta 2.01e-12, pierwsza klatka oddana 74.103 W, powierzchnie 71.891 W, krawędzie 2.156 W, dE/dt -74.103 W
płytka do grzania, nagrzewnica w środku, 400 klatek: reszta 1.83e-11, dostarczona 20.0000 W
płytka do grzania, nagrzewnica 3 mm od krawędzi, 100 klatek: reszta 2.11e-11, dostarczona 14.9776 W
element, profil stały, 1900 klatek: reszta 1.48e-11, pierwsza klatka dE/dt 4.9936 W
  t = 900.0 s: dostarczona 5.0000 W, oddana 4.9570 W, różnica 0.860%, dE/dt 0.0430 W
element, cykl 60 s / 60 s, 600 klatek: reszta 3.62e-11
stygnięcie, stal -> aluminium i 3 mm w klatce 20: reszta 8.42e-12, dE/dt w klatkach 18-22: -72.11, -72.00, -72.94, -72.84, -72.74 W
```

Wnioski:

- reszta na klatkę jest co najmniej 28 razy mniejsza od progu 1e-9 z kryterium 6 PRD,
- liczby z kryteriów 2, 3 i 5 PRD zgadzają się z prototypem,
- energia na początku klatki liczona współczynnikami po zmianie na żywo nie daje piku `dE/dt` w klatce zmiany materiału i grubości (zmiana o 1.3%).

## Zagnieżdżony QSplitter

Skrypt jednorazowy w Qt offscreen (PySide6 6.12.1): splitter pionowy z etykietą u góry i poziomym splitterem z dwiema etykietami na dole, okno 800 x 600.

| Stan                               | Wynik                                                |
| ---------------------------------- | ---------------------------------------------------- |
| oba dolne widoczne, bez `setSizes` | szerokości 371 i 425 px                              |
| prawy dolny ukryty                 | lewy dolny 800 px                                    |
| oba dolne ukryte                   | dolny splitter 0 px wysokości, górna etykieta 596 px |

## Sprawdzenia przed zmianą

Wołane bezpośrednio z `venv/bin/python`, bo `make` woła `venv/Scripts/python.exe`:

- `pytest --cov`: 78 testów, 1.83 s, pokrycie 100% z gałęziami,
- `ruff format --check .`, `mypy`, `prettier --check "**/*.md"`: bez błędów,
- `ruff check .`: 2 błędy, `RUF059` w `plans/rownanie-ciepla-2d/attachments/bench_solver.py:56` i `RUF007` w `plans/rownanie-ciepla-2d/attachments/proto_checks.py:67`.

## Pomiar płynności

Do uzupełnienia przy wdrożeniu: pomiar bazowy N = 750 na obecnym oknie (krok 1 planu) i pomiar z panelem bilansu i siedmioma krzywymi (krok 6 planu).
