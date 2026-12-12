# Shape: Rozwiązanie równania ciepła w 2D

Stan dokumentu: 2026-12-10, wywiad zamknięty (otwarty ponownie i zamknięty po nowym wymaganiu o dokumencie objaśniającym)
Regulator: C:100

## Problem

Trzeba zaplanować zakres i sposób wykonania projektu z fizyki pod tytułem "Rozwiązanie równania ciepła w 2D" (źródło: `SEED.md`). Rozwiązujemy nieustalone równanie ciepła `u_t = alpha * (u_xx + u_yy)`, czyli ewolucję temperatury w czasie (źródło: użytkownik, 2026-12-10).

## Odbiorca i wyzwalacz

- Prowadzący nie postawił formalnych wymagań: brak narzuconego terminu, formy oddania, języka, narzędzi i kryteriów oceny (źródło: użytkownik, 2026-12-10). Decyzje o formie, zakresie i technologii należą do użytkownika.
- Produkt końcowy to wyłącznie kod z symulacją (źródło: użytkownik, 2026-12-10). Odbiorcą efektu jest człowiek, który ogląda symulację na żywo i steruje nią klikaniem.
- Wyzwalacz: uruchomienie aplikacji, a potem każde kliknięcie albo przestawienie opcji w trakcie animacji (źródło: użytkownik, 2026-12-10).
- Projekt robi jedna osoba (źródło: użytkownik, 2026-12-10).

## Stan obecny

Ustalenia z repozytorium na 2026-12-10:

- Repo ma jeden commit (`c489a4c first commit`), śledzony jest tylko `.gitignore` (źródło: `git ls-files`). Nie ma kodu, `README.md`, `pyproject.toml` ani katalogu `plans/` sprzed tej inicjatywy.
- `.gitignore` w commicie wyklucza `/.claude/skills/` i `/docs/standards/`. W kopii roboczej, zmienionej w trakcie tego wywiadu i jeszcze niezacommitowanej, wyklucza `/.claude`, `/docs`, `/venv` i `/plans` (źródło: `git diff .gitignore`, 2026-12-10). Standardy, skille i artefakty planu, w tym ten plik, leżą więc tylko lokalnie. Środowisko wirtualne ma katalog `venv/` w korzeniu repo.
- Standardy zakładają stos Python + ruff + mypy + pytest + bandit + pip-audit + prettier, konfigurację w `pyproject.toml` i cele `make` (źródło: `standard_code_quality.md`, `standard_tests.md`, `standard_security.md`, `standard_formatting.md`).
- Standardy pochodzą z innego projektu (script-manager, źródło: linia `Status:` w `standard_agentic_workflow.md`) i odwołują się do plików, których tu nie ma: `docs/standards/README.md`, `naming_registry.md`, `standard_database.md`, `standard_logging.md`, `config/logging.py`, `tools/quality_gate/README.md`. `standard_module.md` opisuje moduł z warstwami `helpers_db` i `helpers_sink`, typowy dla aplikacji z bazą danych.
- `CLAUDE.md` wymaga, żeby większa implementacja była zgodna ze wszystkimi standardami z `docs/standards/`, i wskazuje dumpy bazy w `docs/database` - ten katalog nie istnieje.
- Maszyna użytkownika (sprawdzone 2026-12-10, `--version` w Git Bash): Python 3.13.14, GNU Make 4.4.1, node v24.18.0, npm 12.2.0, uv 0.12.7, git 2.54.0. Brak conda, launchera `py` i `ffmpeg`. W globalnym Pythonie nie ma numpy, scipy, matplotlib, pytest, ruff ani mypy.

## Przyczyna źródłowa i historia łatek

nie dotyczy: nowa funkcjonalność

## Najmniejszy sensowny zakres

