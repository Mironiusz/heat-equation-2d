# HEAT2D_ALGORITHM

Stan dokumentu: 2026-12-15

## Cel algorytmu

Algorytm liczy w czasie rzeczywistym rozkład temperatury w płaskiej prostokątnej płytce, której temperatura zmienia się przez przewodzenie w płaszczyźnie, oddawanie ciepła do otoczenia przez obie powierzchnie i krawędzie oraz moc lokalnego źródła i nagrzewnicy prowadzonej myszą. Wynikiem każdej klatki animacji jest pole temperatury na węzłach siatki po przesunięciu czasu o zadane tempo, razem z wartościami w punktach kontrolnych, energią płytki i składowymi jej bilansu, błędem względem rozwiązania dokładnego (w scenariuszu akademickim) i ostrzeżeniem o temperaturze granicznej materiału.

## Pojęcia domenowe

- Scenariusz - zestaw ustawień startowych: akademicki (bezwymiarowy kwadrat), stygnięcie płytki, element z grzaniem i płytka do grzania. Trzy ostatnie to scenariusze SI.
- Płytka - prostokąt o wymiarach $L_x \times L_y$ i grubości $d$ z jednego materiału.
- Materiał - gęstość $\rho$, ciepło właściwe $c$, przewodność w płaszczyźnie $k$, przewodność w poprzek płytki $k_\perp$ i temperatura graniczna (topnienie metalu albo zeszklenie FR4).
- Otoczenie - powietrze o temperaturze $T_{ot}$, które odbiera ciepło ze współczynnikiem przejmowania $h$.
- Źródło elementu - kwadrat o boku $a$ i mocy $P$, stałej albo w cyklu włącz/wyłącz.
- Nagrzewnica - koło o promieniu $R$ i mocy $P_n$ wokół kursora myszy, aktywne przy wciśniętym przycisku.
- Siatka - $N$ węzłów na dłuższym boku płytki, węzły leżą także na krawędziach.
- Krok czasu $\Delta t$ - przyrost czasu jednego kroku metody Cranka-Nicolsona.
- Tempo - czas fizyczny, o który przesuwa się symulacja w jednej klatce animacji.
- Start (restart) - powrót do warunku początkowego: nowa siatka, czas 0, nowa skala stała, wykres od nowa.
- Punkt kontrolny - węzeł najbliższy środkowi płytki, środkowi prawej krawędzi, prawemu górnemu rogowi, a w elemencie z grzaniem także środkowi źródła.

## Wyprowadzenie modelu

### Bilans energii elementu płytki

Weźmy kawałek płytki o polu $\mathrm{d}A$ i grubości $d$. Jego energia cieplna to $\rho c d \, u \, \mathrm{d}A$, gdzie $u(x, y, t)$ to temperatura. Energia rośnie o ciepło wpływające przez boki elementu, maleje o ciepło oddawane przez górną i dolną powierzchnię i rośnie o moc źródeł:

$$
\rho c d \, \frac{\partial u}{\partial t} \, \mathrm{d}A = -\nabla \cdot (d \, \mathbf{q}) \, \mathrm{d}A - 2 h (u - T_{ot}) \, \mathrm{d}A + d \, (q + q_n) \, \mathrm{d}A .
$$

Strumień ciepła w płaszczyźnie opisuje prawo Fouriera $\mathbf{q} = -k \nabla u$. Czynnik 2 przy $h$ bierze się z dwóch powierzchni płytki, a $q$ i $q_n$ to gęstości mocy objętościowej źródła i nagrzewnicy w W/m^3.

### Model cienkiej płytki

Model zakłada, że w grubości płytki temperatura jest stała, więc wystarcza pole dwuwymiarowe. Po podzieleniu przez $d \, \mathrm{d}A$ dostajemy równanie scenariuszy SI:

$$
\rho c \, \frac{\partial u}{\partial t} = k \left( \frac{\partial^2 u}{\partial x^2} + \frac{\partial^2 u}{\partial y^2} \right) - \frac{2 h}{d} (u - T_{ot}) + q + q_n .
$$

