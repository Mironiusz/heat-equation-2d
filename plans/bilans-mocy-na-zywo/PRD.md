# PRD: Bilans mocy na żywo

Stan dokumentu: 2026-12-14, na podstawie `SEED.md` i `SHAPE.md` (wywiad zamknięty). Decyzje oznaczone `[agent]` podjął agent w `SHAPE.md` albo w tym PRD, a autor projektu może je zmienić przy akceptacji.

## Cel biznesowy

Okno aplikacji pokazuje na żywo bilans mocy płytki: ile mocy płytka dostaje, ile oddaje i jak te moce schodzą się w równowadze. Inicjatywa rozszerza projekt "Rozwiązanie równania ciepła w 2D" (`plans/rownanie-ciepla-2d/PRD.md`), którego celem jest zrozumienie i pokazanie rozchodzenia się ciepła w płytce, z weryfikacją poprawności. Odbiorcą jest autor projektu, który ogląda symulację i steruje nią na żywo.

## Problem i jego skutki

- Aplikacja liczy energię płytki oraz ciepło dostarczone i oddane w każdej klatce (`FrameResult`), ale żaden element okna tych liczb nie pokazuje. Korzystają z nich tylko testy.
- Równowagę mocy z kryterium 7 pierwotnego PRD widać tylko w wyniku testu. Na ekranie nie widać, że element z grzaniem dochodzi do stanu, w którym moc źródła równa się mocy oddanej.
- Domknięcie bilansu energii z kryterium 6 też sprawdzają tylko testy, więc przy zmianach na żywo autor nie widzi, czy symulacja nadal je spełnia.
- Bez podziału mocy oddanej na powierzchnie i krawędzie nie widać, że cienka płytka oddaje ciepło prawie wyłącznie powierzchniami.
- Nagrzewnica przy krawędzi daje płytce mniej mocy, niż pokazuje suwak, bo część koła wystaje poza płytkę. Dziś nic w oknie tego nie pokazuje.

## Zakres

- Czwarty panel wizualizacji "Bilans mocy" w dolnym pasie okna, obok wykresu w czasie, z własnym checkboxem widoczności jak trzy obecne panele. Widoczny od startu aplikacji.
- Siedem krzywych mocy w czasie, każda z checkboxem w panelu sterowania przełączanym na żywo:
  - dostarczona łącznie i oddana łącznie (krzywe bazowe, zaznaczone po starcie),
  - dostarczona przez źródło elementu i przez nagrzewnicę,
  - oddana przez powierzchnie i przez krawędzie,
  - tempo zmiany energii płytki `dE/dt`.
- Etykieta nad wykresem z bieżącą mocą widocznych krzywych w W.
- W scenariuszu akademickim panel zostaje, pokazuje napis, że bilans dotyczy scenariuszy SI, a checkboxy krzywych są wyszarzone.
- Rozszerzenie danych klatki o składowe bilansu: ciepło ze źródła i z nagrzewnicy osobno, ciepło oddane przez powierzchnie i przez krawędzie osobno oraz zmianę energii płytki w klatce.
- Testy automatyczne składowych bilansu i mocy na wykresie.
- Ponowny pomiar płynności (kryterium 13 pierwotnego PRD) z widocznym panelem bilansu.
- Dokumentacja: nowa podsekcja o czytaniu wykresu bilansu w `JAK_DZIALA_SYMULACJA.md` z nowym zrzutem w `img/`, powtórzony zrzut `img/plytka_do_grzania_start.png`, aktualizacja `heat2d/MODULE.md` oraz wzmianek o trzech panelach w `README.md` i `JAK_DZIALA_SYMULACJA.md`.

## Poza zakresem

