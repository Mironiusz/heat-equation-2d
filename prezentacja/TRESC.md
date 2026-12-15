# Treść prezentacji

Stan dokumentu: 2026-12-15, propozycja agenta do przeredagowania

Ten plik jest źródłem prawdy o treści. Zmiany robimy tutaj, a agent przenosi je do slajdów w `src/slides/`.

- Nagłówek slajdu to numer, tytuł widoczny na slajdzie i czas.
- Nad linią `---` jest tekst do powiedzenia, pod nią to, co widać na slajdzie.
- `[klik]` w tekście to jedno kliknięcie pilota. Opis dla HTML mówi po kolei, co się wtedy dzieje.
- `id` zostaje bez zmian także po zmianie kolejności albo tytułu, bo po nim agent znajduje slajd.
- Czas liczymy jako 100 słów na minutę, razem z klikaniem.

## Część 1: Zjawisko (Rafał)

### Slajd 1: Równanie ciepła w 2D (0:25)

`id: tytul`

#### Treść do powiedzenia

- aplikacja, która symuluje rozchodzenie się ciepła w płaskiej płytce
- filmy w tle też są nagrane naszym programem.
- ja opowiem o samym zjawisku i o tym, skąd się bierze równanie ciepła, a Kuba pokaże, co fajnego da się zrobić w naszej aplikacji.

---

Równanie ciepła w 2D

Rafał Mironko, Jakub Mieczkowski

#### Opis dla HTML

Film na cały slajd: palnik wypisuje na blasze symbol laplasjanu, a napis powoli się rozpływa. Film leci w pętli, tytuł i autorzy dopisują się pod spodem.

### Slajd 2: Co się stanie z gorącymi plamami na blasze (0:50)

`id: pytanie`

#### Treść do powiedzenia

- to jest zimna blacha podgrzana palnikiem w trzech miejscach

[klik] Obok ta sama blacha, tylko że temperatura jest wysokością

[klik] Gasimy palnik. Ciepło się rozchodzi i temperatura się wyrównuje. Wąskie górki znikają dużo szybciej niż szerokie.

- jak to dokładnie policzyć, czyli wiedzieć, jaka będzie temperatura w każdym punkcie po sekundzie albo po minucie?
- Właśnie do tego służy równanie ciepła.

---

Wysokość to temperatura

#### Opis dla HTML

Nagranie z aplikacji: tylko mapa ciepła i powierzchnia 3D, obok siebie.

- Wejście: pierwsza klatka nagrania, widać samą mapę z trzema gorącymi plamami o różnej szerokości
- Klik 1: odsłania się powierzchnia 3D, pojawia się podpis
- Klik 2: rusza nagranie, górki się rozpływają, wąskie wyraźnie szybciej

### Slajd 3: Ciepło płynie z gorącego do zimnego (1:05)

`id: fourier`

#### Treść do powiedzenia

- metalowy pręt: z lewej gorący, z prawej zimny, nad nim wykres temperatury
- ciepło płynie od gorącego końca do zimnego, jak w łyżeczce zostawionej w herbacie

[klik] Opisuje to prawo Fouriera.

- q to strumień, czyli ile ciepła przepływa w każdej sekundzie
- pochodna to nachylenie wykresu
- k mówi, jak dobrze materiał przewodzi
- minus, bo ciepło płynie w dół wykresu

[klik] Im bardziej stromy wykres, tym szybciej płynie ciepło.

- gdzie płasko, tam nie płynie nic, nawet jeśli jest bardzo gorąco
- liczy się tylko różnica temperatur

---

$$
q = -k \, \frac{\partial u}{\partial x}
$$

- q: strumień ciepła
- u: temperatura
- k: przewodność materiału

#### Opis dla HTML

- Wejście: pręt pokolorowany temperaturą, nad nim wykres temperatury
- Klik 1: pisze się wzór, na wykresie pojawia się styczna, a pod nią strzałka strumienia
- Klik 2: styczna jedzie po wykresie, strzałka rośnie tam, gdzie stromo, i znika tam, gdzie płasko

### Slajd 4: Każdy punkt dąży do średniej swoich sąsiadów (1:25)

`id: sasiedzi`

#### Treść do powiedzenia

- przybliżamy pręt, zostają trzy punkty obok siebie
- wysokość to znowu temperatura

[klik] Środkowy punkt jest cieplejszy niż średnia sąsiadów, więc stygnie.

