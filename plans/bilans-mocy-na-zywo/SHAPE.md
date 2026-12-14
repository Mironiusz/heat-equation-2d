# Shape: Bilans mocy na żywo

Stan dokumentu: 2026-12-14, wywiad zamknięty
Regulator: seed go nie podaje. Do użytkownika poszła każda decyzja z więcej niż jednym wariantem, która zmienia to, co widać w oknie, albo ilość pracy. Drobne decyzje techniczne podjąłem sam i oznaczyłem je `[agent]`.

## Problem

Aplikacja liczy bilans energii płytki, ale go nie pokazuje (źródło: `SEED.md`). `FrameResult` niesie energię płytki oraz ciepło dostarczone i oddane w klatce, ale korzystają z nich tylko testy. Równowagę mocy z kryterium 7 pierwotnego PRD (element z grzaniem przy stałej mocy dochodzi do stanu, w którym moc źródła równa się mocy oddanej) widać dziś tylko w wyniku testu, a w oknie aplikacji nie. Celem jest wykres mocy dostarczonej i oddanej na żywo, na którym widać, jak krzywe się schodzą.

## Odbiorca i wyzwalacz

- Odbiorcą jest autor projektu, który ogląda symulację i steruje nią na żywo (źródło: `plans/rownanie-ciepla-2d/SHAPE.md`). Odbiorca jest ten sam co w pierwotnym projekcie.
- Wyzwalacz: każda klatka animacji w scenariuszu SI dopisuje punkt do wykresu bilansu. Kliknięcie checkboxa krzywej od razu chowa albo pokazuje krzywą.

## Stan obecny

Ustalenia z repozytorium na 2026-12-14:

- `FrameResult` w `heat2d/heat2d_records.py` ma pola `energy_j`, `energy_supplied_j` i `energy_lost_j`. W scenariuszu akademickim wszystkie są równe 0, a dwa ostatnie dotyczą tylko kroków policzonych w danej klatce. Nie ma pól z podziałem dostarczonego ciepła na źródło i nagrzewnicę ani oddanego na powierzchnie i krawędzie.
- `SimulationSession.advance_frame` w `heat2d/heat2d_logic.py` liczy moc źródła na początku i na końcu każdego kroku, a moc nagrzewnicy raz na klatkę, więc w obrębie klatki jest stała. Ciepło dostarczone i oddane sumuje trapezem w czasie, tak jak metoda Cranka-Nicolsona. Ciepło źródła i nagrzewnicy trafia do jednej sumy `supplied`.
- `SimulationSession.current_frame`, wołane w pauzie i po restarcie, zwraca klatkę z `steps = 0` i zerowym ciepłem dostarczonym i oddanym.
- `resolve_heat_loss_w` w `heat2d/heat2d_helpers/heat2d_helpers_domain.py` liczy osobno ujście przez powierzchnie `2h * w * (u - T_ot)` i przez krawędzie `h d * l * (u - T_ot)`, ale zwraca tylko ich sumę.
- `build_heater_power` w `heat2d/heat2d_helpers/heat2d_helpers_builders.py`: koło leżące w całości na płytce oddaje dokładnie moc z suwaka, a koło wystające poza płytkę oddaje płytce tylko część tej mocy.
- Okno (`heat2d/heat2d_gui/heat2d_gui_window.py`) ma panel sterowania po lewej, a po prawej u góry mapę ciepła i powierzchnię 3D, pod nimi wykres w czasie. Widoczność paneli przełączają trzy checkboxy `PanelName` z `heat2d/heat2d_gui/heat2d_gui_controls.py`, po starcie wszystkie są zaznaczone. Timer klatek tyka co 16 ms (`FRAME_INTERVAL_MS`).
- `TimePlotPanel` w `heat2d/heat2d_gui/heat2d_gui_panels.py` ma nad wykresem etykietę z bieżącymi wartościami, bufor historii `_SeriesBuffer`, który podwaja pojemność, przycinanie do widoku i automatyczne przerzedzanie. Dopisuje punkt tylko wtedy, gdy przesunął się czas, a historię czyści przy zmianie `generation`, czyli przy restarcie.
- Eksport PNG (`apply_png_export`) zapisuje zrzut całego okna, więc nowy panel trafi do eksportu bez zmian w samym eksporcie.
- Pasek stanu pokazuje ostrzeżenie, czas, kroki na klatkę, FPS i maksimum temperatury. Żaden element GUI nie odwołuje się do pól energii.
- Bilans sprawdzają testy `test_energy_balance_holds_with_active_heater` i `test_element_reaches_power_balance_at_constant_power` w `tests/heat2d/test_heat2d_cases.py` oraz `test_energy_and_heat_loss` w `tests/heat2d/test_heat2d_domain_units.py`.
- `heat2d/MODULE.md` opisuje pola energii jako "używane przez testy bilansu". `JAK_DZIALA_SYMULACJA.md` wspomina o bilansie tylko jako o czymś, co sprawdzają testy, a w sekcji 3 "Jak czytać wykresy" opisuje wykres punktów kontrolnych i wykres błędu. Opis okna po starcie, zrzut `img/plytka_do_grzania_start.png`, lista checkboxów paneli w tym dokumencie i pierwszy akapit `README.md` mówią o trzech panelach.

