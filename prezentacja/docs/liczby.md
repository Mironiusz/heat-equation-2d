# Skąd są liczby na slajdach

Większości liczb pilnuje generator filmów: gdy wynik symulacji nie zgadza się ze slajdem, film nie powstanie (`require_rounded` w `filmy/`). Tu są te, które trzeba sprawdzić samemu.

| Slajd (`id`) | Liczba                                 | Skąd                                                                                                                                                                                   |
| ------------ | -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `materialy`  | dyfuzyjność ponad 260 razy większa     | stałe z `config/simulation.toml`: miedź 116,6 mm^2/s, laminat 0,438 mm^2/s, czyli 266 razy                                                                                             |
| `pisanie`    | 37 i 24 °C po 3 s, 30 i 22 °C po 10 s  | scenariusz "Płytka do grzania", grubość 1 mm, palnik 120 W, promień 6 mm, jedna prosta kreska 12 cm w niecałą sekundę; najwyższa temperatura płytki, czas liczony od zgaszenia palnika |
| `laminat`    | powierzchnia Słońca 5 500 °C           | 5772 K, czyli 5499 °C, z rezolucji B3 Międzynarodowej Unii Astronomicznej z 2015 roku ([arXiv:1510.07674](https://arxiv.org/abs/1510.07674))                                           |
| `pod-spodem` | ponad sześć tysięcy kroków na sekundę  | prosta pętla jest stabilna przy kroku do `dx^2 / (4 * alpha)`; miedź, płytka 20 cm i 750 węzłów dają 0,153 ms, czyli 6541 kroków na sekundę symulacji                                  |
| `pod-spodem` | około 4 ms na krok przy siatce 700x700 | 4,4 ms to same cztery mnożenia macierzy, zmierzone na Ryzenie 9 9950X3D; cały krok solvera razem z prawą stroną układu trwa tam około 6 ms                                             |

Rekord ze slajdu `laminat` to wynik modelu, a nie prawdziwa temperatura, bo model nie zna topnienia ani parowania. Zależy też od siatki i od tego, jak palnik leży względem węzłów: na płytce 10 x 10 cm wychodzi od 59 do 69 tysięcy stopni dla 100-750 węzłów, a na filmie 61 128 °C. Dlatego na slajdzie jest "ponad 60 tysięcy".