- z prawa Fouriera: oddaje więcej ciepła, niż dostaje

[klik] Gdyby był zimniejszy od średniej, to by się ogrzewał.

- każdy punkt dąży do średniej swoich sąsiadów, tym szybciej, im bardziej się od niej różni

[klik] Szybkość zmiany temperatury jest proporcjonalna do średniej sąsiadów minus temperatura naszego punktu.

[klik] Teraz trochę porządków.

- mnożymy przez dwa, dzielimy przez kwadrat odległości między punktami
- stałe materiału zbieramy w jedną liczbę alfa
- z tego wzoru korzysta też nasz program

[klik] Punkty coraz bliżej siebie, więc wychodzi druga pochodna temperatury po położeniu.

- to już całe równanie ciepła w jednym wymiarze

---

$$
\frac{\partial u_2}{\partial t} \sim \frac{u_1 + u_3}{2} - u_2
$$

$$
\frac{\partial u_2}{\partial t} = \alpha \, \frac{u_1 - 2 u_2 + u_3}{\Delta x^2}
$$

$$
\frac{\partial u}{\partial t} = \alpha \, \frac{\partial^2 u}{\partial x^2}
$$

#### Opis dla HTML

- Wejście: trzy słupki obok siebie, wysokość to temperatura
- Klik 1: między sąsiadami pojawia się linia średniej, środkowy punkt jedzie w dół, w jej stronę
- Klik 2: środkowy punkt startuje pod linią i jedzie w górę
- Klik 3: pisze się pierwszy wzór
- Klik 4: pierwszy wzór przechodzi w drugi, te same znaki jadą na nowe miejsca
- Klik 5: drugi wzór przechodzi w trzeci

### Slajd 5: W dwóch wymiarach działa ta sama zasada (0:40)

`id: dwa-wymiary`

#### Treść do powiedzenia

- płytka ma dwa wymiary, ale zasada jest ta sama

[klik] Dochodzą sąsiedzi z góry i z dołu, więc dodajemy drugą pochodną w drugim kierunku.

[klik] Taka suma nazywa się laplasjan i ma swój własny symbol.

- to on był wypisany na pierwszym slajdzie
- dalej mówi, jak bardzo punkt różni się od średniej sąsiadów

---

$$
\frac{\partial u}{\partial t} = \alpha \, \Big( \frac{\partial^2 u}{\partial x^2} + \frac{\partial^2 u}{\partial y^2} \Big)
$$

$$
\frac{\partial u}{\partial t} = \alpha \, \nabla^2 u
$$

#### Opis dla HTML

- Wejście: siatka punktów widziana z góry, podświetlony punkt i jego lewy i prawy sąsiad, obok równanie w jednym wymiarze
- Klik 1: podświetlają się sąsiedzi z góry i z dołu, w równaniu dochodzi druga pochodna po y
- Klik 2: nawias zamienia się w symbol laplasjanu

### Slajd 6: Równanie ciepła to rozmycie zdjęcia (0:50)

`id: rozmycie`

#### Treść do powiedzenia

- dążenie do średniej sąsiadów da się napisać w jednej linijce
- suma czterech sąsiadów minus cztery razy nasz punkt, a kawałek tego dodajemy do obecnej wartości

[klik] Zamiast płytki zdjęcie, a jasność piksela to temperatura. Puszczamy tę linijkę w pętli.

- wychodzi zwykłe rozmycie Gaussa, jak w każdym programie graficznym

[klik] Najpierw znikają szczegóły i szum, a duże kształty trzymają się długo.

- z ciepłem tak samo, dlatego na początku wąskie górki zniknęły szybciej niż szerokie

---

```python
u += r * (lewy + prawy + gora + dol - 4 * u)
```

Zdjęcie: jasność piksela. Płytka: temperatura

#### Opis dla HTML

- Wejście: linijka kodu, obok ostre zdjęcie w odcieniach szarości
- Klik 1: zdjęcie zmienia kolory na skalę temperatury, pętla rusza i obraz lekko się rozmywa
- Klik 2: rozmywa się dalej, szczegóły są już niewidoczne, duże kształty jeszcze tak

### Slajd 7: Dwa razy dalej znaczy cztery razy dłużej (0:50)

`id: odleglosc`

#### Treść do powiedzenia

- praktyczna zasada, która wychodzi z równania ciepła

[klik] Grzejemy stalową płytkę przez trzy sekundy przy lewej krawędzi i patrzymy, kiedy ciepło dojdzie dalej.

