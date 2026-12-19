# Jak działa symulacja

Ten dokument tłumaczy, co dzieje się w aplikacji: skąd się bierze fizyka, co robi każdy suwak, jak czytać wykresy i jak komputer to wszystko liczy. Każdy wzór jest objaśniony, ale bez wyprowadzenia. Wyprowadzenia, dyskretyzacja i warunki stabilności są w [heat2d/MODULE_ALGORITHM.md](heat2d/MODULE_ALGORITHM.md), a instalacja i uruchomienie w [README.md](README.md).

Wszystkie zrzuty pochodzą z aplikacji (przycisk "Zapisz widok do PNG") i leżą w katalogu `img/`.

## 1. Fizyka

### Przewodzenie: ciepło płynie od gorącego do zimnego

Wsadź metalową łyżeczkę do gorącej herbaty i po chwili rączka parzy. Drewniana łyżka w tej samej herbacie zostaje chłodna. Tak działa przewodzenie: ciepło płynie z miejsc gorących do zimnych, a niektóre materiały przewodzą je dużo lepiej niż inne. Opisuje to prawo Fouriera:

$$
q = -k \, \frac{\partial u}{\partial x}
$$

- $q$ to strumień ciepła, czyli ile watów przepływa przez metr kwadratowy przekroju (W/m^2),
- $k$ to przewodność cieplna materiału w W/(m K), np. 401 dla miedzi, 60.5 dla stali węglowej i 0.81 dla laminatu FR4,
- $u$ to temperatura,
- $\partial u / \partial x$ to spadek temperatury na metr długości, czyli jak stromo zmienia się temperatura w kierunku $x$,
- minus mówi, że ciepło płynie w stronę spadku temperatury, od gorącego do zimnego.

Im większa różnica temperatur na krótkim odcinku i im lepszy przewodnik, tym szybciej płynie ciepło.

### Skąd się bierze równanie ciepła

Weźmy mały kawałek płytki. Jego temperatura rośnie, jeśli więcej ciepła do niego wpływa, niż z niego wypływa. Gdy połączymy to z prawem Fouriera, dostajemy równanie ciepła (w jednym wymiarze, żeby było prościej):

$$
\rho c \, \frac{\partial u}{\partial t} = k \, \frac{\partial^2 u}{\partial x^2}
$$

- $\rho$ to gęstość materiału w kg/m^3,
- $c$ to ciepło właściwe w J/(kg K), czyli ile dżuli trzeba, żeby ogrzać kilogram o jeden stopień,
- $\rho c$ razem mówi, ile energii trzeba, żeby ogrzać o stopień jeden metr sześcienny materiału,
- $\partial u / \partial t$ to szybkość zmiany temperatury w czasie,
- $\partial^2 u / \partial x^2$ to druga pochodna temperatury po położeniu, czyli jej krzywizna.

Krzywizna mówi, czy punkt jest chłodniejszy, czy cieplejszy od średniej swoich sąsiadów. Chłodniejszy się ogrzewa, a cieplejszy stygnie. Dlatego gorące miejsce się rozpływa, zimne się dogrzewa, a równomierny spadek temperatury się nie zmienia. W płytce to samo dzieje się jednocześnie w kierunkach $x$ i $y$.

### Dyfuzyjność: jak szybko wyrównuje się temperatura

Jeśli podzielimy obie strony równania przez $\rho c$, zostaje jedna liczba, która decyduje o tempie wyrównywania temperatury:

$$
\alpha = \frac{k}{\rho c}
$$

- $\alpha$ to dyfuzyjność cieplna w m^2/s,
- $k$ to przewodność (jak łatwo ciepło płynie),
- $\rho c$ to pojemność cieplna na objętość (ile ciepła trzeba, żeby zmienić temperaturę).

Czas wyrównania temperatury na odległości $L$ jest rzędu

$$
t \approx \frac{L^2}{\alpha}
$$

czyli kwadrat odległości $L$ w metrach podzielony przez dyfuzyjność $\alpha$. Dwa razy dłuższa droga to cztery razy dłuższe czekanie. Dla $L = 10$ cm:

| Materiał                 | $\alpha$ [m^2/s] | $L^2 / \alpha$ dla 10 cm |
| ------------------------ | ---------------- | ------------------------ |
| Miedź                    | 1.17e-4          | około 1.5 minuty         |
| Aluminium                | 9.7e-5           | około 1.7 minuty         |
| Stal węglowa             | 1.8e-5           | około 9 minut            |
| Stal nierdzewna AISI 304 | 4.0e-6           | około 42 minut           |
| Laminat FR4              | 4.4e-7           | około 6 godzin           |

Dlatego patelnia z aluminium grzeje się równo, a nierdzewna ma gorące plamy nad palnikiem. Płytka drukowana z FR4 może mieć gorący element tuż obok zimnego miejsca.

### Konwekcja: płytka oddaje ciepło powietrzu

Gorący kubek stygnie, bo oddaje ciepło powietrzu, a na wietrze stygnie szybciej. Opisuje to prawo stygnięcia Newtona:

$$
q = h \, (u - T_{ot})
$$

- $q$ to strumień ciepła oddawany z metra kwadratowego powierzchni (W/m^2),
- $h$ to współczynnik przejmowania ciepła w W/(m^2 K), dla spokojnego powietrza rzędu 10, przy dmuchaniu wentylatorem kilkadziesiąt,
- $u - T_{ot}$ to różnica między temperaturą płytki a temperaturą otoczenia.