## Przyczyna źródłowa i historia łatek

nie dotyczy: nowa funkcjonalność

## Najmniejszy sensowny zakres

- Czwarty panel "Bilans mocy" obok wykresu w czasie, włączany własnym checkboxem tak jak trzy obecne (źródło: użytkownik, 2026-12-14).
- Siedem krzywych mocy w czasie (źródło: użytkownik, 2026-12-14, odpowiedź "w sposób konfigurowalny" razem z wszystkimi trzema rozszerzeniami):
  - dostarczona łącznie i oddana łącznie, czyli krzywe bazowe,
  - oddana przez powierzchnie i oddana przez krawędzie,
  - dostarczona przez źródło elementu i dostarczona przez nagrzewnicę,
  - tempo zmiany energii płytki `dE/dt`.
- Każda krzywa ma checkbox w panelu sterowania, przełączany na żywo w trakcie animacji (źródło: użytkownik, 2026-12-14). Checkboxy mają też obie krzywe bazowe `[agent]`. Odpowiedź "w sposób konfigurowalny" padła na pytanie, w którym krzywe bazowe były opisane jako stałe, więc to mój wniosek, a nie decyzja użytkownika.
- Po starcie zaznaczone są tylko dwie krzywe bazowe (źródło: użytkownik, 2026-12-14).
- Nad wykresem stoi bieżąca moc w W, jak etykieta nad wykresem w czasie (źródło: użytkownik, 2026-12-14). Liczby dotyczą tylko widocznych krzywych `[agent]`.
- Panel jest widoczny od razu po starcie aplikacji (źródło: użytkownik, 2026-12-14).
- W scenariuszu akademickim panel zostaje i pokazuje napis, że bilans mocy dotyczy scenariuszy SI, a checkboxy krzywych są wyszarzone (źródło: użytkownik, 2026-12-14).
- Rozszerzenie danych klatki o składowe potrzebne do krzywych: ciepło ze źródła i z nagrzewnicy osobno, ciepło oddane przez powierzchnie i przez krawędzie osobno. Wynika to z wyboru krzywych.
- Dokumentacja (źródło: użytkownik, 2026-12-14):
  - w `JAK_DZIALA_SYMULACJA.md` sekcja o czytaniu wykresu bilansu: dlaczego krzywe się schodzą i czemu nagrzewnica przy krawędzi daje mniej mocy, niż pokazuje suwak, z nowym zrzutem w `img/`,
  - powtórzony zrzut okna po starcie `img/plytka_do_grzania_start.png`, bo opisuje układ paneli.
- Aktualizacja `heat2d/MODULE.md` o nowe pola i panel oraz wzmianek o trzech panelach w `README.md` i `JAK_DZIALA_SYMULACJA.md`. Wynika to ze standardu dokumentacji, a nie z osobnej decyzji.

## Poza zakresem