- Liczby charakterystyczne w pasku stanu: dyfuzyjność, czas wyrównania `L^2 / alpha`, stała stygnięcia, liczba Biota, liczba Fouriera.
- Błąd bilansu (niedomknięcie kryterium 6) jako osobna liczba nad wykresem. Pokazywane są same moce w W.
- Wybór krzywych w pliku konfiguracyjnym i przełączanie krzywych kliknięciem w legendę.
- Samoczynne chowanie panelu w scenariuszu akademickim.
- Bilans w scenariuszu akademickim, bo w postaci bezwymiarowej z warunkiem Dirichleta energii i ciepła się nie liczy.
- Osobna oś Y dla krzywych o małych wartościach, na przykład dla krawędzi.
- Wspólne przybliżanie i przesuwanie osi czasu wykresu w czasie i wykresu bilansu `[agent]`.
- Zapis historii bilansu do pliku. Panel trafia na dysk tylko przez istniejący eksport PNG.
- Ponowne zrobienie zrzutów w `img/` innych niż okno po starcie.
- Zmiana pierwotnego PRD. Jego wymaganie 22 o trzech panelach rozszerza ten dokument `[agent]`.

## Wymagania funkcjonalne

### Panel i układ okna

1. Panel "Bilans mocy" jest czwartym panelem wizualizacji. Jego checkbox stoi po "Mapa ciepła", "Powierzchnia 3D" i "Wykres w czasie" i po starcie jest zaznaczony.
2. Dolny pas okna dzieli się poziomo: wykres w czasie po lewej, bilans mocy po prawej, po połowie szerokości, z przeciąganym podziałem `[agent]`. Gdy jeden z nich jest ukryty, drugi zajmuje cały pas.
3. Eksport PNG obejmuje panel bilansu, bo zapisuje zrzut całego okna.

### Krzywe

4. Oś X to czas symulacji w s od ostatniego restartu, oś Y to moc w W, wspólna dla wszystkich krzywych. Zakres osi Y dopasowuje się automatycznie i obejmuje wartości ujemne. Na 0 W stoi pozioma linia odniesienia `[agent]`.
5. Krzywe, ich definicje i style:

| Krzywa | Definicja | Równa zeru, gdy | Styl `[agent]` |
| --- | --- | --- | --- |
| Dostarczona | źródło elementu + nagrzewnica | stygnięcie bez nagrzewnicy | czerwona, ciągła, gruba |
| Źródło elementu | moc źródła elementu | stygnięcie, płytka do grzania, przerwa cyklu | czerwona, przerywana |
| Nagrzewnica | moc nagrzewnicy, która trafia do płytki, czyli tylko z części koła leżącej na płytce | przycisk puszczony, tryb nagrzewnicy wyłączony, pauza | czerwona, kropkowana |
| Oddana | powierzchnie + krawędzie, dodatnia, gdy ciepło płynie do otoczenia | płytka w temperaturze otoczenia | niebieska, ciągła, gruba |
| Przez powierzchnie | `całka(2h * (u - T_ot) dA)` | jak wyżej | niebieska, przerywana |
| Przez krawędzie | `całka_po_brzegu(h * d * (u - T_ot) dl)` | jak wyżej | niebieska, kropkowana |
| `dE/dt` | zmiana energii płytki w klatce przez czas klatki | równowaga | zielona, ciągła, cienka |

6. Moc na wykresie to średnia za klatkę: ciepło z kroków klatki podzielone przez czas tych kroków, `steps * dt`. Średnia domyka bilans dokładnie, a przy tempie 0.5 s na klatkę rozmycie przełączenia cyklu 60 s jest niewidoczne.
7. `dE/dt` to energia płytki na końcu klatki minus energia na początku klatki, podzielone przez `steps * dt`. Obie energie są liczone ze współczynnikami obowiązującymi w tej klatce, czyli po zastosowaniu zmian na żywo. Dzięki temu zmiana materiału albo grubości, która zmienia pojemność cieplną bez przepływu ciepła, nie daje skoku krzywej `[agent]`.
8. Klatka bez kroków (`steps = 0`: pauza, odświeżenie po restarcie, tempo mniejsze od kroku czasu) nie dopisuje punktu i nie zmienia liczb nad wykresem.

### Sterowanie krzywymi

9. Grupa "Krzywe bilansu" w panelu sterowania, pod checkboxami paneli, ma siedem checkboxów w kolejności z tabeli `[agent]`. Po starcie zaznaczone są tylko "Dostarczona" i "Oddana".
10. Przełączenie checkboxa w trakcie animacji od razu chowa albo pokazuje krzywą. Historia jest zapisywana dla wszystkich krzywych, także ukrytych, więc pokazana krzywa ma przebieg od ostatniego restartu `[agent]`.
11. Stan checkboxów krzywych to ustawienie widoku, jak tryb skali kolorów: nie zmienia się przy restarcie ani przy zmianie scenariusza `[agent]`.
12. Krzywe stale równe zeru w danym scenariuszu nie są wyszarzane. O ich widoczności decyduje tylko checkbox `[agent]`.