Płytka cieplejsza od otoczenia oddaje ciepło, chłodniejsza je pobiera. W aplikacji płytka oddaje ciepło obiema powierzchniami i krawędziami.

### Model cienkiej płytki

Płytka ma grubość kilku milimetrów, a szerokość kilkunastu centymetrów. Ciepło przechodzi przez grubość dużo szybciej, niż rozchodzi się na boki, więc zakładamy, że w grubości temperatura jest taka sama. Dzięki temu wystarczy liczyć pole dwuwymiarowe. Całe równanie scenariuszy z płytką wygląda tak:

$$
\rho c \, \frac{\partial u}{\partial t} = k \left( \frac{\partial^2 u}{\partial x^2} + \frac{\partial^2 u}{\partial y^2} \right) - \frac{2 h}{d} (u - T_{ot}) + q + q_n
$$

- lewa strona to szybkość zmiany energii w metrze sześciennym płytki,
- pierwszy człon po prawej to przewodzenie w płaszczyźnie płytki, w kierunkach $x$ i $y$,
- $\frac{2 h}{d} (u - T_{ot})$ to ciepło oddawane przez dwie powierzchnie (stąd 2), rozłożone na grubość $d$,
- $q$ to moc źródła elementu na metr sześcienny (W/m^3), a $q_n$ to moc nagrzewnicy.

Na krawędziach płytka oddaje ciepło tak samo, z tym samym $h$. Szczegóły wyprowadzenia są w [heat2d/MODULE_ALGORITHM.md](heat2d/MODULE_ALGORITHM.md), sekcja "Wyprowadzenie modelu".

Z członu stygnięcia wychodzi stała czasowa, czyli czas, po którym nadwyżka temperatury nad otoczeniem spada do około 37%:

$$
\tau = \frac{\rho c \, d}{2 h}
$$

- $\tau$ to stała czasowa stygnięcia w sekundach,
- $\rho c \, d$ to pojemność cieplna metra kwadratowego płytki,
- $2 h$ to przejmowanie ciepła przez obie powierzchnie.

Przy grubości 2 mm i $h = 10$ wychodzi około 340 s dla stali i dla miedzi, 244 s dla aluminium i 185 s dla FR4. Stal i miedź mają prawie to samo $\rho c$ (3.41e6 i 3.44e6 J/(m^3 K)), więc stygną średnio równie szybko. Różnią się tym, jak bardzo wyrównana jest temperatura w płytce:

![Stygnięcie stalowej płytki po 124 s, skala automatyczna](img/stygniecie_stal.png)

![Stygnięcie miedzianej płytki po 124 s, skala automatyczna](img/stygniecie_miedz.png)

Oba zrzuty to scenariusz "Stygnięcie płytki" po 124 s, ze skalą automatyczną, żeby było widać różnice. Mapy wyglądają podobnie, ale liczby na pasku kolorów są różne: w stali środek jest o około 1.4 K cieplejszy od rogów, a w miedzi tylko o 0.23 K. Miedź przewodzi ponad 6 razy lepiej, więc krawędzie, które stygną szybciej, są na bieżąco dogrzewane ze środka.

Model cienkiej płytki nie zawsze jest dobry. Jeśli materiał słabo przewodzi w poprzek, płytka jest gruba albo $h$ jest duże, to powierzchnia stygnie szybciej niż środek grubości i założenie przestaje działać. Mierzy to liczba Biota:

$$
\mathrm{Bi} = \frac{h \, d}{k_\perp}
$$

- $h$ to współczynnik przejmowania ciepła,
- $d$ to grubość płytki,
- $k_\perp$ to przewodność w poprzek płytki (dla metali taka sama jak w płaszczyźnie, dla FR4 0.29 zamiast 0.81).

Aplikacja pilnuje, żeby $\mathrm{Bi}$ nie przekroczyło 0.1. Więcej o tym w części o suwaku $h$.

## 2. Opcje i suwaki

![Płytka do grzania po starcie, z podświetlonym kołem nagrzewnicy](img/plytka_do_grzania_start.png)

Tak wygląda okno po uruchomieniu: scenariusz "Płytka do grzania", pauza, jednorodna aluminiowa płytka 20 C i podświetlone koło nagrzewnicy pod kursorem. Z lewej jest panel sterowania, z prawej u góry mapa ciepła i powierzchnia 3D, pod nimi wykres w czasie i obok niego wykres bilansu mocy, na dole pasek stanu. Nad wykresem bilansu stoją kreski, bo nie policzono jeszcze żadnego kroku.

Ogólna zasada działania suwaków:

- część zmian startuje symulację od nowa: scenariusz, siatka, wymiary płytki, bok i środek źródła. Czas wraca do zera, a wykres w czasie i wykres bilansu zaczynają się od nowa,
- reszta działa od razu na bieżącej płytce, bez zerowania czasu,
- temperatura początkowa działa dopiero od następnego startu (resetu),
- każdy scenariusz pamięta swoje ustawienia, więc po powrocie do niego wszystko jest tak, jak było.

### Scenariusz

