# PRD: Rozwiązanie równania ciepła w 2D

Stan dokumentu: 2026-12-10, uzupełniony w fazie B `plan-prd` decyzjami autora: `MODULE.md` w zakresie, nagrzewnica przy krawędzi płytki, rozszerzanie stałej skali w dół

## Cel biznesowy

Projekt z fizyki pod tytułem "Rozwiązanie równania ciepła w 2D". Celem jest zrozumienie i pokazanie, jak ciepło rozchodzi się w płaskiej płytce w czasie. Służy do tego interaktywna symulacja, w której zmianę każdego parametru, a także ręczne podgrzanie wybranego miejsca, od razu widać na ekranie. Do tego dochodzi dokument, który po ludzku tłumaczy, co się w symulacji dzieje.

Prowadzący nie postawił formalnych wymagań: nie ma terminu, narzuconej formy, języka ani kryteriów oceny. Projekt robi jedna osoba, a o zakresie decyduje ona sama.

## Problem i jego skutki

- Równanie ciepła zapisane na papierze jest abstrakcyjne. Ze wzoru nie widać, jak materiał, chłodzenie albo lokalne źródło ciepła zmieniają rozkład temperatury w płytce.
- Statyczne wykresy pokazują pojedyncze chwile. Nie da się na nich sprawdzić, co się stanie, gdy w trakcie zmienimy materiał, moc źródła albo podgrzejemy wybrane miejsce.
- Symulacja, której wyników nikt nie sprawdził, może wyglądać wiarygodnie, a mimo to liczyć źle. Bez porównania z rozwiązaniem dokładnym i bez bilansów energii nie wiadomo, czy obrazek odpowiada fizyce.
- Model liniowy nie wie, że materiał może się stopić albo zmięknąć. Bez ostrzeżenia da się na ekranie zobaczyć temperatury, których prawdziwy materiał by nie wytrzymał.
- Sam kod nie tłumaczy fizyki. Bez dokumentu napisanego po ludzku autor projektu nie zrozumie, co właściwie ogląda.

## Zakres

- Interaktywna aplikacja okienkowa na komputer, która symuluje nieustalone równanie ciepła w 2D i pokazuje wynik na żywo.
- Cztery scenariusze przełączane w trakcie animacji: akademicki, stygnięcie płytki, element z grzaniem i płytka do grzania.
- Sterowanie na żywo wszystkimi opcjami: scenariuszem, materiałem, parametrami fizycznymi i geometrią, profilem źródła, rozdzielczością siatki, krokiem czasu, tempem animacji, widocznością paneli, skalą kolorów i nagrzewnicą.
- Tryb nagrzewnicy: ręczne podgrzewanie wybranego miejsca płytki przez przytrzymanie przycisku myszy na mapie ciepła, z regulowaną mocą i promieniem oraz z podświetleniem obszaru grzania.
- Ostrzeżenie o przekroczeniu temperatury granicznej materiału.
- Trzy panele wizualizacji w jednym oknie: mapa ciepła, powierzchnia 3D i wykres w czasie. W scenariuszach SI wykres pokazuje temperaturę w punktach kontrolnych, a w akademickim błąd względem rozwiązania dokładnego.
- Weryfikacja poprawności: błąd względem rozwiązania dokładnego, rząd zbieżności, bilans energii i bilans mocy w równowadze.
- Tabela pięciu materiałów ze stałymi i temperaturą graniczną, każda wartość ze źródłem. Tabela i wartości startowe scenariuszy leżą w pliku konfiguracyjnym, który da się edytować bez zmiany kodu.
- Eksport bieżącego widoku do PNG.
- Dokumentacja: instrukcja instalacji i uruchomienia w `README.md`, techniczny opis algorytmu w `MODULE_ALGORITHM.md` i opis konstrukcji w `MODULE.md`, oba zgodne ze standardem dokumentacji repozytorium, oraz dokument objaśniający po ludzku `JAK_DZIALA_SYMULACJA.md`.
- Kod i dokumentacja zgodne z lekką wersją standardów repozytorium uzgodnioną w `SHAPE.md`.

## Poza zakresem