### Liczby nad wykresem

13. Etykieta nad wykresem wypisuje nazwę i bieżącą moc każdej widocznej krzywej w W z dwoma miejscami po przecinku, w kolejności z tabeli `[agent]`.
14. W pauzie liczby pokazują ostatnią klatkę z krokami. Po restarcie, do pierwszej klatki z krokami, w miejscu liczb stoi kreska `[agent]`.

### Restart i scenariusze

15. Historia bilansu czyści się razem z wykresem w czasie przy każdym restarcie: zmianie scenariusza, siatki, wymiarów płytki, boku albo środka źródła i po przycisku reset. Zmiany na żywo, na przykład materiału, `h`, grubości, temperatury otoczenia, mocy, profilu albo kroku czasu, historii nie czyszczą.
16. W scenariuszu akademickim w miejscu wykresu stoi napis, że bilans mocy dotyczy scenariuszy SI: stygnięcia, elementu z grzaniem i płytki do grzania. Checkboxy krzywych są wyszarzone, a po powrocie do scenariusza SI wracają w poprzednim stanie.

### Dokumentacja

17. `JAK_DZIALA_SYMULACJA.md` dostaje w sekcji 3 "Jak czytać wykresy" podsekcję o wykresie bilansu. Tłumaczy ona po ludzku:
    - co znaczy każda krzywa i każdy wzór, słowami, symbol po symbolu,
    - dlaczego przy stałej mocy dostarczona i oddana się schodzą i czym jest wtedy `dE/dt`,
    - dlaczego krawędzie dają tylko kilka procent mocy oddanej,
    - kiedy moc oddana jest ujemna,
    - dlaczego nagrzewnica przy krawędzi daje płytce mniej, niż pokazuje suwak.
18. Podsekcję ilustruje nowy zrzut w `img/`: element z grzaniem przy stałej mocy po dojściu do równowagi, z włączonymi wszystkimi krzywymi.
19. Opis okna po starcie, lista checkboxów paneli i zrzut `img/plytka_do_grzania_start.png` w `JAK_DZIALA_SYMULACJA.md`, pierwszy akapit `README.md` oraz `heat2d/MODULE.md` mówią o czterech panelach. `MODULE.md` opisuje nowe dane klatki i panel bilansu, a pola energii przestają być opisane jako używane tylko przez testy.

## Reguły domenowe

Wykres pokazuje bilans energii z pierwotnego PRD, uśredniony po klatce animacji.

- Energia płytki liczona względem 0 C: `E = rho * c * d * całka(u dA)`.
- Bilans energii płytki: `dE/dt = P_zr + P_n - P_pow - P_kr`, gdzie `P_zr` to moc źródła elementu, `P_n` moc nagrzewnicy, która trafiła na płytkę, `P_pow = całka(2h * (u - T_ot) dA)` i `P_kr = całka_po_brzegu(h * d * (u - T_ot) dl)`.
- Moc w klatce `k` z `n_k` krokami to ciepło tej klatki podzielone przez jej czas: `P_k = Q_k / (n_k * dt)`. Ciepło ze źródła i ciepło oddane są całkowane trapezem w czasie, tak jak liczy je metoda Cranka-Nicolsona. Moc nagrzewnicy jest stała w obrębie klatki.
- `dE/dt` w klatce `k`: `(E_k_koniec - E_k_początek) / (n_k * dt)`. Obie energie są liczone z tym samym `rho * c * d`, obowiązującym w tej klatce.
- W każdej klatce z krokami `dE/dt` równa się dostarczonej minus oddanej z resztą względną najwyżej 1e-9, czyli w tolerancji kryterium 6 pierwotnego PRD (`plans/rownanie-ciepla-2d/PLAN.md`, decyzja 14).
- W elemencie z grzaniem przy stałej mocy i bez nagrzewnicy `dE/dt` dąży do 0, a oddana do dostarczonej. W równowadze `|P_oddana - P| / P <= 1e-6` (kryterium 7).
- Moc oddana jest dodatnia, gdy płytka jest cieplejsza od otoczenia, i ujemna, gdy jest chłodniejsza, na przykład po podniesieniu temperatury otoczenia na żywo.
- Udział krawędzi w mocy oddanej zależy tylko od geometrii: `d * L / (2A + d * L)`, gdzie `L` to obwód, a `A` pole płytki. Nie zależy od `h`, materiału ani temperatury.