Dyfuzyjność cieplna $\alpha = k / (\rho c)$ mówi, jak szybko wyrównuje się temperatura: czas wyrównania na odległości $L$ to rząd $L^2 / \alpha$. Ujście przez powierzchnie daje stałą czasową stygnięcia $\rho c d / (2 h)$.

Źródło elementu ma $q = P / (a^2 d)$ w kwadracie źródła i zero poza nim. Nagrzewnica ma $q_n = P_n \, g / d$, gdzie $g$ to rozkład Gaussa przycięty do koła o promieniu $R$ i znormalizowany tak, że jego całka po kole wynosi 1.

### Warunek Robina na krawędziach

Krawędź płytki ma pole $d \, \mathrm{d}l$ i oddaje ciepło do otoczenia tak samo jak powierzchnia:

$$
-k \, \frac{\partial u}{\partial n} = h \, (u - T_{ot}) ,
$$

gdzie $n$ to kierunek normalny na zewnątrz płytki.

### Liczba Biota

Założenie stałej temperatury w grubości jest dobre, gdy opór przewodzenia w poprzek płytki jest mały wobec oporu przejmowania ciepła, czyli gdy liczba Biota

$$
\mathrm{Bi} = \frac{h \, d}{k_\perp}
$$

jest mała. Moduł przyjmuje granicę $\mathrm{Bi} \le 0.1$, więc górna granica współczynnika przejmowania to $h_{max} = \min(100, \; 0.1 \, k_\perp / d)$ W/(m^2 K). Dla metali granica 100 zawsze wygrywa, a dla FR4 ($k_\perp = 0.29$ W/(m K)) wynosi 14.5 przy 2 mm i 5.8 przy 5 mm.

### Energia płytki

Energia płytki liczona względem 0 C to $E = \rho c d \int u \, \mathrm{d}A$. Z równania i warunku Robina:

$$
\frac{\mathrm{d}E}{\mathrm{d}t} = P + P_{n,p} - \int 2 h (u - T_{ot}) \, \mathrm{d}A - \oint h \, d \, (u - T_{ot}) \, \mathrm{d}l ,
$$

gdzie $P_{n,p}$ to część mocy nagrzewnicy, która trafiła na płytkę. W równowadze przy stałej mocy źródła i bez nagrzewnicy moc źródła równa się mocy oddanej.

### Scenariusz akademicki

Postać bezwymiarowa na kwadracie $[0, 1] \times [0, 1]$: $u_t = u_{xx} + u_{yy}$, $u = 0$ na brzegu, $u_0 = \sin(\pi x) \sin(\pi y)$. Rozwiązanie dokładne to $u = e^{-2 \pi^2 t} \sin(\pi x) \sin(\pi y)$ i służy jako wzorzec błędu.

## Dyskretyzacja i stabilność

### Siatka węzłowa i wagi trapezowe

Dłuższy bok płytki ma $N$ węzłów, a krótszy $\mathrm{round}((N - 1) \cdot L_{krótszy} / L_{dłuższy}) + 1$, ale co najmniej 2 (3 w akademickim), więc oczka są prawie kwadratowe. Skrajne węzły leżą na krawędziach.

Każdy węzeł 1D ma wagę trapezową $w$: połowę odległości do każdego sąsiada, więc węzeł na krawędzi ma pół oczka. Węzeł 2D ma pole komórki $w_i = w_x \, w_y$ i długość krawędzi $l_i$ (dla węzła na krawędzi waga z drugiego kierunku, dla rogu suma obu, dla wnętrza zero).

### Równanie węzłowe

Całkowanie równania po komórce węzła daje układ równań zwyczajnych z $C = \rho c d$:

$$
C \, w_i \, \frac{\mathrm{d}u_i}{\mathrm{d}t} = -k d \, (K u)_i - 2 h \, w_i \, (u_i - T_{ot}) - h d \, l_i \, (u_i - T_{ot}) + p_i ,
$$