- Kod w Pythonie symulujący nieustalone równanie ciepła w 2D (źródło: użytkownik, 2026-12-10). Python wynika z wyboru lekkiej wersji standardów, która opiera się na ruff i pytest, i potwierdza go wybór PySide6 + pyqtgraph.
- Repo służy tylko temu projektowi: kod i konfiguracja leżą w korzeniu repo, bez podkatalogu projektu (źródło: użytkownik, 2026-12-10).
- Standardy w wersji lekkiej (źródło: użytkownik, 2026-12-10): formatowanie i znaki zakazane (`standard_formatting.md`), docstringi, nazewnictwo (`standard_naming.md`), ruff, pytest (`standard_tests.md`), uproszczona struktura modułu z `standard_module.md` bez warstw `helpers_db` i `helpers_sink`.
- Do wersji lekkiej dochodzą mypy, prettier dla markdown i cele `make` (źródło: użytkownik, 2026-12-10). Według `standard_formatting.md` prettier niesie ze sobą `.prettierrc`, `package.json` z przypiętą wersją i `.gitattributes` z końcami linii LF.
- Środowisko: `venv` + `pip`, zależności i konfiguracja narzędzi w `pyproject.toml`, bez pliku lock (źródło: użytkownik, 2026-12-10).
- Zależności wynikające z decyzji: NumPy, SciPy (macierze rzadkie), PySide6, pyqtgraph, PyOpenGL do powierzchni 3D w pyqtgraph (do potwierdzenia w PRD), `tomllib` z biblioteki standardowej. Narzędzia deweloperskie: pytest, ruff, mypy, prettier przez npm.
- Interaktywna aplikacja: wszystkie opcje są klikalne i przełączalne na bieżąco podczas animacji, a nie tylko przy uruchomieniu (źródło: użytkownik, 2026-12-10, dosłownie: "te wszystkie opcje mają być klikalne i przełączalne na bieżąco podczas animacji, a nie tylko przy uruchomieniu").
- Cztery scenariusze przełączane na bieżąco: akademicki, stygnięcie płytki, element z grzaniem i płytka do grzania (źródło: użytkownik, 2026-12-10, czwarty dopisany w fazie A `plan-prd`).
- Harmonogram bez dat: wystarczy kolejność kroków w `PLAN.md` (źródło: użytkownik, 2026-12-10).
- Dokumentacja: `README.md` z instrukcją uruchomienia i `MODULE_ALGORITHM.md` z wyprowadzeniem, dyskretyzacją i warunkiem stabilności (źródło: użytkownik, 2026-12-10).
- Dokument objaśniający, bardzo zrozumiały i czytelny dla człowieka, z którego użytkownik zrozumie, co w ogóle dzieje się w symulacji (źródło: użytkownik, 2026-12-10, dosłownie: "trzeba też zrobić dokument, w wersji bardzo zrozumiałej i human readable, z którego będę rozumiał co się w ogóle w symulacji dzieje").
  - Plik markdown `JAK_DZIALA_SYMULACJA.md` w korzeniu repo, wersjonowany, wzory w składni `$...$` renderowanej przez GitHub i VS Code (źródło: użytkownik, 2026-12-10).
  - Osobny dokument obok technicznego `MODULE_ALGORITHM.md`, który zostaje zgodny ze standardem. Dokument objaśniający nie powtarza wyprowadzeń, tylko je tłumaczy i odsyła po szczegóły (źródło: użytkownik, 2026-12-10).
  - Treść (źródło: użytkownik, 2026-12-10): intuicja fizyczna na przykładach z życia (przewodzenie, skąd równanie, `alpha`, konwekcja, model cienkiej płytki), znaczenie każdej opcji i suwaka i czego spodziewać się po zmianie, czytanie mapy ciepła, powierzchni 3D, wykresu punktów kontrolnych i wykresu błędu, metoda numeryczna po ludzku (siatka, kroki czasu, Crank-Nicolson, restart przy zmianie siatki, skąd bierze się błąd).
  - Każdy wzór rozpisany słowami symbol po symbolu, do tego zrzuty PNG z aplikacji (źródło: użytkownik, 2026-12-10). Zrzuty do dokumentu leżą w wersjonowanym katalogu `img/` w korzeniu repo, skopiowane z `output/` pod opisowymi nazwami.

## Poza zakresem