Szacunki z modelu skupionego, czyli przy jednorodnej temperaturze płytki, dla wartości startowych z `config/simulation.toml`. Pojemność `C = rho * c * d * A`, przewodność do otoczenia `G = 2hA + h * d * L`, stała czasowa `tau = C / G`:

| Scenariusz | Płytka | C [J/K] | G [W/K] | tau [s] | Udział krawędzi |
| --- | --- | --- | --- | --- | --- |
| Element z grzaniem | Al 10 x 10 cm, 1.6 mm | 39 | 0.206 | 189 | 3.1% |
| Stygnięcie | stal węglowa 20 x 10 cm, 2 mm | 136 | 0.412 | 331 | 2.9% |
| Płytka do grzania | Al 20 x 20 cm, 2 mm | 195 | 0.816 | 239 | 2.0% |

## Kryteria akceptacji

Kryteria 1-5 i 9-15 sprawdza się ręcznie w oknie, 6-8 testami automatycznymi, a 16-18 pomiarem i przeglądem. Liczby z kryteriów 3 i 5 sprawdzono na solverze 2026-12-14 przy siatce 200 x 200: w elemencie po 900 s różnica wynosi 0.87%, a `dE/dt` 0.044 W, w stygnięciu oddana w pierwszej klatce to 74.10 W.

1. Po uruchomieniu z poprawną konfiguracją okno ma cztery zaznaczone checkboxy paneli. Panel "Bilans mocy" stoi obok wykresu w czasie, zaznaczone są tylko krzywe "Dostarczona" i "Oddana", wykres jest pusty, a nad nim stoją kreski zamiast liczb.
2. W płytce do grzania przy lecącej animacji i przycisku przytrzymanym na środku płytki "Dostarczona" pokazuje 20.00 W, czyli moc z suwaka nagrzewnicy. Po puszczeniu przycisku spada do 0.00 W. Gdy koło wystaje poza płytkę, pokazuje mniej niż 20.00 W.
3. W elemencie z grzaniem przy profilu stałym i wartościach startowych "Dostarczona" pokazuje 5.00 W od pierwszej klatki. "Oddana" rośnie od 0 i po 900 s czasu symulacji różni się od dostarczonej o mniej niż 1%. Włączona krzywa `dE/dt` maleje od około 5 W do poniżej 0.05 W.
4. W elemencie z grzaniem przy profilu cyklicznym i wartościach startowych "Dostarczona" przełącza się między 5 W a 0 W co 60 s, "Oddana" jest gładka i nie dogania dostarczonej, a `dE/dt` zmienia znak przy każdym przełączeniu.
5. W stygnięciu przy wartościach startowych "Oddana" startuje od 74 W ± 2%, z czego około 72 W przez powierzchnie i 2.2 W przez krawędzie, i maleje. `dE/dt` leży pod zerem jako lustrzane odbicie oddanej.
6. Test: w stygnięciu, elemencie z grzaniem i płytce do grzania z aktywną nagrzewnicą, w każdej klatce z krokami, źródło plus nagrzewnica równa się dostarczonej, a powierzchnie plus krawędzie oddanej, z resztą względną najwyżej 1e-12. `dE/dt` równa się dostarczonej minus oddanej z resztą względną najwyżej 1e-9.
7. Test: zmiana materiału ze stali na aluminium i zmiana grubości na żywo w stygnięciu nie psują bilansu w klatce zmiany, czyli `dE/dt` dalej równa się dostarczonej minus oddanej w tolerancji z kryterium 6.
8. Test: z klatki bez kroków nie powstaje punkt bilansu, a w scenariuszu akademickim wszystkie składowe bilansu w danych klatki są równe 0.
9. W pauzie wykres nie dostaje punktów, a liczby nad wykresem pokazują ostatnią klatkę z krokami.
10. Przełączenie checkboxa krzywej w trakcie animacji od razu chowa albo pokazuje krzywą. Pokazana krzywa ma przebieg od ostatniego restartu, a liczby nad wykresem dotyczą tylko widocznych krzywych.
11. Po restarcie z każdej przyczyny z wymagania 15 wykres bilansu jest pusty, a stan checkboxów krzywych się nie zmienia. Zmiana materiału na żywo zostawia historię, a krzywe biegną dalej bez skoku `dE/dt`.
12. W scenariuszu akademickim panel pokazuje napis o scenariuszach SI, a checkboxy krzywych są wyszarzone. Po powrocie do scenariusza SI checkboxy są odblokowane w poprzednim stanie.
13. Po wystygnięciu płytki i podniesieniu temperatury otoczenia powyżej temperatury płytki "Oddana" schodzi poniżej zera, a oś Y to pokazuje.
14. Odznaczenie checkboxa "Bilans mocy" chowa panel, a wykres w czasie zajmuje cały dolny pas. Odznaczenie wykresu w czasie daje cały pas bilansowi.
15. Eksport PNG zawiera panel bilansu.
16. Na sprzęcie autora projektu animacja trzyma co najmniej 30 klatek na sekundę przy pełnym limicie siatki, z widocznym panelem bilansu i wszystkimi siedmioma krzywymi, w warunkach pomiaru `tools/measure_frame_rate.py`.
17. Testy automatyczne, statyczna analiza, formatowanie i sprawdzanie typów przechodzą bez błędów.
18. Dokumentacja ma treść z wymagań 17-19. Autor projektu przeczytał nową podsekcję `JAK_DZIALA_SYMULACJA.md` i akceptuje ją jako zrozumiałą.

