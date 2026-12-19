# Model fizyczny i metoda numeryczna

Skąd biorą się równania, które liczy aplikacja, i jak są rozwiązywane. Opcje i wykresy opisuje [JAK_DZIALA_SYMULACJA.md](../JAK_DZIALA_SYMULACJA.md).

Symbole używane we wzorach:

- $u$ - temperatura płytki, $T_{ot}$ - temperatura otoczenia,
- $L_x$, $L_y$, $d$ - szerokość, wysokość i grubość płytki,
- $\rho$, $c$ - gęstość i ciepło właściwe materiału,
- $k$, $k_\perp$ - przewodność w płaszczyźnie płytki i w poprzek,
- $h$ - współczynnik przejmowania ciepła,
- $P$, $a$ - moc i bok kwadratowego źródła elementu,
- $P_n$, $R$ - moc i promień nagrzewnicy,
- $N$ - liczba węzłów siatki na dłuższym boku płytki,
- $\Delta x$, $\Delta y$, $\Delta t$ - odległości między węzłami i krok czasu.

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

jest mała. Aplikacja przyjmuje granicę $\mathrm{Bi} \le 0.1$, więc górna granica współczynnika przejmowania to $h_{max} = \min(100, \; 0.1 \, k_\perp / d)$ W/(m^2 K). Dla metali granica 100 zawsze wygrywa, a dla FR4 ($k_\perp = 0.29$ W/(m K)) wynosi 14.5 przy 2 mm i 5.8 przy 5 mm.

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

Krok czasu to złożenie prawej strony $B$ i rozwiązanie $u^{n+1} = V_x \left[ (V_x^T B \, V_y) / D \right] V_y^T$ z dzieleniem element po elemencie, czyli cztery mnożenia macierzy gęstych. Przygotowanie kosztuje dwa problemy własne $N \times N$ i powtarza się po zmianie siatki, materiału, $h$, grubości, temperatury otoczenia albo kroku czasu. Moc źródła i nagrzewnicy jest tylko w $B$, więc ruch myszy nie wymaga przygotowania od nowa. Metoda wymaga jednorodnego materiału, prostokąta i tego samego $h$ na wszystkich krawędziach, co model spełnia.