- **Akademicki** - bezwymiarowy kwadrat o boku 1, brzeg trzymany w zerze, na starcie górka $\sin(\pi x) \sin(\pi y)$. Znamy tu rozwiązanie dokładne, więc wykres pokazuje błąd metody. Działają tylko siatka, krok czasu, tempo i odtwarzanie.
- **Stygnięcie płytki** - stalowa płytka 20 x 10 cm nagrzana do 200 C stygnie w powietrzu o temperaturze 20 C.
- **Element z grzaniem** - aluminiowa płytka 10 x 10 cm z kwadratowym źródłem 2 x 2 cm na środku, 5 W w cyklu 60 s włączone i 60 s wyłączone. Tak mniej więcej wygląda grzejący się układ scalony na radiatorze.
- **Płytka do grzania** - goła aluminiowa płytka 20 x 20 cm w temperaturze otoczenia, do grzania myszą. Wejście do tego scenariusza samo włącza nagrzewnicę, a wyjście samo ją wyłącza.

### Odtwarzanie

- **Start / Pauza** - puszcza i zatrzymuje animację. W pauzie czas stoi, więc nagrzewnica nie grzeje, ale koło dalej się podświetla.
- **Reset** - wraca do warunku początkowego bieżącego scenariusza. Stan odtwarzania zostaje: jeśli animacja leciała, leci dalej.
- **Tempo (czas na klatkę)** - ile czasu fizycznego mija w jednej klatce animacji. Okno rysuje około 60 klatek na sekundę, więc tempo 0.05 s oznacza, że sekunda patrzenia to około 3 s fizyczne. Przy stygnięciu FR4, które trwa godzinami, warto dać tempo kilkadziesiąt sekund na klatkę, a przy grzaniu myszą małe tempo, żeby nadążyć ręką.

### Numeryka

- **Siatka (węzły na dłuższym boku)** - na ilu punktach liczona jest temperatura. Więcej węzłów to dokładniejszy i gładszy obraz, ale wolniejsze liczenie. Zmiana restartuje symulację (dlaczego, jest w części 4).
- **Limit siatki** - "200 x 200" albo "pełny (750)". Pełny limit to największa siatka, przy której animacja trzymała co najmniej 30 klatek na sekundę na komputerze autora. Powrót na 200 przy większej siatce zmniejsza siatkę i restartuje symulację.
- **Krok czasu dt** - o ile czasu przesuwa się symulacja w jednym kroku obliczeń. Mniejszy krok to mniejszy błąd w czasie i mniej oscylacji przy nagłych zmianach (część 4), ale więcej kroków na klatkę.

### Materiał i płytka

- **Materiał** - pięć materiałów z tabeli w `config/simulation.toml`, każda wartość ze źródłem. Zmiana działa od razu: płytka zachowuje swoje temperatury, a zmienia się tylko to, jak dalej przewodzi i stygnie.
- **Szerokość, Wysokość** - wymiary płytki. Zmiana restartuje symulację, a źródło elementu jest przy okazji dociągane, żeby dalej leżało na płytce.
- **Grubość d** - grubsza płytka ma więcej materiału do ogrzania przy tej samej powierzchni chłodzenia, więc stygnie wolniej, a ta sama moc grzeje ją słabiej.
- **Temp. początkowa** - temperatura płytki na starcie. Zmiana nie rusza bieżącej animacji, działa od następnego resetu.
- **Temp. otoczenia** - temperatura powietrza. Działa od razu: płytka zaczyna dążyć do nowej temperatury.
- **Przejmowanie ciepła h** - jak mocno powietrze chłodzi płytkę. Większe $h$ to szybsze stygnięcie i niższa temperatura równowagi elementu z grzaniem.

Górna granica suwaka $h$ nie jest stała, tylko zależy od materiału i grubości: $h_{max} = \min(100, \; 0.1 \, k_\perp / d)$, czyli mniejsza z dwóch liczb: 100 W/(m^2 K) albo 0.1 razy przewodność w poprzek $k_\perp$ podzielona przez grubość $d$. To jest warunek $\mathrm{Bi} \le 0.1$ z części 1. Dla metali zawsze wygrywa 100, ale dla FR4 granica to 14.5 przy 2 mm i tylko 5.8 przy 5 mm. Jeśli zmienisz materiał albo grubość tak, że bieżące $h$ wychodzi ponad nową granicę, aplikacja sama obetnie $h$ do granicy.

### Źródło elementu

Aktywne tylko w scenariuszu "Element z grzaniem".

- **Profil mocy** - stały albo cykl włącz/wyłącz. Zmiana działa od razu.
- **Moc P** - moc źródła w watach. Przy stałej mocy płytka dochodzi do równowagi, w której cała moc źródła ucieka do powietrza.
- **Bok źródła, Środek x, Środek y** - położenie i rozmiar kwadratu. Zmiana restartuje symulację. Źródło zawsze leży w całości na płytce.
- **Czas włączenia, Czas wyłączenia** - długość obu faz cyklu.

### Nagrzewnica

- **Tryb nagrzewnicy** - po włączeniu przytrzymanie lewego przycisku na mapie ciepła grzeje płytkę w kole pod kursorem, jak palnik. Przeciąganie z wciśniętym przyciskiem prowadzi palnik po płytce. Działa w scenariuszach z płytką, nie działa w akademickim. W tym trybie mysz nie przesuwa widoku mapy.
- **Moc nagrzewnicy** - całkowita moc w kole.
- **Promień** - promień koła. Moc rozkłada się w nim jak dzwon Gaussa: najwięcej w środku, mniej przy brzegu, zero poza kołem. Gdy koło wystaje poza płytkę, część mocy ucieka obok, jak przy palniku trzymanym przy krawędzi.

Czas fizyczny grzania zależy od FPS i od tempa. W każdej klatce czas symulacji przesuwa się o tempo, więc

