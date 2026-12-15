# Ustawienia i próby nagrań

Stan dokumentu: 2026-12-15

Próbne filmy zrobione przy pisaniu `PLAN.md` na komputerze Rafała (Windows, skala systemu 150%) generatorem z `prezentacja/filmy/`, z `QT_SCALE_FACTOR=2` i współdzielonymi kontekstami OpenGL. Same filmy próbne nie są w repozytorium. Zasięg kolorów to `ColorRange` w °C, `klatka` to czas symulacji na jedną klatkę filmu (30 klatek na sekundę).

## Filmy

| Plik                     | Ustawienia                                                                                                                                                                                                                                    | Długość       | Wynik próby                                                                                                                                                                                 | Waga                            |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------- |
| `tytul.webm`             | jak `render_solver_example` w `filmy_przyklady.py`: stal nierdzewna, 32 x 18 cm, 1 mm, 150 W, promień 6 mm, siatka 640, kolory 20-62, 5M                                                                                                      | 11,4 s, pętla | gotowy kod, film ze szkicu                                                                                                                                                                  | 1,12 MB                         |
| `pytanie.webm`           | stal nierdzewna, 20 x 20 cm, 1 mm, klatka 1/30 s, kolory 20-140, 4M. Plamy grzane kolejno (promień, moc, x, y, czas): 30 mm, 200 W, (0,060; 0,075), 3,0 s; 12 mm, 120 W, (0,145; 0,070), 0,75 s; 5 mm, 60 W, (0,105; 0,135), 0,3 s            | 10 s          | start 138, 124 i 137 °C, po 2 s 130, 94 i 55 °C, po 10 s 105, 52 i 29 °C. Waga z filmu z innym układem plam                                                                                 | 0,59 MB                         |
| `odleglosc.webm`         | stal węglowa, 10 x 10 cm, 2 mm, 200 W, promień 10 mm, 3 s grzania w (0; 0,05), krok 0,05 s, klatka 0,1 s w czasie grzania i 0,5 s potem, do 170 s, kolory 20-28, 1500k                                                                        | 12,1 s        | szczyty po 38,0 s (23,89 °C) i 149,0 s (22,38 °C)                                                                                                                                           | 2,04 MB                         |
| `materialy.webm`         | miedź, stal nierdzewna, laminat, 10 x 10 cm, 2 mm, 80 W, promień 10 mm, kółko o promieniu 26 mm co 4 s, siatka 240, klatka 1/30 s, kolory 20-80, 5M                                                                                           | 8 s           | 41,37, 58,38 i 110,41 °C                                                                                                                                                                    | około 0,7 MB (1,27 MB za 14 s)  |
| `bilans.webm`            | aluminium, 10 x 10 cm, 1,6 mm, źródło 3 x 3 cm, stałe 30 W, h = 10, krok 0,5 s, klatka 2 s, do 900 s, kolory 20-180                                                                                                                           | 15 s          | 176,43 °C, oddaje 29,74 W                                                                                                                                                                   | 3,49 MB przy 2500k, plan: 1500k |
| `aplikacja.webm`         | jak `render_application_example`: domyślna płytka 1 mm, 120 W, promień 10 mm, klatka 0,08 s, ósemka co 6 s                                                                                                                                    | 20 s          | nie nagrany w tej długości, waga z filmu przykładowego (2,70 MB za 8 s)                                                                                                                     | około 6,8 MB przy 3M            |
| `wentylator.webm`        | ustawienia `bilans.webm` w oknie aplikacji, dojście do 900 s bez nagrywania (9 s), potem 30 klatek po 0,001 s, w których h rośnie z 10 na 60, i 300 klatek po 1 s                                                                             | 11 s          | pierwsza klatka 176,43 °C, po 60 s 73,9 °C, po 300 s 56,0 °C                                                                                                                                | 3,31 MB przy 3M                 |
| `wentylator-bilans.webm` | panel bilansu z tego samego przebiegu                                                                                                                                                                                                         | 11 s          | niebieska linia skacze do 176 W i wraca do 30 W                                                                                                                                             | 1,75 MB przy 1500k              |
| `pisanie.webm`           | stal nierdzewna i miedź, 30 x 15 cm, 1 mm, 120 W, promień 6 mm, siatka 400, klatka 1/30 s, napis `HEAT` o wysokości 8,5 cm, margines 3 cm, odstęp liter 0,75 szerokości litery, prędkość 0,20 m/s, 2 klatki przerwy na przejazd, kolory 20-45 | 13,3 s        | pisanie trwa 4,3 s, na stali napis czytelny do końca filmu, na miedzi H i E zlane przed końcem pisania. Wtedy litera H wystaje ponad średnią płytki o 15,4 °C na stali i o 3,4 °C na miedzi | 1,07 MB przy 4M                 |
| `laminat.webm`           | okno, ustawienia domyślne, laminat, palnik w (0,10; 0,10), krok 0,01 s, klatka 0,03 s                                                                                                                                                         | 3,3 s         | po 3,0 s 131,5 °C, ostrzeżenie zapala się po 2,96 s                                                                                                                                         | 1,3 MB                          |
| `laminat-rekord.webm`    | okno, 45 klatek, w których suwaki jadą na 0,2 mm, 200 W i promień 2 mm, potem 1 s grzania w (0,10; 0,10), krok i klatka 0,01 s                                                                                                                | 4,8 s         | po 1,0 s 61 128 °C, temperaturę Słońca mija po 0,23 s filmu                                                                                                                                 | 1,58 MB                         |