- Liczby charakterystyczne w pasku stanu: dyfuzyjność, czas wyrównania `L^2 / alpha`, stała stygnięcia, liczba Biota i liczba Fouriera. Użytkownik wybrał sam bilans mocy (źródło: `SEED.md`).
- Błąd bilansu, czyli niedomknięcie kryterium 6, jako liczba nad wykresem. Użytkownik wybrał same moce w W (2026-12-14).
- Wybór widocznych krzywych w pliku konfiguracyjnym i przełączanie krzywych kliknięciem w legendę. Użytkownik wybrał checkboxy w panelu sterowania (2026-12-14).
- Samoczynne chowanie panelu w scenariuszu akademickim. Użytkownik wybrał pusty panel z napisem (2026-12-14).
- Ponowne zrobienie pozostałych zrzutów w `img/`. Powtórzony jest tylko zrzut okna po starcie (źródło: użytkownik, 2026-12-14). Treść paneli na pozostałych zrzutach dalej się zgadza, zmienia się tylko układ okna.
- Bilans w scenariuszu akademickim. To postać bezwymiarowa z warunkiem Dirichleta, w której energii i ciepła się nie liczy. Wynika to z obecnego `FrameResult`, a nie z nowej decyzji.

## Wymagania funkcjonalne

- Panel "Bilans mocy" jest czwartym panelem wizualizacji, z checkboxem obok "Mapa ciepła", "Powierzchnia 3D" i "Wykres w czasie". Stoi obok wykresu w czasie, w dolnym pasie okna (źródło: użytkownik, 2026-12-14, z opisu wybranej opcji).
- Oś X to czas symulacji w s od ostatniego restartu, a oś Y to moc w W. Wszystkie krzywe są w tych samych jednostkach na jednej osi.
- Definicje krzywych. Moc oddana jest dodatnia, gdy ciepło płynie z płytki do otoczenia.
  - dostarczona przez źródło: moc źródła elementu, równa zeru w stygnięciu i w płytce do grzania,
  - dostarczona przez nagrzewnicę: moc nagrzewnicy, która trafia do płytki, czyli tylko z części koła leżącej na płytce. Bez wciśniętego przycisku i poza trybem nagrzewnicy jest równa zeru,
  - dostarczona łącznie: suma dwóch powyższych,
  - oddana przez powierzchnie: `całka(2h * (u - T_ot) dA)`,
  - oddana przez krawędzie: `całka_po_brzegu(h * d * (u - T_ot) dl)`,
  - oddana łącznie: suma dwóch powyższych,
  - `dE/dt`: tempo zmiany energii płytki.
- Wykres bilansu czyści się razem z wykresem w czasie przy każdym restarcie, czyli przy zmianie scenariusza, siatki, wymiarów płytki, boku albo środka źródła i po przycisku reset. Zmiana na żywo, na przykład materiału, `h`, grubości, temperatury otoczenia, mocy albo profilu, nie czyści historii. Wynika to z reguł restartu pierwotnego PRD.
- Historia jest zapisywana dla wszystkich krzywych, także ukrytych, więc włączona krzywa pokazuje się od ostatniego restartu `[agent]`.
- W pauzie czas stoi, więc wykres nie dostaje punktów, a liczby nad wykresem pokazują wartości z ostatniej policzonej klatki `[agent]`. Dziś `current_frame` daje w pauzie zerowe ciepło, więc liczby policzone wprost z tej klatki pokazywałyby 0 W.
- Stan checkboxów krzywych to ustawienie widoku okna, tak jak tryb skali kolorów, więc nie zmienia się przy restarcie ani przy zmianie scenariusza `[agent]`.
- Krzywe stale równe zeru w danym scenariuszu, na przykład źródło w płytce do grzania, nie są wyszarzane. O ich widoczności decyduje tylko checkbox `[agent]`.

## Scenariusze: wejście, przebieg, oczekiwany stan po runie

Liczby to szacunki z modelu skupionego, czyli przy założeniu jednorodnej temperatury płytki, policzone z wartości startowych w `config/simulation.toml`.