- Raport pisemny do oddania, prezentacja i notebook. Dokument objaśniający nie jest raportem do oddania.
- Osobne rozwiązywanie stanu ustalonego (równanie Laplace'a albo Poissona).
- Materiał niejednorodny w ramach płytki (płytka z dwóch materiałów).
- Przewodność cieplna zależna od temperatury i przewodność zależna od kierunku.
- Modelowanie topnienia, zeszklenia albo spalania materiału. Po przekroczeniu temperatury granicznej symulacja liczy dalej tym samym modelem, a aplikacja tylko ostrzega.
- Nagrzewnica w scenariuszu akademickim i grzanie z panelu 3D.
- Przenoszenie bieżącego pola temperatury na nową siatkę - zmiana siatki zaczyna symulację od nowa.
- Punkty kontrolne klikane na mapie i przycisk "krok po kroku".
- Eksport animacji (GIF, MP4) i zapis surowego pola temperatury do pliku.
- Automatyczne testy interfejsu - interfejs jest sprawdzany ręcznie.
- Harmonogram z datami.
- Wersjonowanie standardów i skilli repozytorium.
- Z pełnych standardów: konfiguracja ze zmiennych środowiskowych, logowanie, skany bezpieczeństwa kodu i zależności.

## Wymagania funkcjonalne

### Scenariusze

1. Scenariusz akademicki: postać bezwymiarowa, kwadrat o boku 1, dyfuzyjność 1, zerowa temperatura na brzegach, warunek początkowy `sin(pi * x) * sin(pi * y)`. Wzorcem jest rozwiązanie dokładne.
2. Scenariusz stygnięcie płytki: prostokątna płytka w jednostkach SI, nagrzana jednorodnie, oddaje ciepło do otoczenia krawędziami i obiema powierzchniami. Wartości startowe: 20 x 10 cm, grubość 2 mm, temperatura początkowa 200 C, otoczenie 20 C, współczynnik przejmowania ciepła 10 W/(m^2 K), materiał stal węglowa.
3. Scenariusz element z grzaniem: prostokątna płytka w jednostkach SI z lokalnym źródłem ciepła, chłodzona tak samo jak w stygnięciu. Wartości startowe: płytka 10 x 10 cm, grubość 1.6 mm, źródło 2 x 2 cm w środku, moc 5 W, cykl 60 s włączone i 60 s wyłączone, temperatura początkowa i otoczenia 20 C, współczynnik przejmowania ciepła 10 W/(m^2 K), materiał aluminium.
4. Scenariusz płytka do grzania: goła prostokątna płytka w jednostkach SI, bez źródła i bez nagrzania na starcie, przeznaczona do grzania nagrzewnicą i obserwowania, jak rozchodzi się ciepło. Chłodzenie jak w stygnięciu. Wartości startowe: 20 x 20 cm, grubość 2 mm, aluminium, temperatura początkowa i otoczenia 20 C, współczynnik przejmowania ciepła 10 W/(m^2 K). Kontrolki źródła elementu (moc, profil, rozmiar i położenie, czasy cyklu) są tu wyszarzone.
5. Profil mocy źródła jest przełączany na żywo: stały albo cykliczny włącz/wyłącz.
6. Materiał w scenariuszach SI (stygnięcie, element z grzaniem, płytka do grzania) wybiera się na żywo z jednej tabeli: stal węglowa, stal nierdzewna, aluminium, miedź, laminat FR4.

### Sterowanie na żywo

7. W trakcie animacji, bez zamykania okna, da się zmienić: scenariusz, materiał, profil źródła, moc źródła, współczynnik przejmowania ciepła, temperaturę otoczenia, temperaturę początkową, wymiary płytki, grubość, rozmiar i położenie źródła, czasy cyklu, rozdzielczość siatki, krok czasu, tempo animacji, widoczność każdego panelu, tryb skali kolorów, tryb nagrzewnicy oraz moc i promień nagrzewnicy.
8. Zmiana scenariusza, rozdzielczości siatki, wymiarów płytki albo rozmiaru i położenia źródła startuje symulację od warunku początkowego. Czas symulacji wraca do zera, a wykres w czasie zaczyna się od nowa.
9. Zmiana materiału, parametrów fizycznych, grubości, profilu źródła, czasów cyklu, kroku czasu oraz mocy i promienia nagrzewnicy działa od razu na bieżącym polu temperatury. Czas symulacji się nie zeruje.
10. Zmiana temperatury początkowej nie zmienia bieżącej animacji i działa od najbliższego startu symulacji od nowa.
11. Każdy start od nowa, także z przycisku reset, zachowuje stan odtwarzania: jeśli animacja leciała, leci dalej, a jeśli była pauza, zostaje pauza.
12. W scenariuszu akademickim działają tylko siatka, krok czasu, tempo i odtwarzanie. Kontrolki fizyczne i nagrzewnica są wyszarzone.
13. Odtwarzanie: start i pauza, reset do warunku początkowego bieżącego scenariusza, tempo animacji, czyli ile czasu fizycznego przypada na klatkę. Krok czasu i tempo regulowane są w skali logarytmicznej, z zakresem osobnym dla każdego scenariusza.
14. Przełącznik limitu siatki "200 x 200 / pełny" działa na żywo i domyślnie stoi na 200 x 200. Pełny limit to największa siatka, przy której animacja trzyma co najmniej 30 klatek na sekundę na sprzęcie autora projektu. Powrót na 200 x 200 przy większej siatce zmniejsza siatkę i startuje symulację od nowa.

### Nagrzewnica

15. Tryb nagrzewnicy włącza się przełącznikiem. Działa w scenariuszach stygnięcie, element z grzaniem i płytka do grzania.
16. Wejście do scenariusza płytka do grzania samo włącza tryb nagrzewnicy, a wyjście z niego do innego scenariusza samo go wyłącza. W płytce do grzania tryb da się wyłączyć ręcznie.
17. Przy włączonym trybie koło o ustawionym promieniu pod kursorem na mapie ciepła jest podświetlone, zanim cokolwiek się nagrzeje.
18. Przytrzymanie przycisku myszy na mapie ciepła grzeje płytkę w podświetlonym kole. Przy przeciąganiu z wciśniętym przyciskiem koło idzie za kursorem, jak prowadzony palnik. Puszczenie przycisku kończy grzanie.
19. Moc nagrzewnicy rozkłada się w kole gaussowsko: najwyższa jest w środku, a na brzegu koła rozkład jest przycięty. Suma mocy w kole równa się mocy ustawionej suwakiem. Gdy koło wystaje poza płytkę, płytka dostaje tylko część mocy przypadającą na nią, a reszta ucieka, jak przy palniku trzymanym przy krawędzi.
20. W pauzie nagrzewnica nie grzeje, bo czas symulacji stoi. Podświetlenie działa dalej.
21. Grzać można tylko z mapy ciepła 2D. W panelu 3D mysz służy do obracania widoku.

### Wizualizacja

22. Mapa ciepła, powierzchnia 3D i wykres w czasie są w jednym oknie, a każdy panel włącza się i wyłącza osobno.
23. Skala kolorów mapy i wysokości w 3D ma przełącznik, domyślnie ustawiony na skalę stałą. Skala stała zaczyna się od zakresu między temperaturą otoczenia a temperaturą początkową, z minimalną rozpiętością. Rozszerza się w górę, gdy pojawi się wyższa temperatura, a w dół, gdy płytka jest zimniejsza od otoczenia albo otoczenie się ochłodzi, ale nigdy się nie zawęża. Skala automatyczna dopasowuje się do bieżącej klatki.
24. W scenariuszach SI wykres w czasie pokazuje temperaturę w 3-4 stałych punktach kontrolnych: środku, środku krawędzi i rogu, a w elemencie z grzaniem także w środku źródła.
25. W scenariuszu akademickim w miejscu wykresu punktów kontrolnych stoi wykres błędu w czasie. Bieżący błąd maksymalny i średniokwadratowy widać też jako liczby.
26. Aplikacja pokazuje bieżący czas symulacji z jednostką: czas fizyczny w scenariuszach SI, czas bezwymiarowy w akademickim.
27. Gdy najwyższa temperatura płytki przekroczy temperaturę graniczną bieżącego materiału, aplikacja pokazuje ostrzeżenie, a symulacja liczy dalej. Ostrzeżenie znika, gdy najwyższa temperatura spadnie poniżej limitu. Dotyczy każdej przyczyny przegrzania, nie tylko nagrzewnicy.

### Start, konfiguracja i eksport

28. Po uruchomieniu aktywny jest scenariusz płytka do grzania z wartościami startowymi z pliku konfiguracyjnego, więc tryb nagrzewnicy jest włączony. Limit siatki stoi na 200 x 200, a animacja jest w pauzie.
29. Tabela materiałów i wartości startowe scenariuszy leżą w pliku konfiguracyjnym, który da się edytować bez zmiany kodu. Dla każdego materiału tabela zawiera stałe i temperaturę graniczną, każdą wartość ze źródłem. Zakresy suwaków nie są częścią tego pliku.
30. Gdy pliku konfiguracyjnego brak albo jest błędny, aplikacja pokazuje komunikat wskazujący błędne pole i wartość i się nie uruchamia. Aplikacja nie ma zapasowych wartości w kodzie.
31. Przycisk eksportu zapisuje bieżący widok do PNG w katalogu `output/` w repozytorium, ignorowanym przez git. W nazwie pliku są data, godzina i scenariusz. Jeśli katalogu nie ma, aplikacja zakłada go przy pierwszym zapisie. Eksport nie przerywa symulacji, a nic nie trafia poza repozytorium.

### Dokumentacja

32. `README.md` opisuje instalację i uruchomienie.
33. `MODULE_ALGORITHM.md` opisuje technicznie wyprowadzenie, dyskretyzację i warunki stabilności, a `MODULE.md` konstrukcję: strukturę plików, publiczny interfejs i główne rekordy. Oba zgodnie ze standardem dokumentacji repozytorium.
34. `JAK_DZIALA_SYMULACJA.md` w korzeniu repozytorium tłumaczy po ludzku cztery rzeczy:
    - intuicję fizyczną na przykładach z życia: przewodzenie, skąd równanie, dyfuzyjność, konwekcję, model cienkiej płytki,
    - znaczenie każdej opcji i suwaka, łącznie z nagrzewnicą, oraz czego spodziewać się po jego zmianie. Należy tu wytłumaczyć, ile czasu fizycznego grzeje sekunda trzymania przycisku przy danym tempie i co znaczy ostrzeżenie o temperaturze granicznej,
    - czytanie mapy ciepła, powierzchni 3D, wykresu punktów kontrolnych i wykresu błędu,
    - metodę numeryczną: siatkę, kroki czasu, metodę Cranka-Nicolsona, powód restartu przy zmianie siatki i źródła błędu.
35. W `JAK_DZIALA_SYMULACJA.md` każdy wzór jest rozpisany słowami, symbol po symbolu, a ilustrują go zrzuty PNG z aplikacji. Zrzuty leżą w wersjonowanym katalogu `img/` pod opisowymi nazwami. Dokument nie powtarza wyprowadzeń z `MODULE_ALGORITHM.md`, tylko je tłumaczy i odsyła do niego po szczegóły.

## Kryteria akceptacji

1. Po uruchomieniu z poprawną konfiguracją otwiera się okno ze scenariuszem płytka do grzania. Animacja jest w pauzie, limit siatki stoi na 200 x 200, nagrzewnica jest włączona, mapa pokazuje jednorodną aluminiową płytkę o temperaturze 20 C, a czas symulacji wynosi 0.
2. Gdy pliku konfiguracyjnego brak albo zawiera błędne pole, na przykład ujemną przewodność, pojawia się komunikat z nazwą pola i wartością, okno symulacji się nie otwiera, a nic nie zostaje zapisane na dysku.
3. Każdą opcję z wymagania 7 da się zmienić w trakcie lecącej animacji bez zamykania okna. Opcje z wymagania 8 restartują symulację, a opcje z wymagania 9 działają dalej na bieżącym polu, zgodnie z tymi wymaganiami.
4. Przełączenie stali na miedź w trakcie stygnięcia nie zeruje czasu symulacji, a temperatura płytki wyrównuje się wyraźnie szybciej.
5. W scenariuszu akademickim błąd maksymalny i średniokwadratowy są widoczne na żywo, a przy zagęszczaniu siatki i kroku czasu maleją w drugim rzędzie, w granicach tolerancji zapisanej w `PLAN.md`.
6. W scenariuszach stygnięcie, element z grzaniem i płytka do grzania zmiana energii płytki zgadza się z ciepłem dostarczonym przez źródło i nagrzewnicę minus ciepło oddane, w granicach tolerancji zapisanej w `PLAN.md`.
7. W elemencie z grzaniem przy stałej mocy, po dojściu do równowagi, moc źródła równa się mocy oddanej do otoczenia, w granicach tolerancji zapisanej w `PLAN.md`.
8. W elemencie z grzaniem przy profilu cyklicznym i wartościach startowych źródło włącza się i wyłącza co 60 s, a temperatura w środku źródła rośnie i spada w rytm cyklu.
9. W płytce do grzania przy lecącej animacji:
   - przytrzymanie przycisku na mapie podnosi temperaturę w podświetlonym kole,
   - przeciągnięcie kursora zostawia nagrzany ślad wzdłuż drogi,
   - w pauzie przytrzymanie przycisku nie zmienia pola temperatury.
10. W scenariuszu akademickim przełącznik nagrzewnicy jest wyszarzony. Wejście do płytki do grzania włącza nagrzewnicę, a przejście z niej do stygnięcia ją wyłącza.
11. W stygnięciu z wartościami startowymi (200 C) przełączenie materiału na FR4 od razu pokazuje ostrzeżenie o temperaturze granicznej. Ostrzeżenie znika, gdy najwyższa temperatura spadnie poniżej limitu FR4. Na stali przy tych samych wartościach ostrzeżenia nie ma.
12. Przy skali stałej kolor stygnącej płytki zmienia się w czasie w stronę koloru temperatury otoczenia. Przy skali automatycznej kontrast rozkładu jest widoczny w każdej klatce.
13. Na sprzęcie autora projektu animacja trzyma co najmniej 30 klatek na sekundę na siatce równej pełnemu limitowi, w warunkach pomiaru zapisanych w `PLAN.md`.
14. Kliknięcie eksportu tworzy w `output/` plik PNG z datą, godziną i scenariuszem w nazwie, także gdy katalogu wcześniej nie było, a symulacja się nie zatrzymuje.
15. Tabela materiałów zawiera pięć materiałów z wymagania 6, każdy ze stałymi i temperaturą graniczną, każda wartość ze źródłem. Stałe i temperatury topnienia metali pochodzą z podręcznika Incropera, "Fundamentals of Heat and Mass Transfer", stałe dla 300 K. Wartości FR4, w tym przewodność w płaszczyźnie płytki i temperatura zeszklenia, to typowe wartości literaturowe z adnotacją o rozrzucie.
16. Automatyczne testy fizyki i numeryki przechodzą. Statyczna analiza, formatowanie i sprawdzanie typów z lekkiej wersji standardów przechodzą bez błędów.
17. `README.md`, `MODULE_ALGORITHM.md`, `MODULE.md` i `JAK_DZIALA_SYMULACJA.md` istnieją i mają treść z wymagań 32-35. Autor projektu przeczytał `JAK_DZIALA_SYMULACJA.md` i akceptuje go jako zrozumiały.

## Reguły domenowe

- Scenariusz akademicki: `u_t = u_xx + u_yy` na kwadracie `[0, 1] x [0, 1]`, `u = 0` na brzegu, `u0 = sin(pi * x) * sin(pi * y)`. Rozwiązanie dokładne: `u = exp(-2 * pi^2 * t) * sin(pi * x) * sin(pi * y)`.
- Scenariusze SI, model cienkiej płytki o grubości `d`: `rho * c * u_t = k * (u_xx + u_yy) - (2 * h / d) * (u - u_ot) + q + q_n`. Na krawędziach obowiązuje warunek Robina `-k * du/dn = h * (u - u_ot)`.
- Źródło elementu: `q = P / (A_src * d)` w obszarze źródła o polu `A_src` i mocy `P`, a poza nim `q = 0`. W stygnięciu i w płytce do grzania źródła elementu nie ma, więc `q = 0` i `P = 0`.
- Nagrzewnica: `q_n = P_n * g / d` w kole o promieniu `R` wokół kursora, gdy przycisk jest wciśnięty i animacja leci. W pozostałych przypadkach `q_n = 0`. `g` to rozkład Gaussa przycięty do koła i znormalizowany tak, że całka `g` po kole wynosi 1, więc całkowita moc w kole to `P_n`. Gdy koło wystaje poza płytkę, `q_n` działa tylko na części koła leżącej na płytce, więc do płytki trafia mniej niż `P_n`. Szerokość rozkładu względem promienia ustala `PLAN.md` do akceptacji autora projektu.
- Energia płytki: `E = rho * c * d * całka(u dA)`. Bilans: `dE/dt = P + P_n,p - całka(2 * h * (u - u_ot) dA) - całka_po_brzegu(h * d * (u - u_ot) dl)`, gdzie `P_n,p` to moc nagrzewnicy, która trafiła na płytkę. W równowadze przy stałej mocy i bez nagrzewnicy `dE/dt = 0`.
- Materiał jest jednorodny w ramach płytki, a przewodność stała, więc równanie jest liniowe.
- Model cienkiej płytki zakłada stałą temperaturę w grubości płytki. Wymaga to małej liczby Biota `h * d / k`, liczonej z przewodnością w poprzek płytki.
- Równanie rozwiązuje metoda Cranka-Nicolsona na prostokątnej siatce różnic skończonych. Oczekiwany rząd zbieżności to drugi w przestrzeni i w czasie.
- Błąd w scenariuszu akademickim to błąd maksymalny i średniokwadratowy po węzłach siatki.
- Temperatura graniczna materiału: dla metali temperatura topnienia, dla FR4 temperatura zeszklenia. Ostrzeżenie porównuje z nią najwyższą temperaturę na płytce.
- Temperatury w scenariuszach SI są pokazywane w stopniach Celsjusza, a scenariusz akademicki jest bezwymiarowy.
- Źródłem prawdy dla wartości materiałowych są: podręcznik Incropera dla metali (stałe dla 300 K, temperatury topnienia) oraz typowe wartości literaturowe dla FR4 (przewodność w płaszczyźnie płytki, temperatura zeszklenia).

## Zależności i wpływ na inne moduły

- Repozytorium nie ma dziś kodu ani modułów, więc zmiana nie wpływa na nic istniejącego.
- Pełny limit siatki zależy od sprzętu autora projektu i jest wyznaczany pomiarem. Na innym komputerze może być za wysoki, dlatego istnieje wariant 200 x 200.
- `JAK_DZIALA_SYMULACJA.md` zależy od działającej aplikacji, bo potrzebuje zrzutów ekranu.
- Standardy repozytorium leżą tylko lokalnie i nie są wersjonowane. Część z nich odwołuje się do plików, których w repozytorium nie ma.
- Niezacommitowana zmiana `.gitignore` w kopii roboczej ignoruje katalogi z planami i z dokumentacją standardów, więc ten PRD też jest tylko lokalny.

## Ryzyka i uwagi

- Model cienkiej płytki dla FR4 może wyjść poza swoją ważność przy dużym współczynniku przejmowania ciepła albo dużej grubości. Zakresy suwaków muszą to uwzględnić.
- Metoda Cranka-Nicolsona jest stabilna przy każdym kroku czasu, ale przy dużym kroku daje niefizyczne oscylacje przy ostrych zmianach, na przykład przy włączeniu źródła albo nagrzewnicy. Gaussowski profil nagrzewnicy łagodzi ten problem, ale zakres kroku czasu dalej musi go ograniczać.
- Przy dużej siatce każda zmiana materiału, współczynnika przejmowania ciepła, grubości albo kroku czasu wymaga ponownego przygotowania układu równań. Typowe solvery bezpośrednie dla macierzy rzadkich liczą na jednym wątku, więc wielordzeniowy procesor nie przyspiesza ich wprost. Płynność przy pełnym limicie trzeba potwierdzić pomiarem.
- Nagrzewnica przesuwa się razem z kursorem w każdej klatce. Jej obszar nie może więc wymagać ponownego przygotowania układu równań, bo przy każdym ruchu myszy animacja by przycinała.
- Ilość ciepła z nagrzewnicy zależy od tempa animacji: przy szybkim tempie krótkie przytrzymanie przycisku to długie grzanie w czasie fizycznym. Bez wyjaśnienia w dokumencie objaśniającym może to zaskakiwać.
- Próg 30 klatek na sekundę zaproponował agent, a autor projektu go zaakceptował. Pełny limit siatki zależy od tego progu.
- Wartości FR4 w literaturze mają duży rozrzut, a materiał przewodzi inaczej w płaszczyźnie i w poprzek. Temperatura zeszklenia FR4 jest niższa niż domyślne 200 C w stygnięciu, więc ostrzeżenie pojawi się tam od razu - to zamierzone.
- Na płytce do grzania cała płytka ma na starcie temperaturę otoczenia, więc skala stała od temperatury otoczenia w górę ma zerową rozpiętość. Potrzebna jest minimalna rozpiętość skali, inaczej mapa startowa nie ma sensownych kolorów.
- Interfejs nie ma testów automatycznych, więc jego regresje, także w obsłudze myszy przy nagrzewnicy, wychodzą dopiero przy ręcznym sprawdzeniu.
- Plik konfiguracyjny jest edytowany ręcznie, więc jego walidacja przy starcie jest jedyną ochroną przed błędnymi wartościami.
- Fizyczny czas zjawisk różni się między materiałami o kilka rzędów wielkości: miedź wyrównuje temperaturę w minutach, FR4 w godzinach. Tempo animacji musi obejmować ten zakres.