- Raport pisemny do oddania, prezentacja i notebook Jupyter - użytkownik wybrał jako produkt kod (2026-12-10). Dokument objaśniający symulację wszedł później jako osobne wymaganie i nie jest raportem do oddania.
- Osobne rozwiązywanie stanu ustalonego (równanie Laplace'a albo Poissona) - użytkownik wybrał wariant nieustalony zamiast obu (2026-12-10).
- Scenariusz z dwoma materiałami i niejednorodne `alpha(x, y)` - użytkownik nie wybrał go do zestawu (2026-12-10).
- Ze standardów: konfiguracja zmiennych środowiskowych (`standard_config.md`), logowanie, skany bezpieczeństwa bandit i pip-audit (`standard_security.md`), warstwy `helpers_db` i `helpers_sink` - część wersji lekkiej wybranej przez użytkownika (2026-12-10).
- Wersjonowanie `docs/standards/` i `.claude/skills/` - zostają lokalnie, w `.gitignore` (źródło: użytkownik, 2026-12-10).
- Punkty kontrolne klikane na mapie - użytkownik nie wybrał ich do sterowania na żywo (2026-12-10).
- Przycisk krok po kroku - użytkownik nie wybrał go do sterowania odtwarzaniem (2026-12-10).

## Wymagania funkcjonalne

- Scenariusze, w brzmieniu opisów zaakceptowanych przez użytkownika (2026-12-10):
  - akademicki: kwadrat, stała temperatura na brzegach, znane rozwiązanie analityczne, służy głównie do sprawdzania poprawności solvera,
  - stygnięcie płytki: nagrzana metalowa płytka w SI oddaje ciepło do otoczenia (konwekcja, warunek Robina),
  - element z grzaniem: lokalne źródło ciepła, na przykład procesor, w płytce z chłodzeniem, z członem źródłowym `f(x, y, t)`,
  - płytka do grzania: goła płytka bez źródła i bez nagrzania na starcie, którą grzeje się nagrzewnicą i patrzy, jak się zachowuje (źródło: użytkownik, 2026-12-10, dopisany w fazie A `plan-prd`, dosłownie: "dodaj jeszcze goły scenariusz płytki, którą sobie można grzać po prostu nagrzewnicą i patrzeć jak się zachowuje").
- Fizyka, którą solver musi obsłużyć, wynika z zestawu scenariuszy: warunek Dirichleta, warunek Robina, człon źródłowy. Materiał jest jednorodny w ramach scenariusza, bo scenariusz z dwoma materiałami odpadł.
- Wizualizacje (źródło: użytkownik, 2026-12-10): mapa ciepła, animacja ewolucji, temperatura w punktach kontrolnych w funkcji czasu, powierzchnia 3D. Przy aplikacji na żywo animacją jest samo okno.
- Scenariusz akademicki (źródło: użytkownik, 2026-12-10): postać bezwymiarowa, kwadrat `[0, 1] x [0, 1]`, `alpha = 1`, brzegi `u = 0`, start `u0 = sin(pi * x) * sin(pi * y)`. Wzorcem jest rozwiązanie dokładne `u = exp(-2 * pi^2 * alpha * t) * sin(pi * x) * sin(pi * y)`.
- Scenariusze stygnięcie i element z grzaniem (źródło: użytkownik, 2026-12-10): płytka prostokątna, model cienkiej płytki. Ciepło ucieka krawędziami (warunek Robina) i powierzchniami górną i dolną (człon ujścia `-(2 * h / (rho * c * d)) * (u - u_otoczenia)` w równaniu).
- Stygnięcie: materiał płytki wybierany z tabeli stałych materiałowych i przełączany na bieżąco (źródło: użytkownik, 2026-12-10).
- Element z grzaniem: profil mocy źródła, stały albo cykliczny włącz/wyłącz, przełączany na bieżąco (źródło: użytkownik, 2026-12-10).
- Stygnięcie, wartości startowe (źródło: użytkownik, 2026-12-10): płytka nagrzana jednorodnie, 20 x 10 cm, grubość 2 mm, start 200 C, otoczenie 20 C, `h = 10` W/(m^2 K), czyli spokojne powietrze.
- Płytka do grzania, wartości startowe (źródło: użytkownik, 2026-12-10): 20 x 20 cm, grubość 2 mm, aluminium, start i otoczenie 20 C, chłodzenie jak w pozostałych scenariuszach SI (krawędzie i powierzchnie), `h = 10` W/(m^2 K). Kontrolki źródła elementu (moc, profil, rozmiar i położenie, czasy cyklu) są tu wyszarzone, bo scenariusz nie ma źródła.
- Płytka do grzania i nagrzewnica (źródło: użytkownik, 2026-12-10): wejście do scenariusza samo włącza tryb nagrzewnicy, a wyjście do innego scenariusza samo go wyłącza. Tryb da się wyłączyć ręcznie.
- Materiały domyślne (źródło: użytkownik, 2026-12-10): stygnięcie - stal węglowa, element z grzaniem - aluminium, płytka do grzania - aluminium.
- Element z grzaniem, wartości startowe (źródło: użytkownik, 2026-12-10): płytka 10 x 10 cm, grubość 1.6 mm, źródło 2 x 2 cm w środku, moc 5 W, cykl 60 s włączone i 60 s wyłączone, start i otoczenie 20 C, `h = 10` W/(m^2 K).
- Przewodność cieplna stała, równanie liniowe (źródło: użytkownik, 2026-12-10).
- Metoda: Crank-Nicolson na prostokątnej siatce różnic skończonych, układ równań na macierzy rzadkiej (źródło: użytkownik, 2026-12-10).
- GUI: desktopowa aplikacja PySide6 (Qt) z rysowaniem przez pyqtgraph (źródło: użytkownik, 2026-12-10).
- Sterowanie na żywo w trakcie animacji (źródło: użytkownik, 2026-12-10): scenariusz, materiał, profil źródła, parametry fizyczne suwakami (moc źródła, `h`, temperatura otoczenia, temperatura początkowa), rozdzielczość siatki, krok czasu `dt`.
- Odtwarzanie (źródło: użytkownik, 2026-12-10): start i pauza, reset do warunku początkowego bieżącego scenariusza, tempo animacji, czyli czas fizyczny na klatkę.
- Układ (źródło: użytkownik, 2026-12-10): mapa ciepła, powierzchnia 3D i wykres temperatury w punktach kontrolnych w jednym oknie, każdy panel włączany i wyłączany checkboxem.
- Przełączenie w trakcie animacji (źródło: użytkownik, 2026-12-10): zmiana scenariusza albo rozdzielczości siatki startuje symulację od warunku początkowego. Materiał, parametry fizyczne, profil źródła i `dt` działają od razu na bieżącym polu temperatury. Pola nie przenosi się interpolacją między siatkami.
- Na żywo zmieniane są też wymiary płytki, grubość, rozmiar i położenie źródła oraz czasy cyklu włącz/wyłącz (źródło: użytkownik, 2026-12-10). Grubość i czasy cyklu działają od razu na bieżącym polu. Zmiana wymiarów płytki albo rozmiaru i położenia źródła zmienia obszar, więc restartuje symulację, tak jak zmiana siatki.
- Po uruchomieniu aktywny jest scenariusz płytka do grzania, więc nagrzewnica jest włączona, a animacja startuje w pauzie (źródło: użytkownik, 2026-12-10, zmiana wcześniejszej decyzji o stygnięciu po dodaniu płytki do grzania).
- Błędny albo brakujący `config/simulation.toml`: komunikat wskazujący błędne pole i wartość, aplikacja się nie uruchamia, bez wartości zapasowych w kodzie (źródło: użytkownik, 2026-12-10).
- Suwak temperatury początkowej ustawia wartość na następny start, bieżąca animacja leci dalej (źródło: użytkownik, 2026-12-10).
- Punkty kontrolne (źródło: użytkownik, 2026-12-10): 3-4 stałe punkty na scenariusz, w brzmieniu zaakceptowanego opisu: środek, środek krawędzi, róg, a w elemencie z grzaniem także środek źródła. Płytka do grzania ma te same trzy punkty co stygnięcie.
- Błąd na żywo w scenariuszu akademickim (źródło: użytkownik, 2026-12-10): bieżący błąd maksymalny i średniokwadratowy względem rozwiązania dokładnego jako liczby oraz wykres błędu w czasie w miejscu wykresu punktów kontrolnych.
- Limit siatki (źródło: użytkownik, 2026-12-10): przełącznik w GUI "200 x 200 / pełny", działający na żywo. Domyślnie 200 x 200, żeby aplikacja nie zamuliła się na słabszym sprzęcie. Pełny limit wyznacza pomiar w PRD.
- Scenariusz akademicki w GUI (źródło: użytkownik, 2026-12-10): działają siatka, `dt`, tempo i start, pauza, reset. Kontrolki fizyczne są wyszarzone.
- Tabela materiałów (źródło: użytkownik, 2026-12-10): stal węglowa, stal nierdzewna, aluminium, miedź i laminat FR4 jako izolator. Scenariusze stygnięcie i element z grzaniem biorą materiał z tej samej tabeli.
- Wartości startowe opcji i tabela materiałów w pliku TOML czytanym wbudowanym `tomllib` (źródło: użytkownik, 2026-12-10). To świadome odstępstwo od `standard_config.md` i `standard_naming.md`, które przewidują na stałe polityki modułu plik `*_config.py` - użytkownik wybrał TOML mimo rekomendacji standardu.
- Plik `config/simulation.toml` zawiera tabelę materiałów i wartości startowe scenariuszy. Zakresy suwaków zostają w kodzie, bo zależą od wydajności, a nie od fizyki (źródło: użytkownik, 2026-12-10).
- Źródło prawdy dla stałych materiałowych (źródło: użytkownik, 2026-12-10): metale z podręcznika Incropera, "Fundamentals of Heat and Mass Transfer", wartości dla 300 K. FR4 z typowych wartości literaturowych dla przewodności w płaszczyźnie płytki, z adnotacją o rozrzucie, zamiast jednej karty katalogowej (źródło: użytkownik, 2026-12-10, zmiana wcześniejszej decyzji o karcie producenta). W TOML przy każdym materiale stoi jego źródło.
- Eksport: przycisk zapisuje bieżący widok do PNG w katalogu `output/` w repo, ignorowanym przez git. Nazwa pliku zawiera datę, godzinę i scenariusz. Nic nie trafia poza repo (źródło: użytkownik, 2026-12-10). Bez GIF, MP4 i zapisu surowego pola.
- Skala kolorów mapy ciepła i wysokości w 3D (źródło: użytkownik, 2026-12-10, dopytane w fazie A `plan-prd`): przełącznik na żywo, domyślnie stała. Skala stała zaczyna się od temperatury otoczenia i rozszerza się w górę, gdy pojawi się wyższa temperatura, ale nigdy się nie zawęża. Skala automatyczna dopasowuje się do bieżącej klatki.
- Tryb nagrzewnicy (źródło: użytkownik, 2026-12-10, dopisany w fazie A `plan-prd`, dosłownie: "w sterowaniu na żywo chcę mieć tryb nagrzewnicy, którą nagrzać można fragment materiału. Można regulować moc i obszar nagrzewania, nagrzewa się poprzez trzymanie przycisku myszy na danym obszarze, podświetlone jest jaki obszar to będzie"):
  - włączany przełącznikiem trybu, dostępny tylko w scenariuszach SI: stygnięcie, element z grzaniem i płytka do grzania. W akademickim jest wyszarzony, żeby porównanie z rozwiązaniem dokładnym zostało czyste,
  - grzanie przez przytrzymanie przycisku myszy na mapie ciepła 2D, w panelu 3D mysz dalej obraca widok,
  - przy włączonym trybie koło pod kursorem jest podświetlone, zanim cokolwiek się nagrzeje,
  - obszar to koło o regulowanym promieniu, moc rozłożona gaussowsko, przycięta do koła, a suma mocy w kole równa się mocy ustawionej suwakiem,
  - przy przeciąganiu z wciśniętym przyciskiem obszar idzie za kursorem, jak prowadzony palnik,
  - w pauzie nagrzewnica nie grzeje, bo czas symulacji stoi. Podświetlenie działa dalej,
  - moc i promień nagrzewnicy regulowane na żywo, ich zmiana nie restartuje symulacji.
- Ostrzeżenie o temperaturze granicznej (źródło: użytkownik, 2026-12-10, dopytane w fazie A `plan-prd`): gdy najwyższa temperatura płytki przekroczy temperaturę graniczną materiału, aplikacja pokazuje ostrzeżenie, a symulacja liczy dalej. Ostrzeżenie znika, gdy najwyższa temperatura spadnie poniżej limitu (źródło: użytkownik, 2026-12-10). Temperatura graniczna (topnienie metalu, temperatura zeszklenia FR4) stoi w tabeli materiałów ze źródłem. Ostrzeżenie dotyczy każdej przyczyny przegrzania, nie tylko nagrzewnicy.
- Aplikacja pokazuje bieżący czas symulacji z jednostką: czas fizyczny w scenariuszach SI, czas bezwymiarowy w akademickim (źródło: użytkownik, 2026-12-10, dopytane w fazie A `plan-prd`).
- Weryfikacja (źródło: użytkownik, 2026-12-10): bieżący błąd względem rozwiązania dokładnego widoczny na żywo w scenariuszu akademickim, rząd zbieżności (oczekiwany drugi), bilans energii płytki w scenariuszach stygnięcie i element z grzaniem, bilans mocy w stanie równowagi elementu ze stałą mocą.

## Scenariusze: wejście, przebieg, oczekiwany stan po runie

1. Start aplikacji. Wejście: poprawny `config/simulation.toml`. Przebieg: wczytanie i walidacja TOML, otwarcie okna. Stan po starcie: aktywny scenariusz płytka do grzania z wartościami startowymi z TOML, nagrzewnica włączona, przełącznik limitu siatki na 200 x 200, animacja w pauzie, na mapie jednorodna aluminiowa płytka 20 C, nic nie zapisane na dysku.
2. Start z błędną konfiguracją. Wejście: brak `config/simulation.toml` albo plik z błędnym polem, na przykład ujemną przewodnością. Przebieg: walidacja przy wczytaniu. Stan po starcie: komunikat wskazujący pole i wartość, okno symulacji się nie otwiera, nic nie zapisane na dysku.
3. Zmiana materiału w trakcie stygnięcia. Wejście: animacja leci na stali, użytkownik przełącza na miedź. Przebieg: nowe stałe materiałowe, ponowne przygotowanie układu równań. Stan: animacja leci dalej z bieżącego pola, czas symulacji się nie zeruje, temperatura wyrównuje się wyraźnie szybciej. Tak samo działają parametry fizyczne, grubość, profil źródła, czasy cyklu i `dt`.
4. Zmiana scenariusza, rozdzielczości siatki, wymiarów płytki albo rozmiaru i położenia źródła. Przebieg: start od warunku początkowego, czas symulacji wraca do zera, wykres punktów kontrolnych zaczyna się od nowa. Stan odtwarzania zostaje zachowany: jeśli animacja leciała, leci dalej, a jeśli była pauza, zostaje pauza (źródło: użytkownik, 2026-12-10). Przycisk reset działa tak samo.
5. Scenariusz akademicki. Wejście: przełączenie na scenariusz akademicki. Przebieg: Crank-Nicolson w postaci bezwymiarowej na kwadracie. Stan: amplituda pola maleje jak `exp(-2 * pi^2 * t)`, liczby i wykres błędu względem rozwiązania dokładnego są widoczne, kontrolki fizyczne wyszarzone.
6. Element z grzaniem przy stałej mocy. Wejście: profil stały, 5 W. Stan po długim czasie: równowaga, w której moc źródła równa się mocy oddanej do otoczenia. Przy profilu cyklicznym źródło włącza się i wyłącza co 60 s, a temperatura w środku źródła rośnie i spada w rytm cyklu.
7. Przełącznik limitu siatki. Wejście: przełączenie z 200 x 200 na pełny. Stan: suwak rozdzielczości odblokowany do limitu z pomiaru, bieżąca symulacja bez zmian. Powrót na 200 x 200 przy siatce większej niż 200 x 200 zmniejsza siatkę, czyli zgodnie z regułą zmiany siatki restartuje symulację.
8. Eksport PNG. Wejście: kliknięcie przycisku eksportu. Stan: plik PNG z bieżącym widokiem w `output/`, w nazwie data, godzina i scenariusz, symulacja leci dalej bez przerwy. Jeśli katalogu `output/` nie ma, aplikacja zakłada go przy pierwszym zapisie (źródło: użytkownik, 2026-12-10).

## Podważenie własnych założeń

- Czy seed opisuje zły wynik istniejącego kodu? Nie - w repo nie ma kodu (`git ls-files`), więc to nowa funkcjonalność i historia łatek nie dotyczy.
- Czy "projekt z fizyki" to w ogóle projekt programistyczny? Seed tego nie mówił. Rozstrzygnięte: produktem jest kod z symulacją.
- Czy "równanie ciepła" oznacza przypadek nieustalony czy ustalony? Rozstrzygnięte: nieustalony.
- Czy standardy z `docs/standards/` pasują do projektu studenckiego z fizyki? Zachodziły sygnały 1 i 4 z `plan-shape`. Rozstrzygnięte: wersja lekka.
- Czy repo służy tylko temu projektowi? Rozstrzygnięte: tak.
- Czy wybór samego kodu oznacza, że fizyka i metoda nie będą nigdzie opisane? Rozstrzygnięte: `README.md` i `MODULE_ALGORITHM.md`.
- Czy "wersja lekka" standardów była jednoznaczna? Nie była - mypy, prettier i Makefile rozstrzygnięte osobnym pytaniem: wchodzą.
- Czy "kilka scenariuszy" to tylko kilka zestawów liczb? Nie - scenariusze różnią się rodzajem warunków brzegowych i obecnością źródła, więc lista scenariuszy wyznacza minimalny zakres fizyki solvera. Pytania o geometrię, warunki i parametry padają dla każdego scenariusza osobno.
- Czy mypy, prettier i Makefile da się uruchomić na tej maszynie? Tak - make, node i npm są zainstalowane (sekcja Stan obecny).
- Czy symulacja oznacza wyłącznie metodę numeryczną? Tak, ale rozwiązanie analityczne nadal wchodzi do kodu jako wzorzec do weryfikacji w scenariuszu akademickim.
- Czy opcje miały być wybierane przy uruchomieniu? Nie - "wybierane przy uruchomieniu" i "do wyboru w konfiguracji" to moje sformułowania z opisów opcji. Użytkownik poprawił: wszystko ma być przełączalne na żywo podczas animacji. Z produktu "skrypt z parametrami" robi się interaktywna aplikacja, co otwiera pytania o technologię GUI, zakres sterowania i znaczenie przełączenia.
- Co znaczy przełączenie opcji w trakcie animacji? Zmiana scenariusza naturalnie startuje od nowa, ale zmiana materiału albo mocy źródła może albo zresetować symulację, albo kontynuować z bieżącego pola temperatury jako eksperyment "co jeśli". To różne zachowania. Rozstrzygnięte osobnym pytaniem: restartują scenariusz, siatka i geometria obszaru, reszta działa na bieżącym polu.
- Czy Crank-Nicolson dobrze znosi zmiany na żywo? Zmiana `alpha`, `h`, kroku czasu albo siatki zmienia macierz układu i wymaga ponownej faktoryzacji przy każdej zmianie. Zmiana mocy źródła zmienia tylko prawą stronę i jest tania. Koszt faktoryzacji rośnie z rozmiarem siatki, więc rozmiar siatki to teraz także sprawa płynności interfejsu, a nie tylko czasu obliczeń.
- Czy fizyczny czas da się oglądać w czasie rzeczywistym? Nie wprost - stygnięcie stalowej płytki trwa w rzeczywistości minuty albo godziny, a w scenariuszu bezwymiarowym czas nie ma jednostki. Potrzebne jest tempo animacji, czyli ile czasu fizycznego przypada na klatkę. Rozstrzygnięte: suwak tempa w skali logarytmicznej.
- Czy mocny procesor wystarczy, żeby podnieść limit siatki? Częściowo. Wydajność jednego wątku i duży cache 9950X3D pomagają, ale solver rzadki SciPy jest jednowątkowy, a każda zmiana parametru wymaga ponownego przygotowania układu. Przy dużej siatce Crank-Nicolson zostaje, ale bezpośrednie LU może trzeba będzie zamienić na metodę iteracyjną, na przykład gradienty sprzężone startujące z poprzedniego kroku. To wybór sposobu rozwiązywania układu, nie metody czasowej, i należy do PRD. Powierzchnia 3D przy milionie węzłów obciąża też rysowanie, choć RTX 5080 daje tu zapas.
- Czy izolator mieści się w modelu cienkiej płytki? Model zakłada temperaturę stałą w grubości płytki, co wymaga małej liczby Biota `h * d / k`. Dla izolatora o `k` rzędu 0.2 W/(m K), grubości 2 mm i `h = 10` wychodzi około 0.1, czyli na granicy. Dla FR4 liczba Biota w poprzek płytki zależy od przewodności w poprzek, a nie w płaszczyźnie. Trzeba to sprawdzić w PRD dla całego zakresu suwaków `h` i grubości.
- Czy jeden suwak tempa obsłuży wszystkie materiały? Dyfuzyjność izolatora jest rzędu 1e-7 m^2/s, a miedzi 1e-4, czyli tysiąc razy więcej. Czas wyrównania na 10 cm to dla izolatora rzędu doby, a dla miedzi minuty, więc zakres tempa musi obejmować kilka rzędów wielkości.
- Czy duży `dt` w Cranku-Nicolsonie jest bezpieczny? Metoda jest stabilna bez względu na `dt`, ale przy `dt` dużym wobec `dx^2 / alpha` daje niefizyczne oscylacje przy ostrych zmianach, na przykład przy włączeniu źródła. Zakres suwaka `dt` trzeba dobrać w PRD.
- Czy "k około 0.3" dla FR4 to dobra wartość do modelu 2D? Nie do końca - FR4 jest anizotropowy. Około 0.3 W/(m K) to przewodność w poprzek płytki, a w płaszczyźnie jest wyraźnie większa. Model 2D liczy dyfuzję w płaszczyźnie, więc potrzebna jest wartość w płaszczyźnie. Rozstrzygnięte: typowe wartości literaturowe w płaszczyźnie, z adnotacją o rozrzucie.
- Czy wszystkie parametry zestawów domyślnych da się zmieniać suwakami? W pytaniu o zestawy napisałem, że tak, ale to było nieprecyzyjne, bo lista sterowania na żywo obejmowała wtedy tylko moc źródła, `h` i temperatury. Rozstrzygnięte osobnym pytaniem: wszystko na żywo.
- Czy plik TOML zmienia coś w ryzyku? Tak - to nowy format trwale zapisywanego pliku, który użytkownik może edytować ręcznie. Struktura pliku i walidacja przy wczytaniu wchodzą do PRD.
- Czy "animacja" to nadal osobna wizualizacja? Nie - przy aplikacji na żywo animacją jest samo okno. Rozstrzygnięte: eksport tylko bieżącego widoku do PNG.
- Czy model "płytka oddaje ciepło przez brzegi" jest fizycznie sensowny? Dla cienkiej płytki w powietrzu większość ciepła ucieka przez powierzchnie górną i dolną, nie przez krawędzie. Model 2D z samym warunkiem Robina na krawędziach stygnie nierealistycznie wolno. Rzetelny model cienkiej płytki dodaje do równania człon ujścia `-(2 * h / (rho * c * d)) * (u - u_otoczenia)`. Opis scenariusza zaakceptowany przez użytkownika mówił "przez brzegi", ale ten opis napisałem ja. Rozstrzygnięte osobnym pytaniem: krawędzie i powierzchnie.
- Czy liczba 30 klatek/s to wymaganie użytkownika? To liczba z mojego opisu opcji, którą użytkownik zaakceptował. Pełny limit siatki zależy więc od progu, który zaproponowałem ja.
- Czy w tym wywiadzie podjąłem jakąś decyzję sam? Nie - przy C:100 każda decyzja z więcej niż jednym wariantem poszła do użytkownika, dlatego w dokumencie nie ma znaczników `[agent, C:100]`. Wnioski wyprowadzone z odpowiedzi, na przykład Python albo lista zależności, mają przy sobie powód.
- Czy dokument objaśniający to po prostu `MODULE_ALGORITHM.md`? Nie - `standard_documentation.md` rozdz. 2 daje temu plikowi sztywną strukturę pod moduły przetwarzające dane (między innymi sekcje "Reconcile i deduplikacja" oraz "Diagnostyka i summary") i opisuje go z punktu widzenia procesu i danych, a nie intuicji fizycznej. Relacja obu dokumentów to osobne pytanie.
- Czy dokument można położyć w `docs/`? Technicznie tak, ale kopia robocza `.gitignore` ignoruje dziś całe `/docs`, więc dokument nie byłby wersjonowany.
- Czy bilans energii obejmuje nagrzewnicę? Musi - inaczej każde użycie nagrzewnicy psułoby bilans. Moc nagrzewnicy wchodzi do bilansu tak samo jak moc źródła elementu.
- Ile czasu fizycznego grzeje przytrzymanie przycisku przez sekundę? Tyle, ile wynika z tempa animacji. Przy tempie 60 s fizycznych na sekundę ekranu sekunda trzymania to minuta grzania. Dokument objaśniający musi to wytłumaczyć.
- Czy ostrzeżenie pojawi się bez nagrzewnicy? Tak - stygnięcie startuje z 200 C, a FR4 zeszkla się w okolicach 130-140 C, więc po przełączeniu stygnięcia na FR4 ostrzeżenie pojawi się od razu. To poprawne zachowanie.
- Czy profil gaussowski ma jednoznaczny "promień"? Nie sam z siebie - rozkład Gaussa nie ma brzegu. Rozstrzygnięte: koło wyznacza obszar grzania, a rozkład jest do niego przycięty. Szerokość rozkładu względem promienia wybiera `PLAN.md` do akceptacji użytkownika.
- Czy nagrzewnica jest włączona od razu po starcie? Tak - start aplikacji to wejście do płytki do grzania, a wejście do tego scenariusza włącza tryb nagrzewnicy. To wniosek z dwóch decyzji użytkownika, nie osobna decyzja.
- Czy skala stała działa na płytce do grzania? Na starcie cała płytka ma temperaturę otoczenia, więc skala od temperatury otoczenia w górę ma zerową rozpiętość. Minimalną rozpiętość skali stałej proponuje `PLAN.md` do akceptacji użytkownika.
- Czy wzorzec analityczny sam nie wnosi błędu? Przy wariancie `sin * sin` nie - to rozwiązanie dokładne, a nie obcięty szereg, więc cały zmierzony błąd pochodzi z solvera.

## Reguły domenowe albo jawne TODO

Reguły wynikające z decyzji:

- Scenariusz akademicki: `u_t = u_xx + u_yy` na `[0, 1] x [0, 1]`, `u = 0` na brzegu, `u0 = sin(pi * x) * sin(pi * y)`, rozwiązanie dokładne `u = exp(-2 * pi^2 * t) * sin(pi * x) * sin(pi * y)`.
- Scenariusze SI, model cienkiej płytki o grubości `d`: `rho * c * u_t = k * (u_xx + u_yy) - (2 * h / d) * (u - u_ot) + q`, gdzie `q = P / (A_src * d)` w obszarze źródła o polu `A_src` i mocy `P`, a poza nim `q = 0`. Na krawędziach warunek Robina `-k * du/dn = h * (u - u_ot)`.
- Nagrzewnica: dodatkowy człon `q_n = P_n * g(r) / d` w kole o promieniu `R` wokół kursora, gdzie `g` to przycięty rozkład Gaussa znormalizowany tak, że `całka(g dA) = 1` po kole. Poza kołem `q_n = 0`.
- Energia płytki `E = rho * c * d * całka(u dA)`. Bilans, gdzie `P` to suma mocy źródła elementu i nagrzewnicy: `dE/dt = P - całka(2 * h * (u - u_ot) dA) - całka_po_brzegu(h * d * (u - u_ot) dl)`. W równowadze przy stałej mocy `dE/dt = 0`, czyli moc źródła równa się mocy oddanej.
- Crank-Nicolson daje drugi rząd zbieżności w przestrzeni i w czasie. Test rzędu zagęszcza siatkę i `dt` w scenariuszu akademickim.
- Błąd w scenariuszu akademickim: maksymalny i średniokwadratowy po węzłach siatki.

Jawne TODO dla PRD:

- Wartości metali z podręcznika Incropera dla 300 K. Typowe wartości FR4 z literatury: przewodność w płaszczyźnie, gęstość, ciepło właściwe, z rozrzutem i cytowaniem.
- Sprawdzenie liczby Biota `h * d / k_poprzek` dla FR4 w całym zakresie suwaków `h` i grubości.
- Pomiar wydajności na sprzęcie użytkownika: czas kroku, czas przygotowania układu po zmianie parametru, liczba klatek na sekundę z panelem 3D. Z pomiaru wychodzą pełny limit siatki przy 30 klatkach/s oraz logarytmiczne zakresy `dt` i tempa osobno dla scenariuszy.
- Sposób rozwiązywania układu Cranka-Nicolsona przy dużej siatce: bezpośrednie LU albo metoda iteracyjna. Metoda czasowa zostaje bez zmian.
- Zakres `dt` dobrany tak, żeby ograniczyć niefizyczne oscylacje Cranka-Nicolsona przy ostrych zmianach, na przykład przy włączeniu źródła.
- Potwierdzenie w dokumentacji: wsparcie PySide6 dla Pythona 3.13, moduł 3D pyqtgraph i jego zależność od PyOpenGL, zapis widoku do PNG.
- Zakresy suwaków parametrów fizycznych i geometrii z uzasadnieniem: realne wartości `h`, dopuszczalna temperatura FR4, granice modelu cienkiej płytki.
- Struktura `config/simulation.toml` i reguły walidacji.
- Struktura modułu według lekkiej wersji `standard_module.md`.
- Kolejność prac: `JAK_DZIALA_SYMULACJA.md` wymaga zrzutów z działającej aplikacji, więc w `PLAN.md` stoi po GUI. Lista zrzutów do zrobienia wynika z jego treści.

## Uwagi o danych, wydajności i bezpieczeństwie

- Górny limit rozdzielczości siatki: największa siatka, przy której animacja trzyma 30 klatek/s na sprzęcie użytkownika, wyznaczona pomiarem w PRD. Do tego wariant z limitem 200 x 200 dla słabszych komputerów (źródło: użytkownik, 2026-12-10, dosłownie: "z pomiaru, ale dajmy też opcję 200x200 na słabszym kompie jakby ktoś odpalał"). Wariant włącza przełącznik w GUI, domyślnie 200 x 200 (sekcja Wymagania funkcjonalne). Liczba kroków czasowych nie jest ograniczona, bo animacja trwa do pauzy - na klatkę przypada tyle kroków, ile wynika z tempa i `dt`.
- Zakresy suwaków parametrów fizycznych i geometrii (moc, `h`, temperatury, wymiary, grubość, rozmiar i położenie źródła, czasy cyklu) proponuje PRD z uzasadnieniem fizycznym, do akceptacji użytkownika w `PLAN.md` (źródło: użytkownik, 2026-12-10).
- Zakresy suwaków rozdzielczości, `dt` i tempa ustala PRD na podstawie pomiaru czasu kroku i przygotowania układu oraz skali czasu każdego scenariusza. Suwaki `dt` i tempa w skali logarytmicznej, z zakresem osobnym dla każdego scenariusza. Liczby do akceptacji użytkownika w `PLAN.md` (źródło: użytkownik, 2026-12-10).
- Sprzęt użytkownika (sprawdzone 2026-12-10, `Get-CimInstance`): AMD Ryzen 9 9950X3D, 16 rdzeni i 32 wątki, 61.6 GB RAM, NVIDIA GeForce RTX 5080 oraz zintegrowana grafika AMD Radeon.
- Szacunki do zmierzenia w PRD: przy 200 x 200 ponowna faktoryzacja macierzy po zmianie materiału, `h`, grubości albo `dt` trwa ułamek sekundy. Przy siatkach rzędu 500 x 500 i większych bezpośrednia faktoryzacja (SciPy `splu`, SuperLU) zaczyna kosztować sekundy i gigabajty, a SuperLU liczy na jednym wątku, więc 16 rdzeni nie przyspiesza jej wprost.
- Danych osobowych brak, aplikacja nie łączy się z siecią.
- Testy automatyczne pytest obejmują fizykę i numerykę: solver, scenariusze, bilanse, rząd zbieżności. GUI sprawdzane ręcznie (źródło: użytkownik, 2026-12-10).

## Otwarte pytania

Brak. Wszystkie pytania do użytkownika są rozstrzygnięte, w tym oba blokujące. To, co zostaje do ustalenia technicznie, stoi w sekcji Reguły domenowe albo jawne TODO jako zadania dla PRD.