gdzie $p_i$ to moc źródła i nagrzewnicy w W przypadająca na węzeł, a $K = K_x \otimes W_y + W_x \otimes K_y$ to operator przewodzenia. $K_x$ jest trójdiagonalna: $-1/\Delta x$ dla sąsiadów i suma tych wartości na przekątnej, a $W_x$ to przekątna wag. Wiersze $K$ sumują się do zera, więc przewodzenie tylko przenosi ciepło między węzłami i nie zmienia energii. Człon krawędziowy $h d \, l_i \, u_i$ wchodzi do $K$ jako $h / k$ dodane na końcach przekątnych $K_x$ i $K_y$.

Zapis macierzowy: $M \dot{u} = -A u + b(t)$, gdzie $M = C \, W_x \otimes W_y$, $A = k d \, K_R + 2 h \, W_x \otimes W_y$ ($K_R$ to $K$ z członem Robina), a $b = (2 h \, w + h d \, l) \, T_{ot} + p(t)$.

W scenariuszu akademickim $C = k d = 1$, $h = 0$, a solver liczy tylko węzły wnętrza z brzegiem równym 0. Dla siatki jednorodnej to klasyczny pięciopunktowy laplasjan.

Moc źródła rozkłada się na węzły leżące w kwadracie źródła proporcjonalnie do pola komórki i sumuje się dokładnie do $P$. Moc nagrzewnicy w węźle to $P_n \, g_i \, w_i / S$, gdzie $g_i = \exp(-r_i^2 / (2 \sigma^2))$ w kole $r_i \le R$, $\sigma = R / 2$, a $S$ to suma $g \, \Delta x \, \Delta y$ po wszystkich punktach nieskończonej siatki o kroku płytki leżących w kole. Dzięki temu koło w całości na płytce oddaje dokładnie $P_n$, a koło wystające za krawędź oddaje tylko część.

### Metoda Cranka-Nicolsona

Krok czasu to średnia schematu jawnego i niejawnego:

$$
\left( M + \tfrac{\Delta t}{2} A \right) u^{n+1} = \left( M - \tfrac{\Delta t}{2} A \right) u^{n} + \frac{\Delta t}{2} \left( b^{n} + b^{n+1} \right) .
$$

Moc źródła jest liczona na początku i na końcu kroku (profil cykliczny może się przełączyć w trakcie), a moc nagrzewnicy jest stała w całej klatce. Metoda ma drugi rząd w czasie i w przestrzeni. Ponieważ układ jest liniowy, a przewodzenie nie zmienia energii, zmiana energii w kroku równa się dokładnie średniej trapezowej z mocy dostarczonej minus oddanej, co sprawdzają testy z tolerancją $10^{-9}$.

### Stabilność i oscylacje

Każdy mod własny układu z wartością własną $\mu$ (względem $M$) jest w kroku mnożony przez

$$
r = \frac{1 - \Delta t \, \mu / 2}{1 + \Delta t \, \mu / 2} .
$$

Dla $\mu \ge 0$ zawsze $|r| \le 1$, więc metoda jest stabilna przy każdym $\Delta t$. Najszybszy mod siatki ma $\mu_{max} \approx 8 \alpha / \Delta x^2$, więc gdy $\alpha \Delta t / \Delta x^2 > 1/4$, jego $r$ jest ujemne: mod zmienia znak co krok. Przy bardzo dużym $\alpha \Delta t / \Delta x^2$ wartość $r$ zbliża się do $-1$ i taki mod gaśnie bardzo wolno, co przy ostrych zmianach (włączenie źródła, przyłożenie nagrzewnicy) daje niefizyczne, migające wzory w szachownicę. Przykłady dla wartości startowych: płytka do grzania (aluminium, $\Delta x = 1.0$ mm, $\Delta t = 0.02$ s) ma $\alpha \Delta t / \Delta x^2 = 1.9$ i $r_{max} = -0.77$, więc oscylacja znika po kilkunastu krokach, ale przy $\Delta t = 1$ s jest to już $96$ i $r_{max} = -0.995$. Gaussowski profil nagrzewnicy ma mało składowych o wysokiej częstotliwości, więc łagodzi ten efekt, a zakres suwaka $\Delta t$ ogranicza go z góry.