1. Start aplikacji. Stan: płytka do grzania w pauzie, panel bilansu widoczny obok wykresu w czasie, zaznaczone tylko krzywe "dostarczona" i "oddana", wykres pusty.
2. Płytka do grzania, animacja leci, przycisk myszy przytrzymany na środku płytki. Dostarczona skacze do 20 W, czyli mocy nagrzewnicy z suwaka, i trzyma tę wartość, dopóki przycisk jest wciśnięty. Oddana rośnie powoli od 0. Po puszczeniu przycisku dostarczona spada do 0, a oddana zaczyna maleć. Gdy kursor stoi tak blisko krawędzi, że koło wystaje poza płytkę, dostarczona jest mniejsza niż 20 W.
3. Element z grzaniem, profil stały 5 W. Dostarczona wynosi 5 W od `t = 0`. Oddana rośnie od 0 i zbliża się do 5 W ze stałą czasową około 190 s: aluminiowa płytka 10 x 10 cm o grubości 1.6 mm ma pojemność cieplną około 39 J/K, a przewodność do otoczenia około 0.21 W/K. Po około 900 s czasu fizycznego krzywe różnią się o mniej niż 1%, a liczby nad wykresem pokazują prawie 5.00 W dla obu. Włączona krzywa `dE/dt` spada od 5 W do 0.
4. Element z grzaniem, profil cykliczny, wartości startowe. Dostarczona to prostokąt 5 W / 0 W zmieniający się co 60 s. Oddana to gładka krzywa, która rośnie i spada w rytm cyklu z opóźnieniem i nie dogania dostarczonej. `dE/dt` zmienia znak przy każdym przełączeniu źródła.
5. Stygnięcie, wartości startowe: płytka ze stali węglowej 20 x 10 cm, grubość 2 mm, start 200 C. Dostarczona wynosi 0. Oddana startuje od około 74 W, z czego około 72 W przez powierzchnie i około 2.2 W przez krawędzie, i maleje wykładniczo ze stałą czasową około 330 s. `dE/dt` jest lustrzanym odbiciem oddanej pod zerem.
6. Podział mocy oddanej. Po włączeniu krzywych powierzchni i krawędzi widać, że przy wartościach startowych krawędzie dają w każdym scenariuszu SI tylko 2-3% mocy oddanej, a resztę powierzchnie.
7. Zmiana materiału na żywo, na przykład stal na miedź w stygnięciu. Historia wykresu zostaje, a krzywe biegną dalej od bieżących wartości.
8. Restart przez zmianę scenariusza, siatki albo przycisk reset. Wykres bilansu czyści się razem z wykresem w czasie, a stan checkboxów krzywych zostaje.
9. Przełączenie na scenariusz akademicki. Panel pokazuje napis, że bilans dotyczy scenariuszy SI, a checkboxy krzywych są wyszarzone. Po powrocie do scenariusza SI checkboxy są odblokowane w poprzednim stanie.
10. Pauza. Wykres nie dostaje nowych punktów, a liczby nad wykresem pokazują ostatnią policzoną klatkę.
11. Odznaczenie checkboxa panelu bilansu. Panel znika jak każdy inny panel.

## Podważenie własnych założeń