## Zależności i wpływ na inne moduły

Zmiana dotyka rekordu klatki, pętli klatki i okna. Solver i plik konfiguracyjny zostają bez zmian. Nazwy nowych pól i funkcji ustala `PLAN.md`.

| Plik | Zmiana |
| --- | --- |
| `heat2d/heat2d_records.py` | `FrameResult` dostaje ciepło klatki ze źródła i z nagrzewnicy, ciepło oddane przez powierzchnie i przez krawędzie oraz energię płytki na początku klatki. `energy_j`, `energy_supplied_j` i `energy_lost_j` zostają jako sumy, bo używają ich testy bilansu `[agent]`. |
| `heat2d/heat2d_helpers/heat2d_helpers_domain.py` | Nowa funkcja zwraca ujście osobno przez powierzchnie i przez krawędzie. `resolve_heat_loss_w` zostaje i zwraca sumę, bo używają jej testy `[agent]`. |
| `heat2d/heat2d_logic.py` | `advance_frame` sumuje składowe osobno i liczy energię na początku klatki po zastosowaniu zmian na żywo. `current_frame` zwraca zerowe składowe. |
| `heat2d/heat2d_gui/heat2d_gui_controls.py` | Czwarta wartość `PanelName` i grupa "Krzywe bilansu" z siedmioma checkboxami. |
| `heat2d/heat2d_gui/heat2d_gui_panels.py` | Nowy panel bilansu z etykietą wartości, korzystający z bufora historii `_SeriesBuffer`. |
| `heat2d/heat2d_gui/heat2d_gui_window.py` | Poziomy podział dolnego pasa, czwarty panel w słowniku paneli, przekazywanie klatek i stanu scenariusza akademickiego. |
| `tools/measure_frame_rate.py` | Pomiar z czterema panelami i wszystkimi krzywymi bilansu. |
| `tests/heat2d/` | Testy z kryteriów 6-8 w `test_heat2d_cases.py`, `test_heat2d_logic_units.py` i `test_heat2d_domain_units.py`. |
| Dokumentacja | `JAK_DZIALA_SYMULACJA.md`, `README.md`, `heat2d/MODULE.md`, `img/`, według wymagań 17-19. |