$$
t_{fiz} \approx \text{FPS} \cdot \text{tempo} \cdot t_{trzymania}
$$

- $t_{fiz}$ to czas fizyczny grzania,
- FPS to liczba klatek na sekundę z paska stanu,
- tempo to wartość z suwaka tempa,
- $t_{trzymania}$ to czas trzymania przycisku w sekundach.

Przy 60 FPS i tempie 0.05 s sekunda trzymania to około 3 s grzania. Nagrzewnica 20 W dostarcza wtedy około 60 J, a cała płytka 20 x 20 cm z aluminium o grubości 2 mm potrzebuje 195 J na stopień, więc średnio ogrzeje się o 0.3 K, ale lokalnie pod kołem dużo mocniej. Przy tempie 1 s ta sama sekunda trzymania to już 60 s grzania, więc łatwo przegrzać płytkę jednym kliknięciem.

![Ślad nagrzewnicy prowadzonej po płytce](img/plytka_do_grzania_slad_nagrzewnicy.png)

Na zrzucie nagrzewnica o mocy 50 W była prowadzona po łuku od lewego dolnego rogu w stronę prawego górnego, przez około 5 s. Za kołem zostaje rozmyty ślad: aluminium szybko rozprowadza ciepło, więc wcześniejsza część drogi zdążyła się rozpłynąć i ostygnąć, a najgoręcej jest tam, gdzie palnik stoi teraz.

### Widok i eksport

- **Mapa ciepła, Powierzchnia 3D, Wykres w czasie, Bilans mocy** - każdy panel można wyłączyć. Wyłączony panel nie jest rysowany, co trochę podnosi FPS. Wykres w czasie i bilans mocy dzielą dolny pas po połowie (podział da się przeciągnąć myszą), a gdy jeden z nich jest wyłączony, drugi zajmuje cały pas.
- **Krzywe bilansu** - siedem checkboxów, które wybierają krzywe na wykresie bilansu mocy (opis w części 3). Po starcie zaznaczone są tylko "Dostarczona" i "Oddana". Przełączenie działa od razu, także w trakcie animacji, a włączona krzywa pokazuje cały przebieg od ostatniego restartu, bo historia jest zapisywana dla wszystkich krzywych. Stan checkboxów nie zmienia się przy restarcie ani przy zmianie scenariusza, a w scenariuszu akademickim cała grupa jest wyszarzona.
- **Skala kolorów** - stała albo automatyczna, opis w części 3.
- **Zapisz widok do PNG** - zapisuje zrzut całego okna do katalogu `output/`. Symulacja się nie zatrzymuje.

### Ostrzeżenie o temperaturze granicznej

Gdy najgorętszy punkt płytki przekroczy temperaturę graniczną materiału, na pasku stanu pojawia się czerwone ostrzeżenie. Dla metali to temperatura topnienia, a dla FR4 temperatura zeszklenia, 130 C, po której laminat mięknie i traci sztywność. Model jest liniowy i nie uwzględnia topnienia, więc symulacja liczy dalej, a ostrzeżenie mówi tylko, że prawdziwy materiał by się stopił albo zmiękł. Ostrzeżenie znika, gdy najwyższa temperatura spadnie poniżej granicy.

![Stygnięcie płytki z FR4 od 200 C, z ostrzeżeniem](img/stygniecie_fr4_ostrzezenie.png)

W stygnięciu z wartościami startowymi płytka ma 200 C, więc po przełączeniu na FR4 ostrzeżenie pojawia się od razu i gaśnie po około 92 s czasu fizycznego, gdy środek spadnie poniżej 130 C. Na stali przy tych samych ustawieniach ostrzeżenia nie ma. Na wykresie widać też, jak słabo FR4 przewodzi: róg jest już 10 K chłodniejszy od środka, a w metalach różnice są ułamkami stopnia.

### Dlaczego czasem spada FPS

W każdej klatce aplikacja wykonuje tyle kroków obliczeń, ile mieści się w tempie: tempo podzielone przez krok czasu $dt$. Pasek stanu pokazuje to jako "kroki/klatkę". Liczenie i rysowanie idą w tym samym wątku co okno, więc gdy klatka liczy się dłużej niż 16 ms, okno nie nadąża i FPS spada. Czas fizyczny dalej płynie z tempem, tylko animacja jest mniej płynna. Na zrzucie elementu z grzaniem (część 3) tempo 5 s przy kroku 0.05 s to 100 kroków na klatkę i FPS spada do około 30. To samo robi duża siatka: każdy krok kosztuje rzędu $N^3$ operacji, więc siatka dwa razy gęstsza jest około ośmiu razy wolniejsza. Żeby wrócić do płynnej animacji, zmniejsz tempo, zwiększ krok czasu albo zmniejsz siatkę.

## 3. Jak czytać wykresy

### Mapa ciepła

Mapa pokazuje płytkę z góry, z osiami w centymetrach (w akademickim bezwymiarowo). Kolor to temperatura według paska z prawej: od czarnego (najzimniej) przez fiolet i czerwień do jasnożółtego (najgoręcej). Turkusowe koło to nagrzewnica: sam obrys, gdy tylko wskazuje miejsce, i półprzezroczyste wypełnienie, gdy grzeje.

Pasek kolorów ma dwa tryby:

- **skala stała** (domyślna) - zaczyna się od zakresu między temperaturą otoczenia a temperaturą początkową, co najmniej 10 K szerokości, i tylko się rozszerza, gdy pojawi się cieplejsze albo zimniejsze miejsce. Kolor znaczy więc zawsze to samo i widać, jak płytka zbliża się do otoczenia,
- **skala automatyczna** - w każdej klatce rozciąga się od najzimniejszego do najgorętszego punktu. Widać rozkład nawet wtedy, gdy różnice są ułamkami stopnia, ale ten sam kolor w dwóch klatkach może znaczyć różne temperatury.

![Stygnięcie stali po 600 s, skala stała](img/skala_stala.png)

![Ta sama chwila, skala automatyczna](img/skala_automatyczna.png)

Oba zrzuty to ta sama chwila: stalowa płytka po 600 s stygnięcia, około 49 C. W skali stałej (od 20 do 200 C) płytka jest jednolicie ciemnofioletowa, bo ostygła już blisko otoczenia. W skali automatycznej widać, że środek wciąż jest trochę cieplejszy od krawędzi, ale pasek kolorów obejmuje tylko ułamek stopnia.

### Powierzchnia 3D

Ta sama temperatura jako wysokość: im cieplej, tym wyżej, a kolor jest taki sam jak na mapie. Wysokość korzysta z tej samej skali co mapa, więc przy skali stałej stygnąca płytka opada, a przy automatycznej zawsze wypełnia całą wysokość. Myszą obraca się i przybliża widok (grzać z tego panelu się nie da). Płytka w temperaturze dolnej granicy skali jest płaska i czarna, więc na starcie płytki do grzania zlewa się z tłem i panel wygląda na pusty, dopóki coś się nie nagrzeje. Przy siatce gęstszej niż 200 węzłów na bok powierzchnia jest przerzedzana (rysowany jest co drugi, co trzeci albo co czwarty węzeł), żeby nie zabierać czasu klatki. Mapa ciepła zawsze pokazuje wszystkie węzły.

### Wykres punktów kontrolnych

W scenariuszach z płytką wykres pokazuje temperaturę w czasie w trzech stałych punktach: środek płytki, środek prawej krawędzi i prawy górny róg, a w elemencie z grzaniem także środek źródła. Bieżące wartości są wypisane nad wykresem. Wykres zaczyna się od nowa przy każdym restarcie.

![Element z grzaniem w cyklu 60 s / 60 s](img/element_cykl_wykres.png)

Tu widać cykl źródła: przez 60 s źródło grzeje i środek źródła (fioletowa linia) szybko idzie w górę, potem przez 60 s jest wyłączone i temperatura spada. Krawędź i róg płytki idą za środkiem z opóźnieniem i mniejszym wychyleniem. Cała płytka powoli się nagrzewa z cyklu na cykl, aż średnia moc źródła (2.5 W) zrówna się z mocą oddawaną do powietrza. Źródło leży na środku płytki, więc krzywa "środek" pokrywa się z krzywą "środek źródła" i jest pod nią schowana.

### Wykres bilansu mocy

Ten wykres jest obok wykresu w czasie i pokazuje, ile watów wchodzi do płytki, ile płytka oddaje powietrzu i ile zostaje w niej jako ciepło. Oś pozioma to czas od ostatniego restartu w sekundach, a oś pionowa moc w watach, wspólna dla wszystkich krzywych. Szara przerywana linia to 0 W. Nad wykresem stoją bieżące moce zaznaczonych krzywych z dwoma miejscami po przecinku. Po restarcie, dopóki nie policzy się pierwszy krok, w miejscu liczb stoją kreski, a w pauzie liczby zostają z ostatniej policzonej klatki. W scenariuszu akademickim zamiast wykresu stoi napis, bo w postaci bezwymiarowej energii się nie liczy.

![Element z grzaniem przy stałej mocy po 900 s, wszystkie krzywe bilansu](img/element_bilans_rownowaga.png)

Krzywe włącza się checkboxami w grupie "Krzywe bilansu". Czerwienie to moc, która wchodzi do płytki, błękity to moc, która z niej wychodzi, a zieleń to zmiana energii:

- **Dostarczona** (czerwona, gruba) - cała moc wchodząca do płytki: źródło elementu plus nagrzewnica,
- **Źródło elementu** (czerwona, przerywana) - moc kwadratowego źródła z suwaka "Moc P", w cyklu na zmianę pełna i zero,
- **Nagrzewnica** (czerwona, kropkowana) - moc nagrzewnicy, która trafiła do płytki. Jest zerem, gdy przycisk myszy jest puszczony,
- **Oddana** (niebieska, gruba) - cała moc oddawana powietrzu: przez powierzchnie plus przez krawędzie,
- **Przez powierzchnie** (niebieska, przerywana) - moc oddawana przez górną i dolną powierzchnię płytki,
- **Przez krawędzie** (niebieska, kropkowana) - moc oddawana przez cztery krawędzie,
- **dE/dt** (zielona, cienka) - jak szybko rośnie energia cieplna płytki. Wartość ujemna oznacza, że płytka stygnie.

Energia płytki to suma ciepła zgromadzonego w każdym jej kawałku:

$$
E = \rho c \, d \int u \, \mathrm{d}A
$$

- $E$ to energia cieplna płytki w J, liczona względem 0 C,
- $\rho c \, d$ to gęstość razy ciepło właściwe razy grubość, czyli ile J trzeba, żeby ogrzać metr kwadratowy płytki o 1 K,
- $u$ to temperatura w danym miejscu płytki,
- $\int \dots \, \mathrm{d}A$ to suma po całej powierzchni płytki: każdy mały kawałek o polu $\mathrm{d}A$ dokłada swoją temperaturę razy swoje pole.