- 5 cm od krawędzi: najcieplej po 38 sekundach
- 10 cm od krawędzi: dopiero po 149

[klik] Droga dwa razy dłuższa, a czas prawie cztery razy dłuższy, bo rośnie z kwadratem odległości.

- dwa razy grubszy kotlet smaży się około cztery razy dłużej
- duże mięso potrafi siedzieć w piekarniku pół dnia

---

| Odległość od grzanej krawędzi | Najcieplej po |
| ----------------------------- | ------------- |
| 5 cm                          | 38 s          |
| 10 cm                         | 149 s         |

#### Opis dla HTML

Nagranie z aplikacji: mapa ciepła i wykres w czasie z punktami na środku i na prawej krawędzi. Stal węglowa, 10 x 10 cm.

- Wejście: pierwsza klatka nagrania
- Klik 1: rusza nagranie w przyspieszeniu, po każdym szczycie na wykresie pojawia się wiersz tabeli
- Klik 2: przy wierszach pojawia się "2 razy dalej" i "4 razy dłużej"

### Slajd 8: Ten sam palnik, trzy różne materiały (1:00)

`id: materialy`

#### Treść do powiedzenia

- zasada ta sama dla każdego materiału, ale tempo już nie
- trzy płytki o takich samych wymiarach: miedź, stal nierdzewna i laminat, z którego robi się płytki drukowane

[klik] Każdą grzejemy tak samo przez osiem sekund.

- miedź: około 40 stopni, ciepło od razu rozchodzi się na boki
- stal: prawie 60
- laminat: około 110, ciepło prawie nie rusza się z miejsca

[klik] Odpowiada za to głównie alfa z równania, czyli dyfuzyjność.

- w miedzi ponad 260 razy większa niż w laminacie
- dlatego na płytkach drukowanych ciepło od układów odprowadza się miedzią

---

|                              | Miedź | Stal nierdzewna | Laminat FR4 |
| ---------------------------- | ----- | --------------- | ----------- |
| Najwyższa temperatura po 8 s | 41 °C | 58 °C           | 110 °C      |
| Dyfuzyjność alfa w mm^2/s    | 117   | 4,0             | 0,44        |

#### Opis dla HTML

Trzy nagrania mapy ciepła z aplikacji obok siebie, z tą samą skalą kolorów. Płytki 10 x 10 cm, 2 mm, palnik 80 W.

- Wejście: trzy zimne płytki z nazwami materiałów
- Klik 1: ruszają nagrania, palnik jeździ po kółku, pod płytkami na żywo najwyższa temperatura
- Klik 2: pod temperaturami pojawiają się dyfuzyjności

### Slajd 9: Prawdziwa płytka oddaje ciepło powietrzu (1:00)

`id: plytka`

#### Treść do powiedzenia

- prawdziwa płytka też stygnie, więc patrzymy na nią z boku
- lewa strona równania: ile ciepła zostaje w kawałku płytki
- prawa strona: na razie samo przewodzenie

[klik] Gorąca płytka oddaje ciepło powietrzu tak samo jak kubek z herbatą.

- im większa różnica temperatur, tym szybciej stygnie
- h mówi, jak mocno powietrze chłodzi, z wentylatorem rośnie
- dwójka, bo płytka stygnie i górą, i dołem

[klik] Na końcu dochodzi moc, którą sami dostarczamy, na przykład palnikiem.

- to już pełne równanie, które rozwiązuje nasza aplikacja

---

$$
\rho c d \, \frac{\partial u}{\partial t} = k d \, \nabla^2 u - 2 h \, (u - T_{ot}) + p
$$

- Przewodzenie w płytce
- Oddawanie ciepła powietrzu
- Moc palnika

#### Opis dla HTML

- Wejście: przekrój płytki z boku, strzałki przewodzenia w środku, lewa strona równania i pierwszy człon po prawej z podpisem
- Klik 1: strzałki z góry i z dołu płytki, dopisuje się człon oddawania ciepła z podpisem
- Klik 2: palnik nad płytką, dopisuje się moc z podpisem

### Slajd 10: Płytka nagrzewa się, aż oddaje tyle, ile dostaje (1:00)

`id: bilans`

#### Treść do powiedzenia

- przykład, który każdy ma w komputerze, czyli procesor
- w aplikacji: aluminiowa płytka, która na środku cały czas dostaje 30 watów