### Szybka diagonalizacja

Operator jest separowalny, więc układ Cranka-Nicolsona da się rozwiązać bez faktoryzacji dużej macierzy. Najpierw rozwiązywane są dwa uogólnione problemy własne 1D:

$$
K_x V_x = W_x V_x \Lambda_x , \qquad V_x^T W_x V_x = I ,
$$

i to samo w kierunku y. W bazie $V_x \otimes V_y$ macierz $M + \tfrac{\Delta t}{2} A$ jest przekątna:

$$
D_{ij} = C + \tfrac{\Delta t}{2} \, 2 h + \tfrac{\Delta t}{2} \, k d \, (\lambda_{x,i} + \lambda_{y,j}) .
$$

Krok czasu to złożenie prawej strony $R$ i rozwiązanie $u^{n+1} = V_x \left[ (V_x^T R \, V_y) / D \right] V_y^T$ z dzieleniem element po elemencie, czyli cztery mnożenia macierzy gęstych. Przygotowanie kosztuje dwa problemy własne $N \times N$ i powtarza się po zmianie siatki, materiału, $h$, grubości, temperatury otoczenia albo kroku czasu. Moc źródła i nagrzewnicy jest tylko w $R$, więc ruch myszy nie wymaga przygotowania od nowa. Metoda wymaga jednorodnego materiału, prostokąta i tego samego $h$ na wszystkich krawędziach, co model spełnia.

## Ogólna mapa procesu

1. Wczytaj `config/simulation.toml` i sprawdź każde pole: typ, jednostkę, zakres suwaka, granicę Biota dla $h$ i położenie źródła na płytce. Błąd przerywa start z nazwą pola i wartością, więc symulacja nigdy nie startuje z niepełnych danych.
2. Uruchom scenariusz płytka do grzania z ustawieniami z pliku: zbuduj siatkę, współczynniki równania, solver w bazie własnej, rozkład mocy źródła i punkty kontrolne, ustaw pole początkowe, czas 0, pustą skalę stałą i nowy numer startu. Tryb nagrzewnicy jest włączony, animacja stoi w pauzie.
3. Na początku każdej klatki zastosuj zmiany ustawień zebrane od poprzedniej klatki. Zmiana geometrii, siatki, scenariusza albo źródła restartuje symulację, zmiana materiału, $h$, grubości, temperatury otoczenia albo kroku czasu przebudowuje solver na bieżącym polu, a zmiana temperatury początkowej czeka na następny start.
4. Jeśli animacja leci, przesuń czas o tempo: wykonaj tyle pełnych kroków Cranka-Nicolsona, ile mieści się w tempie plus reszcie z poprzedniej klatki, z mocą źródła z profilu i mocą nagrzewnicy z pozycji myszy. W pauzie pole i czas stoją.
5. Złóż wynik klatki: maksimum, punkty kontrolne, błąd albo ostrzeżenie o temperaturze granicznej, rozszerzoną skalę stałą, energię płytki na początku i na końcu klatki oraz ciepło kroków rozbite na źródło, nagrzewnicę, powierzchnie i krawędzie. Okno rysuje z niego widoczne panele i pasek stanu, a panel bilansu zamienia ciepła klatki na moce średnie.

## Szczegółowa kolejność klatki

### 1. Zmiany ustawień

Zmiany z panelu sterowania trafiają do kolejki i są stosowane razem, w kolejności napływu, na początku następnej klatki. Zmiana scenariusza przełącza scenariusz, do którego trafiają kolejne zmiany z tej samej kolejki. Każde ustawienie płytki albo źródła jest po wpisaniu poprawiane: $h$ obcinane do $h_{max}$, a źródło dociągane do płytki. Jeśli choć jedna zmiana ma skutek restartu, następuje jeden restart. W przeciwnym razie zmiana parametru równania przebudowuje solver bez ruszania pola i czasu. Przycisk reset restartuje bieżący scenariusz, a stan odtwarzania się nie zmienia.