- Czy wykres nie dubluje testów? Nie. Testy sprawdzają bilans automatycznie, a wykres pokazuje go człowiekowi. Bilans jest ten sam, odbiorca inny. Cel pierwotnego PRD to pokazać fizykę na żywo, z weryfikacją poprawności.
- Czy moc w klatce to wartość chwilowa czy średnia? Dziś `FrameResult` niesie ciepło za klatkę w J, a nie moc. Wartość chwilowa na końcu klatki daje czysty prostokąt przy profilu cyklicznym, ale wtedy odstęp między dostarczoną a oddaną nie równa się `dE/dt` policzonemu z różnicy energii. Średnia za klatkę, czyli ciepło z klatki podzielone przez czas jej kroków, domyka bilans dokładnie. Przy domyślnym tempie 0.5 s na klatkę wobec cyklu 60 s rozmycie przełączenia jest niewidoczne. To decyzja techniczna dla PRD, rekomenduję średnią.
- Czy `dE/dt` coś wnosi, skoro to różnica dwóch innych krzywych? Wnosi, jeśli liczyć je z różnicy energii płytki między klatkami. Wtedy jest niezależnym pomiarem i pokrywa się z odstępem między krzywymi tylko wtedy, gdy bilans się domyka, czyli pokazuje kryterium 6 na ekranie. Liczone jako dostarczona minus oddana byłoby tautologią.
- Czy krzywa krawędzi będzie w ogóle widoczna? Przy wartościach startowych krawędzie to 2-3% mocy oddanej, więc na wspólnej osi z powierzchniami to prawie płaska linia przy zerze. To poprawna fizyka i zarazem lekcja: cienka płytka oddaje ciepło głównie powierzchniami. Dokładną wartość pokazują liczby nad wykresem. Osobnej osi dla krawędzi nie proponowałem. Jeśli wykres okaże się nieczytelny, to temat na później.
- Czy moc oddana może być ujemna? Tak. Po podniesieniu temperatury otoczenia na żywo powyżej temperatury płytki płytka pobiera ciepło z powietrza. Wykres musi to pokazać pod zerem, a dokument objaśniający wytłumaczyć.
- Czy moc nagrzewnicy na wykresie może się różnić od suwaka? Tak. Przy krawędzi koło wystaje poza płytkę, a do płytki trafia tylko część mocy (`build_heater_power`). Wykres pokazuje moc, która trafia do płytki, a dokument to tłumaczy, zgodnie z decyzją użytkownika o treści sekcji.
- Czy rozbicie na źródło i nagrzewnicę ma sens w każdym scenariuszu? Obie krzywe są niezerowe tylko w elemencie z grzaniem z użytą nagrzewnicą. W stygnięciu obie są zerowe, a w płytce do grzania zerowe jest źródło. To użytkownik wiedział z opisu opcji i wybrał rozbicie mimo to.
- Czy w pauzie dopisywać zero? Nie. Czas stoi, a `current_frame` zwraca zerowe ciepło. Zero dopisane do historii dałoby fałszywy skok krzywych. `TimePlotPanel` już dziś pomija punkty, w których czas się nie zmienił.
- Czy klatka bez kroków psuje średnią? Gdy tempo jest mniejsze od kroku czasu, część klatek ma `steps = 0`, bo czas czeka w długu do następnej klatki. Taka klatka nie ma czasu, więc nie ma mocy średniej i trzeba ją pominąć, tak jak pomija ją wykres w czasie.
- Czy czwarty panel nie obniży FPS? Wykres liniowy z siedmioma krzywymi kosztuje mniej niż powierzchnia 3D, ale kryterium 13 pierwotnego PRD (co najmniej 30 klatek/s przy pełnym limicie siatki) trzeba zmierzyć ponownie z panelem bilansu narzędziem `tools/measure_frame_rate.py`.
- Czy podział strat kosztuje coś w solverze? Nie. `resolve_heat_loss_w` już liczy obie składowe w każdym kroku, wystarczy zwrócić je osobno.
- Czy pierwotny PRD trzeba poprawić? Jego wymaganie 22 mówi o trzech panelach. Ta inicjatywa ma własny PRD, który to wymaganie rozszerza, a pierwotny zostaje zapisem tamtej inicjatywy `[agent]`.
- Czy odpowiedź "w sposób konfigurowalny" oznaczała checkboxy? Nie wprost. Rozstrzygnięte osobnym pytaniem: checkboxy w panelu sterowania.
- Czy w tym wywiadzie podjąłem jakieś decyzje sam? Tak, drobne, oznaczone `[agent]`: checkboxy także dla krzywych bazowych, liczby tylko dla widocznych krzywych, historia ukrytych krzywych, zachowanie w pauzie, stan checkboxów przy restarcie, brak wyszarzania krzywych zerowych w danym scenariuszu i pozostawienie pierwotnego PRD bez zmian.

## Reguły domenowe albo jawne TODO

Reguły wynikające z pierwotnego PRD i decyzji:

- Bilans energii płytki: `dE/dt = P_zr + P_n - P_pow - P_kr`, gdzie `E = rho * c * d * całka(u dA)`, `P_zr` to moc źródła elementu, `P_n` moc nagrzewnicy trafiająca do płytki, `P_pow = całka(2h * (u - T_ot) dA)` i `P_kr = całka_po_brzegu(h * d * (u - T_ot) dl)`.
- W równowadze przy stałej mocy `dE/dt = 0`, czyli `P_zr + P_n = P_pow + P_kr`.
- W dyskretnym schemacie Crank-Nicolson domyka bilans, gdy ciepło dostarczone i oddane jest całkowane trapezem w czasie, tak jak robi to dziś `advance_frame`.

Jawne TODO dla PRD:

- Moc na wykresie jako średnia za klatkę, czyli ciepło z klatki przez czas jej kroków, z pominięciem klatek bez kroków. Uzasadnienie w sekcji Podważenie własnych założeń.
- `dE/dt` z różnicy energii płytki między klatkami, a nie jako dostarczona minus oddana.
- Nowe pola `FrameResult` albo osobny rekord bilansu: ciepło ze źródła, z nagrzewnicy, oddane przez powierzchnie i przez krawędzie. Do rozstrzygnięcia, co z istniejącymi `energy_supplied_j` i `energy_lost_j`, których używają testy bilansu: zostają jako sumy czy znikają.
- Funkcja domenowa, która zwraca ujście z podziałem na powierzchnie i krawędzie, i jej relacja do `resolve_heat_loss_w`, z której korzystają testy.
- Skąd panel bierze liczby w pauzie, skoro `current_frame` zwraca zerowe ciepło.
- Układ dolnego pasa: poziomy splitter wykres w czasie | bilans mocy, proporcje i zachowanie po ukryciu jednego z paneli. Czy połączyć osie czasu obu wykresów, żeby przybliżały się i przesuwały razem.
- Miejsce i etykiety checkboxów krzywych w panelu sterowania.
- Kolory i style krzywych, na przykład jeden odcień dla dostarczonej i jej składowych, drugi dla oddanej i jej składowych, osobny dla `dE/dt`, a składowe linią przerywaną.
- Testy: składowe sumują się do krzywych łącznych, `dE/dt` zgadza się z dostarczoną minus oddaną w tolerancji kryterium 6, scenariusz akademicki daje zera, pauza i klatki bez kroków nie dopisują punktów.
- Ponowny pomiar kryterium 13 z widocznym panelem bilansu.
- Dokładny zakres zmian w dokumentacji: nowa podsekcja w sekcji 3 `JAK_DZIALA_SYMULACJA.md`, poprawiona lista checkboxów paneli, opis okna po starcie i jego zrzut, `heat2d/MODULE.md` oraz pierwszy akapit `README.md`.

## Uwagi o danych, wydajności i bezpieczeństwie

- Dane żyją tylko w pamięci, jako historia od ostatniego restartu. Na dysk nic nie trafia poza istniejącym eksportem PNG.
- Obliczenia na krok praktycznie się nie zmieniają, bo podział strat jest już liczony. Koszt dochodzi w rysowaniu, stąd ponowny pomiar kryterium 13.
- Historia siedmiu krzywych rośnie liniowo z liczbą klatek, tak jak historia wykresu w czasie. Przy 60 klatkach/s godzina animacji to około 216 tys. punktów, czyli około 14 MB, a z podwajaniem pojemności bufora do około 28 MB. Wykres w czasie też nie ma limitu historii, więc to nie jest nowe ryzyko.
- Danych osobowych brak, aplikacja nie łączy się z siecią.
- Testy automatyczne pytest obejmują rekordy i fizykę bilansu, a GUI jest sprawdzane ręcznie, tak jak w pierwotnym projekcie.

## Otwarte pytania

Brak blokujących. Wszystkie pytania do użytkownika są rozstrzygnięte. Decyzje oznaczone `[agent]` użytkownik może zmienić przy akceptacji PRD, a sprawy techniczne stoją w sekcji Reguły domenowe albo jawne TODO jako zadania dla PRD.