Moce oddawane powietrzu to prawo stygnięcia Newtona z części 1, zsumowane po płytce:

$$
P_{pow} = \int 2 h \, (u - T_{ot}) \, \mathrm{d}A , \qquad P_{kr} = \oint h \, d \, (u - T_{ot}) \, \mathrm{d}l
$$

- $P_{pow}$ to moc oddawana przez powierzchnie, a $P_{kr}$ przez krawędzie, obie w W,
- $h$ to współczynnik przejmowania ciepła z suwaka, a 2 przy nim to dwie powierzchnie płytki,
- $u - T_{ot}$ to różnica między temperaturą płytki w danym miejscu a temperaturą powietrza $T_{ot}$,
- $\oint \dots \, \mathrm{d}l$ to suma wzdłuż obwodu płytki: każdy odcinek krawędzi o długości $\mathrm{d}l$ dokłada swoją moc,
- $d$ to grubość płytki, bo krawędź jest paskiem o wysokości $d$, więc odcinek $\mathrm{d}l$ ma pole $d \, \mathrm{d}l$.

Te moce łączy bilans: to, co wchodzi, minus to, co wychodzi, zostaje w płytce.

$$
\frac{\mathrm{d}E}{\mathrm{d}t} = P_{zr} + P_n - P_{pow} - P_{kr}
$$

- $\frac{\mathrm{d}E}{\mathrm{d}t}$ to tempo zmiany energii płytki w W, czyli zielona krzywa,
- $P_{zr}$ to moc źródła elementu, a $P_n$ moc nagrzewnicy, która trafiła na płytkę. Ich suma to czerwona gruba krzywa,
- $P_{pow} + P_{kr}$ to niebieska gruba krzywa.

Zielona krzywa jest więc zawsze czerwoną grubą minus niebieską grubą. Testy sprawdzają, że w każdej klatce zgadza się to z dokładnością do miliardowej części mocy.

Każdy punkt wykresu to średnia z jednej klatki animacji: ciepło policzone w krokach tej klatki podzielone przez czas tych kroków.

$$
P_k = \frac{Q_k}{n_k \, \Delta t}
$$

- $P_k$ to moc pokazana dla klatki numer $k$,
- $Q_k$ to ciepło w J policzone w krokach tej klatki,
- $n_k$ to liczba kroków w klatce, ta sama co "kroki/klatkę" na pasku stanu,
- $\Delta t$ to krok czasu z suwaka.

Tak samo $\mathrm{d}E/\mathrm{d}t$ to energia płytki na końcu klatki minus energia na jej początku, podzielone przez $n_k \, \Delta t$. Obie energie są liczone z bieżącym materiałem i grubością, więc zmiana materiału na żywo, która zmienia energię płytki bez żadnego przepływu ciepła, nie daje na zielonej krzywej skoku. Klatka bez kroków (pauza, tempo mniejsze od kroku czasu) nie dodaje punktu.

**Dlaczego dostarczona i oddana się schodzą.** Na zrzucie jest element z grzaniem przy profilu stałym, z tempem podniesionym do 5 s, żeby szybciej dojść do 900 s. Źródło daje cały czas 5 W. Na starcie płytka ma temperaturę powietrza, więc nic nie oddaje i cała moc idzie w ogrzewanie: $\mathrm{d}E/\mathrm{d}t$ startuje od prawie 5 W. Im cieplejsza płytka, tym więcej oddaje, więc niebieska krzywa rośnie, a zielona maleje. Płytka grzeje się, dopóki oddana nie zrówna się z dostarczoną. Wtedy $\mathrm{d}E/\mathrm{d}t = 0$ i temperatura przestaje rosnąć, czyli płytka jest w równowadze. Jak szybko do niej dochodzi, mówi stała czasowa całej płytki:

$$
\tau = \frac{C}{G} , \qquad C = \rho c \, d \, A , \qquad G = 2 h A + h \, d \, L
$$

- $\tau$ to stała czasowa w s: po czasie $\tau$ różnica między dostarczoną a oddaną spada do około 37% początkowej, a po $3 \tau$ do 5%,
- $C$ to pojemność cieplna całej płytki w J/K, czyli ile J trzeba, żeby ogrzać ją całą o 1 K,
- $A$ to pole płytki, a $L$ jej obwód,
- $G$ to o ile W płytka oddaje więcej za każdy kelwin nadwyżki nad temperaturą powietrza: $2 h A$ przez obie powierzchnie i $h \, d \, L$ przez krawędzie.

Wzór zakłada, że cała płytka ma jedną temperaturę, więc to szacunek. Dla elementu (aluminium 10 x 10 cm, 1.6 mm, $h = 10$) wychodzi $C = 39$ J/K, $G = 0.206$ W/K i $\tau \approx 189$ s. Na zrzucie po 900 s, czyli prawie po $5 \tau$, oddana to 4.96 W wobec 5.00 W dostarczonej, a $\mathrm{d}E/\mathrm{d}t$ to 0.04 W. Różnica 0.86% zgadza się z szacunkiem, bo aluminium szybko wyrównuje temperaturę w płytce. W cyklu 60 s / 60 s dostarczona przeskakuje między 5 W a 0 W, a oddana rośnie gładko i nie dogania dostarczonej, bo 60 s grzania to za mało wobec $\tau$. Zielona krzywa zmienia znak przy każdym przełączeniu: w fazie grzania płytka się nagrzewa, a w przerwie stygnie.