[klik] Czerwona linia to moc, którą płytka dostaje, a niebieska to moc, którą oddaje powietrzu.

- zimna płytka prawie nic nie oddaje, więc szybko się nagrzewa
- im cieplejsza, tym więcej oddaje, aż linie się spotykają i temperatura staje w miejscu

[klik] Staje na 176 stopniach, a tego prawdziwy procesor by nie wytrzymał.

- przydałby się wentylator, ale ten włączy już Kuba, który pokaże, co da się robić w naszej aplikacji

---

Po 15 minutach bez wentylatora:

- Dostaje: 30 W
- Oddaje: 29,7 W
- Temperatura: 176 °C

#### Opis dla HTML

Nagranie z aplikacji: mapa ciepła i bilans mocy. Scenariusz "Element z grzaniem", stała moc 30 W, źródło 3 x 3 cm, h = 10.

- Wejście: pierwsza klatka nagrania
- Klik 1: rusza nagranie w przyspieszeniu, 15 minut symulacji w kilkanaście sekund
- Klik 2: pojawiają się trzy liczby, temperatura wyróżniona

## Część 2: Aplikacja (Kuba)

### Slajd 11: Płytka, którą można grzać myszą (1:00)

`id: aplikacja`

#### Treść do powiedzenia

- nagrania, które pokazywał Rafał, są z naszej aplikacji, a tak wygląda całe okno

[klik] Po lewej ustawienia, u góry mapa ciepła i powierzchnia 3D, a na dole wykres temperatury i bilans mocy.

- kursor działa jak palnik: trzymamy przycisk myszy i płytka się grzeje
- prawie wszystko można zmieniać w trakcie: materiał, grubość płytki, moc palnika, temperaturę powietrza
- całość w Pythonie: liczą NumPy i SciPy, a okno jest w PySide6
- teraz trzy rzeczy, które warto wypróbować

---

- Python, NumPy i SciPy
- Okno: PySide6 i pyqtgraph

#### Opis dla HTML

Nagranie całego okna aplikacji na większości slajdu, technologie małym napisem.

- Wejście: pierwsza klatka nagrania
- Klik 1: rusza nagranie, palnik jeździ po płytce po ósemce, w połowie ktoś zmienia materiał

### Slajd 12: Włączamy wentylator (0:50)

`id: wentylator`

#### Treść do powiedzenia

- wracamy do procesora, który Rafał zostawił na 176 stopniach

[klik] Suwak chłodzenia z 10 na 60, czyli mniej więcej tak, jakby ktoś włączył wentylator.

- po minucie 74 stopnie
- po pięciu minutach 56

[klik] Zaraz po włączeniu płytka oddaje prawie sześć razy więcej, niż dostaje, więc szybko stygnie.

- potem linie znowu się spotykają, tylko przy dużo niższej temperaturze
- można też zepsuć wentylator i zgadnąć, ile mamy czasu

---

| Czas od włączenia wentylatora | Temperatura |
| ----------------------------- | ----------- |
| 0                             | 176 °C      |
| 1 minuta                      | 74 °C       |
| 5 minut                       | 56 °C       |

#### Opis dla HTML

Nagranie całego okna aplikacji, dalszy ciąg nagrania ze slajdu `bilans`.

- Wejście: pierwsza klatka, gorąca płytka, 176 stopni
- Klik 1: rusza nagranie, suwak chłodzenia jedzie w prawo, temperatury pojawiają się po kolei
- Klik 2: zbliżenie na bilans mocy, niebieska linia skacze w górę i wraca do czerwonej

### Slajd 13: Po stali da się pisać, po miedzi nie (1:00)

`id: pisanie`

#### Treść do powiedzenia

- palnik chodzi za kursorem, więc da się nim coś napisać
- film z początku prezentacji powstał tak samo, tylko że palnikiem ruszał skrypt

[klik] Po lewej stal nierdzewna, a po prawej miedź. Palnik i napis są takie same.

- na stali napis zostaje na kilkanaście sekund i powoli się rozmywa, tak jak zdjęcie u Rafała
- na miedzi pierwszej litery prawie nie widać, zanim skończymy ostatnią

[klik] Sprawdziliśmy to na jednej prostej kresce.

- po trzech sekundach stal ma jeszcze 37 stopni, a miedź już tylko 24
- do rysowania polecam stal i cienką płytkę

---