- Dziś z pól energii korzystają `test_energy_balance_holds_with_active_heater` i `test_element_reaches_power_balance_at_constant_power` w `test_heat2d_cases.py` oraz testy w `test_heat2d_logic_units.py`. Muszą przejść bez zmian.
- Pierwotny `PRD.md` i `PLAN.md` w `plans/rownanie-ciepla-2d/` zostają bez zmian. Ten PRD rozszerza ich wymaganie 22 i kryterium 13.
- Obliczenia na krok praktycznie się nie zmieniają, bo podział strat już jest liczony. Na klatkę dochodzi jedno liczenie energii płytki, czyli jeden iloczyn skalarny po węzłach.
- Historia siedmiu krzywych i czasu to 64 B na klatkę. Godzina animacji przy 60 klatkach na sekundę daje około 14 MB, a z podwajaniem pojemności bufora do około 28 MB. Wykres w czasie też nie ma limitu historii, więc to nie jest nowe ryzyko.
- Dane żyją tylko w pamięci. Aplikacja nie przetwarza danych osobowych i nie łączy się z siecią.

## Ryzyka i uwagi

- Zmiana materiału albo grubości zmienia energię płytki bez przepływu ciepła. Gdyby `dE/dt` liczyć z różnicy `energy_j` między klatkami, zmiana stali na aluminium w stygnięciu przy 200 C dałaby jednoklatkowy pik około 15 kW. Wymaganie 7 tego unika, a kryterium 7 to sprawdza na aluminium, bo miedź ma prawie tę samą pojemność cieplną na objętość co stal (3.44 wobec 3.41 MJ/(m^3 K)) i pik byłby niewidoczny.
- Krzywa krawędzi to 2-3% mocy oddanej, więc na wspólnej osi leży prawie płasko przy zerze. To poprawna fizyka i lekcja o cienkiej płytce. Dokładną wartość pokazują liczby nad wykresem, a osobna oś jest poza zakresem.
- Średnia za klatkę rozmywa przełączenie cyklu, gdy tempo jest duże względem cyklu. Prostokąt staje się wtedy trapezem o zboczu długości jednej klatki. Przy wartościach startowych (0.5 s na klatkę wobec 60 s cyklu) tego nie widać.
- W płytce do grzania tempo 0.05 s przy kroku 0.02 s daje na zmianę 2 i 3 kroki na klatkę. Moc liczona jako ciepło klatki podzielone przez tempo skakałaby między 80% a 120% prawdziwej wartości, dlatego wymaganie 6 dzieli przez `steps * dt`.
- Jeśli kryterium 16 nie przejdzie, pełny limit siatki z pierwotnego PRD trzeba obniżyć. Wykres w czasie już przycina dane do widoku i przerzedza je, więc panel bilansu powinien robić to samo i rysować tylko widoczne krzywe.
- Moc nagrzewnicy na wykresie różni się od suwaka, gdy koło wystaje poza płytkę. Bez wyjaśnienia w `JAK_DZIALA_SYMULACJA.md` może to wyglądać na błąd.
- Dwa miejsca po przecinku chowają moce poniżej 0.005 W, na przykład krawędzie płytki prawie wystygłej. To akceptowalne, bo takie moce nie mają znaczenia dla bilansu.
- Interfejs nie ma testów automatycznych, więc regresje panelu i checkboxów wychodzą dopiero przy ręcznym sprawdzeniu.

## Otwarte pytania

Brak blokujących. Pytania do użytkownika rozstrzygnął wywiad w `SHAPE.md`. Do potwierdzenia przy akceptacji zostają decyzje `[agent]` dodane w tym PRD:

- Podział dolnego pasa po połowie, z przeciąganym podziałem (wymaganie 2).
- Pozioma linia odniesienia na 0 W (wymaganie 4).
- Kolory i style krzywych: czerwienie dla dostarczonej, błękity dla oddanej, zieleń dla `dE/dt` (wymaganie 5).
- `dE/dt` z energii liczonych tymi samymi współczynnikami na początku i na końcu klatki (wymaganie 7).
- Grupa "Krzywe bilansu" pod checkboxami paneli (wymaganie 9).
- Dwa miejsca po przecinku i kreska po restarcie w liczbach nad wykresem (wymagania 13 i 14).
- Istniejące pola energii i `resolve_heat_loss_w` zostają jako sumy (Zależności).
- Bez wspólnego przybliżania osi czasu obu wykresów (Poza zakresem).

Nazwy nowych pól, funkcji i pliku zrzutu ustala `PLAN.md`.