**Dlaczego krawędzie dają tylko kilka procent.** Krawędź to wąski pasek o wysokości równej grubości płytki, a powierzchnie to dwa razy cała płytka. Gdy płytka ma wszędzie tę samą temperaturę, krawędzie oddają taki ułamek mocy oddanej:

$$
\frac{d \, L}{2 A + d \, L}
$$

- $d \, L$ to pole wszystkich krawędzi: grubość razy obwód,
- $2 A$ to pole obu powierzchni,
- mianownik to całe pole, przez które płytka oddaje ciepło.

$h$ i nadwyżka temperatury stoją tak samo w mocy przez powierzchnie i przez krawędzie, więc się skracają: udział krawędzi zależy tylko od kształtu płytki, a nie od $h$, materiału ani temperatury. W elemencie to 3.1%, w stygnięciu 2.9%, a w płytce do grzania 2.0%. Na zrzucie krawędzie oddają 0.15 W z 4.96 W. W stygnięciu na starcie oddana to około 74 W, z czego około 72 W przez powierzchnie i 2.2 W przez krawędzie. Dlatego niebieska kropkowana krzywa leży prawie płasko przy zerze, a jej dokładną wartość widać w liczbach nad wykresem. Cienka płytka oddaje więc ciepło prawie wyłącznie przez powierzchnie.

**Kiedy oddana jest ujemna.** Gdy powietrze jest cieplejsze od płytki, $u - T_{ot}$ jest ujemne, więc płytka nie oddaje ciepła, tylko je pobiera. Niebieska krzywa schodzi wtedy pod szarą linię 0 W, a oś pionowa sama rozszerza się w dół. Przykład: w płytce do grzania w 20 C podnieś na żywo temperaturę otoczenia do 50 C. Płytka do grzania ma $G = 0.816$ W/K, a powietrze jest o 30 K cieplejsze, więc oddana od razu spada do około $-0.816 \cdot 30 \approx -24$ W, a $\mathrm{d}E/\mathrm{d}t$ jest dodatnie, bo płytka ogrzewa się od powietrza. Tak samo dzieje się, gdy płytka w stygnięciu wystygnie, a temperatura otoczenia pójdzie w górę ponad jej temperaturę.

**Dlaczego nagrzewnica przy krawędzi daje mniej, niż pokazuje suwak.** Nagrzewnica rozkłada moc z suwaka w kole wokół kursora, najwięcej w środku koła. Gdy całe koło leży na płytce, płytka dostaje całą moc: przy 20 W krzywa "Nagrzewnica" pokazuje 20.00 W. Gdy koło wystaje za krawędź, część mocy wypada poza płytkę i nigdzie nie trafia, jak płomień palnika trzymanego przy brzegu blachy. Przy promieniu 10 mm i środku koła 3 mm od lewej krawędzi płytka dostaje około 15 W z 20 W. Suwak ustawia moc samej nagrzewnicy, a wykres pokazuje moc, która weszła do płytki, więc te liczby mogą się różnić.

### Wykres błędu (scenariusz akademicki)

![Scenariusz akademicki z wykresem błędu](img/akademicki_blad.png)

W scenariuszu akademickim znamy rozwiązanie dokładne $u = e^{-2 \pi^2 t} \sin(\pi x) \sin(\pi y)$, czyli wyjściowa górka $\sin(\pi x) \sin(\pi y)$ z wysokością malejącą wykładniczo w czasie ($e$ to podstawa logarytmu naturalnego, $\pi$ to liczba pi, $x$, $y$ to położenie, $t$ to czas). Wykres pokazuje, jak bardzo wynik symulacji różni się od tego wzoru:

- **błąd max** - największa różnica w którymkolwiek węźle,
- **błąd RMS** - średnia kwadratowa różnica po węzłach wewnątrz kwadratu, czyli typowy błąd. Brzeg się nie liczy, bo ma zadaną wartość 0.

Oś pionowa jest logarytmiczna, bo błędy są rzędu $10^{-5}$ i mniejsze. Na starcie błąd jest zerowy (warunek początkowy jest dokładny), potem rośnie z każdym krokiem, a gdy górka opada, maleje razem z nią. Na zrzucie po czasie 0.05 przy siatce 100 i kroku 0.0001 błąd max wynosi około $3 \cdot 10^{-5}$ przy wysokości górki 0.37, czyli mniej niż 0.01%.

## 4. Metoda numeryczna

### Siatka

Komputer nie liczy temperatury w każdym punkcie płytki, tylko w skończonej liczbie węzłów ułożonych w prostokątną siatkę. Dłuższy bok ma $N$ węzłów (suwak "Siatka"), a krótszy tyle, żeby oczka były prawie kwadratowe. Każdy węzeł reprezentuje kawałek płytki wokół siebie, a węzły na krawędziach pół kawałka.

![Płytka do grzania na siatce 20 węzłów](img/siatka_rzadka.png)

Przy $N = 20$ widać pojedyncze komórki jako kwadraty na mapie, a powierzchnia 3D jest kanciasta. Ślad nagrzewnicy jest zgrubny, bo koło o promieniu 1 cm obejmuje ledwie kilka węzłów. Przy domyślnych 200 węzłach komórka ma około 1 mm i obraz jest gładki.