### 2. Liczba kroków

Liczba kroków w klatce to $\lfloor (\text{reszta} + \text{tempo}) / \Delta t + 10^{-9} \rfloor$, a niewykorzystany ułamek przechodzi jako reszta do następnej klatki. Przy tempie mniejszym od $\Delta t$ część klatek ma 0 kroków. Liczba kroków nie ma górnego limitu: przy dużym tempie i małym $\Delta t$ spada FPS, a czas fizyczny dalej płynie z tempem.

### 3. Moc nagrzewnicy

Nagrzewnica grzeje tylko wtedy, gdy tryb nagrzewnicy jest włączony, lewy przycisk jest wciśnięty, kursor leży w prostokącie płytki na mapie ciepła i animacja leci. Rozkład mocy jest liczony raz na klatkę dla bieżącej pozycji kursora i stały we wszystkich krokach tej klatki. Gdy koło jest mniejsze od oczka i nie obejmuje żadnego punktu siatki, moc trafia do najbliższego węzła: pełne $P_n$ dla węzła wnętrza, część proporcjonalna do pola komórki dla węzła na krawędzi.

### 4. Kroki czasu

Przed pierwszym krokiem liczona jest energia płytki na początku klatki, współczynnikami po zmianach zastosowanych w punkcie 1, czyli tymi samymi, którymi będzie liczona energia na końcu klatki. W każdym kroku moc źródła jest liczona na jego początku i końcu z profilu: stała albo pełna moc w pierwszych `cycle_on` sekundach każdego okresu `cycle_on + cycle_off` i zero w pozostałej części. Solver składa prawą stronę i rozwiązuje układ w bazie własnej. Równolegle sumowane są osobno, trapezem w czasie, cztery składowe ciepła: ze źródła, z nagrzewnicy na płytce (stała moc razy $\Delta t$), oddane przez powierzchnie i oddane przez krawędzie.

### 5. Wynik klatki

W scenariuszu akademickim liczone jest rozwiązanie dokładne i błąd maksymalny oraz RMS po węzłach wnętrza, a skala kolorów jest stała $[0, 1]$. W scenariuszach SI liczone są: ostrzeżenie (najwyższa temperatura powyżej temperatury granicznej materiału), skala stała i energia płytki $C \sum w_i u_i$ na końcu klatki. Wynik niesie też czas kroków klatki $n_k \Delta t$, energię na początku klatki i cztery składowe ciepła z punktu 4. Klatka bez kroków ma zerowe ciepła i energię na początku równą energii na końcu.

### 6. Rysowanie

Mapa ciepła dostaje pełne pole, powierzchnia 3D pole przerzedzone do najwyżej 200 węzłów na bok, obie z tą samą skalą (stałą albo automatyczną). Wykres w czasie dopisuje punkt, a po zmianie numeru startu zaczyna od nowa. Panel bilansu mocy w klatce z $n_k > 0$ krokami dzieli każde ciepło przez czas kroków $n_k \Delta t$ i dopisuje siedem mocy: dostarczoną (źródło plus nagrzewnica), ze źródła, z nagrzewnicy, oddaną (powierzchnie plus krawędzie), przez powierzchnie, przez krawędzie oraz $\mathrm{d}E/\mathrm{d}t = (E_{koniec} - E_{początek}) / (n_k \Delta t)$. Klatka bez kroków nie dopisuje punktu, a po zmianie numeru startu historia bilansu zaczyna się od nowa. Historia obejmuje wszystkie krzywe, a dane wykresu dostają tylko krzywe zaznaczone w panelu sterowania. W scenariuszu akademickim panel pokazuje napis zamiast wykresu. Panele wyłączone przez użytkownika nie są rysowane. Wszystkie widoczne panele i pasek stanu malują się razem, w jednej rundzie malowania okna na klatkę.

## Reguły domenowe

