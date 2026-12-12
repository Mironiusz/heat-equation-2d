# Pomiary i sprawdzenia do PLAN.md

Stan dokumentu: 2026-12-10

Sprzęt: AMD Ryzen 9 9950X3D (16 rdzeni, 32 wątki), 61.6 GB RAM, NVIDIA GeForce RTX 5080, monitor z odświeżaniem 120 Hz (wniosek z limitu 120 FPS w pomiarze rysowania). Środowisko: `venv/` z Pythonem 3.13.14, numpy 2.5.5 (OpenBLAS 0.3.34, `MAX_THREADS=24`), scipy 1.18.1, PySide6-Essentials 6.12.1, pyqtgraph 0.14.0, PyOpenGL 3.1.10.

## Solver Cranka-Nicolsona

Skrypt: [bench_solver.py](bench_solver.py), komenda `venv/Scripts/python.exe attachments/bench_solver.py 0.5 100 200 300 400 500 700 1000 1400`. Płytka aluminiowa 20 x 20 cm, grubość 2 mm, `h = 10`, `dt = 0.5 s`, siatka N x N węzłów.

| N    | splu: faktoryzacja | splu: krok | diagonalizacja: przygotowanie | diagonalizacja: krok | różnica wyników | CG + Jacobi |
| ---- | ------------------ | ---------- | ----------------------------- | -------------------- | --------------- | ----------- |
| 100  | 11.8 ms            | 0.46 ms    | 3.9 ms                        | 0.16 ms              | 2.4e-13         | 3.0 ms      |
| 200  | 75.4 ms            | 3.14 ms    | 10.4 ms                       | 0.93 ms              | 6.3e-13         | 108.9 ms    |
| 300  | 180.6 ms           | 7.25 ms    | 32.5 ms                       | 1.11 ms              | 1.6e-12         | 214.9 ms    |
| 400  | 422.3 ms           | 15.97 ms   | 56.4 ms                       | 1.69 ms              | 3.1e-12         | 379.3 ms    |
| 500  | 670.3 ms           | 27.06 ms   | 86.5 ms                       | 2.48 ms              | 2.7e-12         | 670.4 ms    |
| 700  | 1694.0 ms          | 52.99 ms   | 146.3 ms                      | 4.41 ms              | 9.8e-12         | 1609.3 ms   |
| 1000 | 5250.3 ms          | 123.92 ms  | 246.6 ms                      | 10.29 ms             | 5.3e-12         | 4294.8 ms   |
| 1400 | pominięte          | pominięte  | 406.9 ms                      | 34.76 ms             | -               | 16995.6 ms  |

Iloczyn prawej strony (macierz rzadka razy wektor): N=200 0.07 ms, N=500 0.95 ms, N=700 1.99 ms, N=1000 4.52 ms, N=1200 6.49 ms.

## Rysowanie

Skrypt: [bench_render.py](bench_render.py), komenda `venv/Scripts/python.exe attachments/bench_render.py 200 300 500 700 1000`. Okno 1600 x 900, mapa ciepła (`ImageItem`), powierzchnia 3D (`GLSurfacePlotItem`, shader `heightColor`), wykres w czasie, nowe pole w każdej klatce. Wartość 120 FPS to limit synchronizacji z monitorem.

| N    | 3D pełne             | 3D przerzedzone do 200 na bok |
| ---- | -------------------- | ----------------------------- |
| 200  | 93.1 FPS (10.74 ms)  | 120.4 FPS (8.31 ms)           |
| 300  | 120.5 FPS (8.30 ms)  | 120.4 FPS (8.30 ms)           |
| 500  | 116.8 FPS (8.56 ms)  | 120.5 FPS (8.30 ms)           |
| 700  | 80.0 FPS (12.49 ms)  | 112.4 FPS (8.90 ms)           |
| 1000 | 45.7 FPS (21.87 ms)  | 106.9 FPS (9.35 ms)           |

## Zrzut okna z panelem OpenGL

Skrypt: [check_grab.py](check_grab.py). `QWidget.grab()` całego okna z `GLViewWidget`: lewa połowa (mapa) 278 różnych kolorów, prawa (OpenGL) 281 różnych kolorów, więc zawartość 3D trafia do zrzutu.

## Prototyp tolerancji

Skrypt: [proto_checks.py](proto_checks.py).

Scenariusz akademicki, `dt = dx / 4`, `t = 0.125`, błąd po węzłach liczonych przez solver (wnętrze kwadratu):

| N   | kroki | błąd max  | błąd RMS  |
| --- | ----- | --------- | --------- |
| 17  | 8     | 9.893e-04 | 5.276e-04 |
| 33  | 16    | 2.468e-04 | 1.274e-04 |
| 65  | 32    | 6.167e-05 | 3.132e-05 |
| 129 | 64    | 1.541e-05 | 7.768e-06 |

Rząd z par: max 2.0031, 2.0008, 2.0002, RMS 2.0504, 2.0239, 2.0116.

Bilans energii, płytka aluminiowa 10 x 6 cm, 1.6 mm, Robin na krawędziach, ujście przez powierzchnie, źródło 5 W w cyklu 60/60 s, 200 kroków po 0.5 s: zmiana energii 206.4009 J, ciepło netto 206.4009 J, reszta 2.1e-11 J, względnie 1.0e-13.

## Biblioteki

- PyPI (`pip index versions`, 2026-12-10): numpy 2.5.5, scipy 1.18.1, PySide6 i PySide6-Essentials 6.12.1, pyqtgraph 0.14.0, PyOpenGL 3.1.10, pytest 9.2.0, pytest-cov 7.1.0, ruff 0.17.7, mypy 2.4.1, setuptools 84.2.1. npm: prettier 3.10.2.
- Metadane PyPI: pyqtgraph 0.14.0 wymaga `numpy>=1.25.0` i `colorama`, Python `>=3.10`. PySide6 6.12.1 (pełny) ciągnie `PySide6_WebEngine` i `PySide6_Pdf`, a PySide6-Essentials tylko `shiboken6`. scipy 1.18.1 wymaga `numpy<2.8,>=2.0.0`.
- Po instalacji: `pyqtgraph.Qt.QT_LIB == "PySide6"`, `pyqtgraph.opengl` ma `GLViewWidget` i `GLSurfacePlotItem`, import `PySide6.QtOpenGLWidgets` działa z samym PySide6-Essentials.
- `py.typed`: jest w numpy, PySide6, shiboken6; brak w scipy, pyqtgraph, OpenGL.
