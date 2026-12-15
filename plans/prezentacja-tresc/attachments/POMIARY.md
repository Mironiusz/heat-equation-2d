# Pomiary do prezentacji

Stan dokumentu: 2026-12-15

Liczby, które padają na slajdach, policzone solverem aplikacji z ustawieniami dostępnymi na jej suwakach. Polecenie z katalogu głównego repozytorium:

```powershell
venv/Scripts/python.exe plans/prezentacja-tresc/attachments/liczby_do_slajdow.py
```

Na Linuksie zamiast `venv/Scripts/python.exe` jest `venv/bin/python`.

| Slajd (`id`) | Ustawienia                                                                                                                         | Wynik                                                                                             |
| ------------ | ---------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `odleglosc`  | stal węglowa, 10 x 10 cm, 2 mm, palnik 200 W, promień 10 mm, 3 s na środku lewej krawędzi                                          | najcieplej po 38 s na środku płytki (23,9 °C) i po 149 s na prawej krawędzi (22,4 °C), iloraz 3,9 |
| `materialy`  | 10 x 10 cm, 2 mm, palnik 80 W, promień 10 mm, 8 s po kółku                                                                         | miedź 41,4 °C, stal nierdzewna 58,4 °C, laminat 110,5 °C                                          |
| `materialy`  | stałe z `config/simulation.toml`                                                                                                   | dyfuzyjność 116,60, 3,95 i 0,44 mm^2/s, stosunek miedzi do laminatu 266                           |
| `bilans`     | aluminium, 10 x 10 cm, 1,6 mm, źródło 3 x 3 cm, stała moc 30 W, h = 10, 900 s                                                      | 176 °C, płytka oddaje 29,74 W                                                                     |
| `wentylator` | dalszy ciąg poprzedniego, h zmienione na żywo na 60                                                                                | po 1 s oddaje 176 W, po 60 s ma 74 °C, po 120 s 59 °C, po 300 s 56 °C i oddaje 30,0 W             |
| `pisanie`    | 20 x 20 cm, 1 mm, palnik 120 W, promień 6 mm, jedna prosta kreska 12 cm w niecałą sekundę                                          | stal nierdzewna: 45, 37 i 30 °C po 1, 3 i 10 s; miedź: 26, 24 i 22 °C                             |
| `laminat`    | ustawienia domyślne scenariusza "Płytka do grzania" poza materiałem i krokiem czasu 0,01 s (20 x 20 cm, 2 mm, 20 W, promień 10 mm) | po 3 s laminat 131 °C i ostrzeżenie, miedź 27 °C                                                  |
| `laminat`    | laminat 0,2 mm, palnik 200 W, promień 2 mm, siatka domyślna 200 węzłów                                                             | po 1 s 59 316 °C                                                                                  |
| `pod-spodem` | miedź, 20 cm, 750 węzłów, warunek stabilności prostej pętli                                                                        | krok najwyżej 0,153 ms, czyli 6541 kroków na sekundę symulacji                                    |
| `pod-spodem` | `plans/rownanie-ciepla-2d/attachments/POMIARY.md`, N = 700                                                                         | 4,4 ms na krok                                                                                    |

Uwagi:

- Rekord na laminacie to wynik modelu, a nie prawdziwa temperatura. Model nie zna topnienia ani parowania, a przy płytce 10 x 10 cm wynik rośnie z gęstością siatki: od 59 do 69 tysięcy stopni dla 100-750 węzłów. Wynik zależy też od położenia palnika względem węzłów siatki: na nagraniu z okna wychodzi 61 128 °C. Na slajdzie mówimy więc "ponad 60 tysięcy".
- Na slajdzie `pisanie` liczby dotyczą jednej prostej kreski. Przy całym napisie robionym 5 s cała płytka jest trochę cieplejsza, a pierwsza litera na miedzi jest pod koniec tylko o kilka stopni cieplejsza od tła (28,7 °C przy średniej 24,3 °C). Na stali ma wtedy 50,6 °C przy średniej 23,9 °C.
- Temperatura powierzchni Słońca to 5772 K, czyli 5499 °C. To nominalna temperatura efektywna z rezolucji B3 IAU z 2015 roku ([arXiv:1510.07674](https://arxiv.org/abs/1510.07674)).