- Skutki zmian: scenariusz, siatka, wymiary płytki, bok i środek źródła restartują symulację. Materiał, $h$, grubość, temperatura otoczenia, krok czasu, tempo, profil i moc źródła, czasy cyklu, moc i promień nagrzewnicy działają od razu na bieżącym polu. Temperatura początkowa działa od następnego startu.
- Każdy scenariusz pamięta swoje ostatnie ustawienia, więc powrót do scenariusza zastaje je bez zmian. Nagrzewnica ma jedne ustawienia dla wszystkich scenariuszy.
- Po zmianie materiału albo grubości wartość $h$ powyżej nowej granicy $h_{max}$ jest obcinana do granicy bez restartu.
- Źródło po zmianie wymiarów płytki albo swojego boku jest dociągane: bok do $\min(10 \text{ cm}, L_x, L_y)$, środek do przedziału $[a/2, L - a/2]$ w każdym kierunku.
- Tryb nagrzewnicy: akademicki zawsze go wyłącza, wejście do płytki do grzania go włącza, wyjście z niej do innego scenariusza wyłącza, pozostałe przejścia zachowują poprzedni stan. W płytce do grzania tryb da się wyłączyć ręcznie.
- Ostrzeżenie pojawia się, gdy najwyższa temperatura w węzłach przekracza temperaturę graniczną materiału, i znika, gdy spadnie poniżej. Symulacja liczy dalej tym samym liniowym modelem.
- Skala stała przy starcie obejmuje temperaturę otoczenia, temperaturę początkową i bieżące pole. Potem tylko się rozszerza: w górę przy wyższej temperaturze, w dół przy płytce albo otoczeniu chłodniejszym od dotychczasowego minimum. Rozpiętość wynosi co najmniej 10 K, poszerzana w górę od dolnej granicy, więc płytka do grzania startuje ze skalą $[20, 30]$ C.
- Skala automatyczna to minimum i maksimum bieżącej klatki, a przy rozpiętości poniżej 0.01 jest symetrycznie poszerzana do 0.01.
- Błąd w akademickim jest liczony tylko po węzłach wnętrza, bo brzeg ma zadaną wartość 0 i jego doliczenie rozcieńczałoby RMS zależnie od siatki.

## Diagnostyka i summary

Pasek stanu pokazuje czas symulacji (w sekundach albo bezwymiarowy), liczbę kroków w ostatniej klatce, FPS policzone z klatek ostatniej sekundy, najwyższą temperaturę i ostrzeżenie o temperaturze granicznej. "kroki/klatkę: 0" przy tempie mniejszym od $\Delta t$ jest normalne, bo krok wykona się w jednej z kolejnych klatek.

Wynik klatki niesie energię płytki na początku i na końcu klatki oraz ciepło kroków rozbite na cztery składowe. Okno pokazuje je jako moce na wykresie bilansu mocy, a testy sprawdzają nimi bilans energii. Obie energie są liczone tymi samymi współczynnikami, więc zmiana materiału albo grubości na żywo, która zmienia energię płytki bez przepływu ciepła, nie daje skoku $\mathrm{d}E/\mathrm{d}t$. W scenariuszu akademickim energie i ciepła są zerowe, a błąd jest ustawiony tylko tam.

Testy sprawdzają: rząd zbieżności z par siatek $N = 17, 33, 65, 129$ przy $\Delta t = \Delta x / 4$ w przedziale $[1.9, 2.1]$, bilans energii z resztą względną najwyżej $10^{-9}$ we wszystkich scenariuszach SI, bilans mocy w każdej klatce (składowe sumują się do mocy dostarczonej i oddanej z resztą $10^{-12}$, a $|\mathrm{d}E/\mathrm{d}t - (P_d - P_o)| \le 10^{-9} \max(|P_d|, |P_o|)$, także w klatce zmiany materiału i grubości na żywo, w której $\mathrm{d}E/\mathrm{d}t$ różni się od poprzedniej klatki o mniej niż 5%), równowagę elementu przy stałej mocy z $|P_{oddana} - P| / P \le 10^{-6}$ oraz zgodność kroku z faktoryzacją macierzy rzadkiej do $10^{-10}$.