### Kroki czasu i tempo

Czas też jest dzielony na kawałki: kroki o długości $\Delta t$ (suwak "Krok czasu dt"). Klatka animacji wykonuje tyle kroków, ile mieści się w tempie, a niewykorzystana reszta przechodzi na następną klatkę. Dlatego przy tempie mniejszym od kroku część klatek ma 0 kroków, a czas symulacji i tak płynie średnio dokładnie z tempem.

### Metoda Cranka-Nicolsona

Równanie ciepła mówi, jak szybko zmienia się temperatura przy obecnym rozkładzie. Najprostszy pomysł to policzyć tę szybkość na początku kroku i przesunąć temperaturę o szybkość razy $\Delta t$. Działa to tylko przy bardzo małym kroku, a przy większym błąd rośnie bez ograniczeń. Metoda Cranka-Nicolsona bierze średnią szybkości z początku i z końca kroku:

$$
\frac{u^{n+1} - u^{n}}{\Delta t} = \frac{1}{2} \left( F(u^{n}) + F(u^{n+1}) \right)
$$

- $u^{n}$ to temperatury we wszystkich węzłach na początku kroku, a $u^{n+1}$ na końcu,
- $\Delta t$ to krok czasu, więc lewa strona to średnia szybkość zmiany temperatury w kroku,
- $F(u)$ to prawa strona równania ciepła policzona na siatce: przewodzenie do sąsiadów, oddawanie ciepła do otoczenia i moc źródeł,
- $\frac{1}{2}(\ldots)$ to średnia z początku i końca kroku.

Temperatury z końca kroku są po obu stronach, więc w każdym kroku trzeba rozwiązać duży układ równań (tyle niewiadomych, ile węzłów). W zamian metoda jest stabilna przy każdym kroku czasu i ma drugi rząd dokładności: dwa razy mniejszy krok daje mniej więcej cztery razy mniejszy błąd.

Stabilność nie gwarantuje jednak dobrego obrazu. Przy kroku dużym w porównaniu z czasem przepływu ciepła przez jedno oczko siatki, czyli gdy $\alpha \Delta t / \Delta x^2$ jest dużo większe od 1 ($\alpha$ to dyfuzyjność, $\Delta t$ krok czasu, $\Delta x$ rozmiar oczka), najdrobniejsze wzory na siatce zamiast znikać migają z kroku na krok ze zmianą znaku. Przy gwałtownym włączeniu źródła albo nagrzewnicy może to dać niefizyczną szachownicę wokół krawędzi grzanego obszaru. Wtedy trzeba zmniejszyć krok czasu. Gaussowski kształt nagrzewnicy też pomaga, bo nie ma ostrych krawędzi. Liczby i warunki są w [heat2d/MODULE_ALGORITHM.md](heat2d/MODULE_ALGORITHM.md), sekcja "Dyskretyzacja i stabilność".

Żeby ten układ rozwiązać w czasie jednej klatki, aplikacja korzysta z tego, że płytka jest prostokątem z jednego materiału. Rozkłada temperaturę na "drgania własne" płytki, trochę jak dźwięk na częstotliwości. W tym rozkładzie każde drganie gaśnie niezależnie od innych, więc zamiast ogromnego układu równań wystarczy kilka mnożeń macierzy. Przygotowanie rozkładu trwa dłużej, więc robi się je tylko po zmianie siatki, materiału, $h$, grubości, temperatury otoczenia albo kroku czasu. Moc nagrzewnicy nie wymaga przygotowania od nowa, dlatego palnik może jeździć za myszą bez przycinania animacji.

### Dlaczego zmiana siatki zaczyna od nowa

Temperatura jest zapisana w konkretnych węzłach. Po zmianie siatki węzły są w innych miejscach i bieżące pole trzeba by przenieść na nowe punkty, czyli zinterpolować. To osobny problem z własnym błędem, więc aplikacja tego nie robi i startuje od warunku początkowego. Z tego samego powodu restartuje symulację zmiana wymiarów płytki (zmieniają się węzły) i położenia albo rozmiaru źródła (zmienia się, które węzły grzeje).

### Skąd się bierze błąd

Wynik różni się od prawdziwej fizyki z kilku powodów:

- **siatka** - pochodne liczone z różnic między sąsiednimi węzłami, błąd maleje jak kwadrat rozmiaru oczka,
- **krok czasu** - średnia z początku i końca kroku przybliża prawdziwą zmianę, błąd maleje jak kwadrat kroku,
- **model** - płytka cienka (temperatura stała w grubości), stałe właściwości materiału niezależne od temperatury, to samo $h$ na całej płytce, brak promieniowania cieplnego,
- **dane materiałowe** - stałe z tabel dla 300 K, a dla FR4 wartości z dużym rozrzutem między producentami,
- **źródła na siatce** - kwadrat źródła i koło nagrzewnicy trafiają na najbliższe węzły, więc na rzadkiej siatce ich kształt jest schodkowy.

Dwa pierwsze błędy sprawdzają testy automatyczne w scenariuszu akademickim: po zagęszczeniu siatki dwa razy (razem z krokiem czasu) błąd maleje prawie dokładnie cztery razy, czyli w drugim rzędzie. Testy sprawdzają też, że w scenariuszach z płytką zmiana energii płytki zgadza się z ciepłem dostarczonym minus oddanym z dokładnością do miliardowych części, i że element przy stałej mocy dochodzi do równowagi, w której cała moc źródła ucieka do powietrza.