Razem około 22 MB, limit z PRD to 25 MB.

## Gotowe filmy, różnice względem prób

Tabela wyżej opisuje próby. Gotowe filmy ważą razem 20,2 MB, a od prób różnią się tak:

- `odleglosc`: kolory 20-27,5, bo przy 20-28 górna liczba na pasku kolorów była ucięta. Na wykresie są dwa punkty podpisane "5 cm" i "10 cm", bez rogu płytki.
- `odleglosc` i `bilans`: mapa 640 px i wykres 820 px szerokości, legenda w prawym dolnym rogu, osie ustawione na sztywno na cały film.
- `aplikacja`: palnik grzeje od drugiej klatki, w 10. sekundzie aluminium zmienia się w stal nierdzewną, a w 18. palnik gaśnie.
- `laminat`: po 3,0 s jest 132,0 °C.
- `laminat-rekord`: suwaki jadą na pauzie, więc grzanie zaczyna się od czasu 0,00 s. Wynik jest ten sam, 61 128 °C.

## Pociągnięcia napisu HEAT

Współrzędne w kwadracie litery od 0 do 1, jedna litera to kilka pociągnięć:

```python
{
    "H": [[(0, 1), (0, 0)], [(0, 0.5), (1, 0.5)], [(1, 1), (1, 0)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.52), (0.8, 0.52)]],
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.22, 0.4), (0.78, 0.4)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
}
```

Odrzucone: `FIZYKA` i płytka 20 x 20 cm, bo litery są mniejsze i zlewają się szybciej, oraz 0,30 m/s, bo kreska robi się kropkowana.

## Co wyszło przy próbach

- Klatki bez sterowania timerem: `next_frame` czeka na sygnał okna, a timer okna tyka dalej w czasie zapisu, więc 100 klatek po 0,01 s dało 1,81 s grzania zamiast 1,00 s. Po zatrzymaniu timera i wołaniu `_on_frame` ręcznie wychodzi dokładnie 1,00 s i 3,00 s.
- Drugie okno albo drugi panel 3D w jednym procesie nie rysuje powierzchni (`GLError 1281`). Pomaga `AA_ShareOpenGLContexts` ustawione przed `QApplication`.
- `QT_ENABLE_HIGHDPI_SCALING=0` psuje układ okna: większe fonty i ucięty lewy panel.
- Panel o rozmiarze logicznym trzy razy mniejszym niż jego miejsce na slajdzie daje napisy osi około 36 px. W pełnym oknie 1600 x 900 napisy mają około 12 px.
- Automatyczny zakres kolorów okna przy prawie równomiernej płytce aluminiowej daje cały czas jasną mapę. Panel karmiony wprost z sesji bierze zakres podany w wywołaniu, więc widać nagrzewanie.
- Wynik na laminacie zależy od tego, jak palnik leży względem węzłów siatki. Przesunięcie o pół oczka daje od 131 do 133,5 °C po 3 s i od 59 do 80 tysięcy stopni przy rekordzie.
- Skończony film (`ended`) po `play()` startuje od nowa. Przewinięcie na `duration` pokazuje tę samą klatkę co koniec filmu (Chromium, oba filmy przykładowe).
- Pętla rozmycia w JavaScripcie: 240 x 240 pikseli, 800 kroków przy r = 0,2 to 72 ms, a wynik odpowiada rozmyciu Gaussa o sigma 17,9 px.
- `\texttt{u += r * (lewy + prawy + gora + dol - 4 * u)}` przechodzi przez `formula` bez błędu i daje 44 kontury.