|                | Stal nierdzewna | Miedź |
| -------------- | --------------- | ----- |
| Kreska po 3 s  | 37 °C           | 24 °C |
| Kreska po 10 s | 30 °C           | 22 °C |

#### Opis dla HTML

Dwa nagrania mapy ciepła z aplikacji obok siebie. Płytki 1 mm, palnik 120 W, promień 6 mm.

- Wejście: dwie zimne płytki z nazwami materiałów
- Klik 1: ruszają nagrania, na obu płytkach powstaje ten sam napis
- Klik 2: tabela z temperaturą jednej prostej kreski o długości 12 cm, zmierzoną osobno, a nie na napisie z filmu

### Slajd 14: Jak przypalić płytkę drukowaną w trzy sekundy (1:00)

`id: laminat`

#### Treść do powiedzenia

- zmieniamy tylko materiał na laminat, reszta ustawień jest domyślna

[klik] Trzy sekundy pod palnikiem.

- miedź: 27 stopni
- laminat: ponad 130 i zapala się ostrzeżenie, bo w tej temperaturze zaczyna mięknąć
- dlatego przy lutowaniu nie trzyma się lutownicy długo w jednym miejscu

[klik] A co, jeśli naprawdę przesadzimy? Najcieńsza płytka, najmniejszy palnik i pełna moc.

- po jednej sekundzie ponad 60 tysięcy stopni, ponad dziesięć razy więcej niż na powierzchni Słońca
- nasz model nie wie, co to topnienie ani parowanie, więc wyświetla ostrzeżenie i spokojnie liczy dalej

---

- Miedź po 3 s: 27 °C
- Laminat po 3 s: ponad 130 °C
- Powierzchnia Słońca: 5 500 °C
- Nasz rekord po 1 s: ponad 60 000 °C

#### Opis dla HTML

Nagranie całego okna aplikacji.

- Wejście: zimna płytka z laminatu, palnik nad środkiem
- Klik 1: rusza nagranie, licznik temperatury dobija do 130 i na pasku stanu zapala się czerwone ostrzeżenie
- Klik 2: drugie nagranie, suwaki jadą na skrajne wartości, licznik temperatury szybko rośnie i mija temperaturę Słońca

### Slajd 15: Najprostsza pętla wybucha (1:20)

`id: pod-spodem`

#### Treść do powiedzenia

- jeszcze jeden slajd o tym, co jest pod spodem
- Rafał pokazał linijkę, która uśrednia sąsiadów, więc może wystarczy puścić ją w pętli i gotowe

[klik] Po lewej taka pętla, a po prawej nasz program. Start i krok czasu są takie same.

- w kodzie po lewej nie ma błędu
- przy za dużym kroku punkt przeskakuje średnią sąsiadów, potem wraca jeszcze dalej i tak w kółko
- dla miedzi i naszej największej siatki pętla potrzebowałaby ponad sześciu tysięcy kroków na sekundę symulacji

[klik] Dlatego używamy metody Cranka-Nicolsona, która nie wybucha przy żadnym kroku.

- duży układ równań do rozwiązania, u nas sprowadzony do czterech mnożeń macierzy w NumPy
- siatka 700 na 700: około 4 milisekund na krok, więc wszystko działa na żywo

---

- Po lewej: prosta pętla
- Po prawej: nasz program
- Metoda Cranka-Nicolsona: stabilna przy każdym kroku
- Siatka 700 x 700: około 4 ms na krok

#### Opis dla HTML

- Wejście: linijka kodu ze slajdu `rozmycie`, pod nią dwie takie same płytki z gorącym kwadratem
- Klik 1: obie ruszają, prawa spokojnie się rozpływa, lewa zamienia się w szachownicę i wybucha
- Klik 2: lewa gaśnie, przy prawej pojawiają się dwa punkty o metodzie

### Slajd 16: Podsumowanie (0:30)

`id: koniec`

#### Treść do powiedzenia

- każdy punkt płytki dąży do średniej swoich sąsiadów i z tego wychodzi prawie wszystko, co dzisiaj pokazaliśmy
- aplikacja jest włączona, po prezentacji można podejść i samemu coś przypalić
- dzięki za uwagę, chętnie odpowiemy na pytania

---

Każdy punkt dąży do średniej swoich sąsiadów

Kto chce pogrzać płytkę?

#### Opis dla HTML

Film z pierwszego slajdu w tle, przyciemniony, na nim oba napisy. Slajd zostaje na ekranie na czas pytań.
