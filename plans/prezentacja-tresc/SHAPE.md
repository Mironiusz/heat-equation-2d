# Shape: Treść prezentacji o równaniu ciepła i aplikacji

Stan dokumentu: 2026-12-15, wywiad zamknięty
Regulator: C:40

## Problem

Silnik prezentacji w `prezentacja/` jest gotowy, ale ma tylko pięć slajdów przykładowych (źródło: `prezentacja/README.md`). Brakuje ustalonego podziału na slajdy, treści slajdów i tekstu do powiedzenia. Użytkownik chce sam redagować tekst, więc treść musi leżeć w pliku, który da się zmieniać bez zaglądania w kod, a agent ma ją potem łatwo przenieść do silnika (źródło: `SEED.md`).

## Odbiorca i wyzwalacz

- Słuchacze: studenci informatyki, którzy fizykę mieli ostatnio w liceum, niekoniecznie rozszerzoną (źródło: `SEED.md`). To raczej praktycy niż naukowcy, więc druga część ma pokazać zabawę z aplikacją, a nie metody numeryczne (źródło: użytkownik, 2026-12-15). Wniosek `[agent, C:40]`: pochodną i układ równań znają z matematyki na studiach, więc używamy ich bez tłumaczenia. Strumień ciepła, przewodność, dyfuzyjność i laplasjan tłumaczymy od zera.
- Prelegenci: Rafał mówi o zjawisku, potem Kuba o aplikacji. Część Kuby też przygotowujemy w tej inicjatywie (źródło: użytkownik, 2026-12-15).
- Czytelnicy `TRESC.md`: obaj prelegenci, którzy go redagują, i agent, który przenosi go do slajdów.
- Wyzwalacz: użytkownik akceptuje podział i kończy redakcję `TRESC.md`, potem agent robi slajdy.

## Stan obecny

Ustalenia z 2026-12-15:

- Silnik (`prezentacja/docs/conventions.md`) wymaga dla każdego slajdu pól `id`, `summary`, `html`, `notes` i `animate`, a w notatkach tylu znaczników `[klik]`, ile jest kroków animacji. Czas slajdu stoi w `src/slides/timing.js`.
- Slajdy dodatkowe na pytania nie są częścią silnika (`prezentacja/docs/decisions.md`, D-001).
- W `output/szkice-prezentacji/` leżą szkice 11 scen i 5 filmów z wcześniejszej próby. Katalog jest poza gitem, więc Kuba go nie ma. Szkice to materiał, a nie ustalenia.
- Wzorcem formatu i języka jest `PO.md` z projektu Thesis: nagłówek `Slajd N: Tytuł (m:ss)`, sekcja `Treść do powiedzenia`, linia `---` i treść slajdu.

Tempo mówienia z prezentacji Thesis, policzone na slajdach z pełnym tekstem mówionym, bez tabel i miejsc do uzupełnienia:

| Źródło | Slajd               | Słowa | Czas | Słów na minutę |
| ------ | ------------------- | ----- | ---- | -------------- |
| PO.md  | 3, cel pracy        | 136   | 1:20 | 102            |
| DP.md  | 5, cel pracy        | 106   | 1:00 | 106            |
| DP.md  | 3, omówienie tematu | 195   | 2:00 | 98             |

Przyjęte tempo to 100 słów na minutę razem z klikaniem `[agent, C:40]`.

## Przyczyna źródłowa i historia łatek

nie dotyczy: nowa funkcjonalność

## Najmniejszy sensowny zakres

- `prezentacja/TRESC.md`: wszystkie slajdy z tytułem, czasem, tekstem do powiedzenia, treścią na slajdzie i opisem animacji. Pierwszą wersję proponuje agent, a użytkownik ją redaguje (źródło: `SEED.md`).
- Podział na 16 slajdów w dwóch częściach, zaakceptowany przed budową (niżej). Akceptacja dotyczy podziału, a tekst w `TRESC.md` użytkownik jeszcze redaguje.
- Slajdy w silniku według zaakceptowanego `TRESC.md`, razem z filmami, które są dziś tylko w szkicach. Przykłady z `src/slides/przyklady/` znikają z kolejności, gdy wejdą prawdziwe slajdy.

### Zaakceptowany podział

Zaakceptowany przez użytkownika 2026-12-15. To druga wersja, po jego uwagach z tego samego dnia: podział około 9:6, więcej o zjawisku, mniej metod numerycznych, zabawa z aplikacją i nagrania z niej także w części 1. Część 1 trwa 9:05, część 2 trwa 5:40, razem 14:45 i 30 kliknięć. Czas, tytuł i tekst każdego slajdu stoją tylko w `prezentacja/TRESC.md`.

| Nr  | `id`          | Co słuchacz ma z niego wynieść                                   | Obraz                                           | Skąd                  |
| --- | ------------- | ---------------------------------------------------------------- | ----------------------------------------------- | --------------------- |
| 1   | `tytul`       | o czym mówimy i kto mówi o czym                                  | palnik pisze po blasze                          | film w szkicu         |
| 2   | `pytanie`     | temperatura jako wysokość, górki się rozpływają, wąskie szybciej | mapa i powierzchnia 3D z aplikacji              | nagranie do zrobienia |
| 3   | `fourier`     | ciepło płynie tym szybciej, im bardziej stromy wykres            | pręt, wykres, styczna i strzałka                | szkic                 |
| 4   | `sasiedzi`    | punkt dąży do średniej sąsiadów, stąd równanie ciepła            | trzy punkty, jeden wzór przechodzi w następny   | szkic                 |
| 5   | `dwa-wymiary` | w dwóch wymiarach dochodzą dwaj sąsiedzi                         | siatka z góry, laplasjan                        | szkic                 |
| 6   | `rozmycie`    | równanie ciepła to jedna linijka w pętli, czyli rozmycie Gaussa  | zdjęcie, które się rozmywa                      | do zrobienia          |
| 7   | `odleglosc`   | dwa razy dalej znaczy cztery razy dłużej                         | mapa i wykres w czasie z aplikacji              | nagranie do zrobienia |
| 8   | `materialy`   | materiał decyduje, jak szybko ciepło się rozchodzi               | trzy płytki z aplikacji pod tym samym palnikiem | film w szkicu         |
| 9   | `plytka`      | pełne równanie: przewodzenie, chłodzenie, palnik                 | przekrój płytki z boku                          | szkic                 |
| 10  | `bilans`      | płytka nagrzewa się, aż oddaje tyle, ile dostaje                 | mapa i bilans mocy z aplikacji                  | nagranie do zrobienia |
| 11  | `aplikacja`   | co widać w oknie i w czym to napisaliśmy                         | nagranie okna                                   | film w szkicu         |
| 12  | `wentylator`  | jeden suwak ratuje procesor                                      | nagranie okna, dalszy ciąg slajdu 10            | nagranie do zrobienia |
| 13  | `pisanie`     | po stali da się pisać, po miedzi nie                             | dwie płytki z aplikacji obok siebie             | nagranie do zrobienia |
| 14  | `laminat`     | laminat przypala się w trzy sekundy, a model nie ma hamulców     | nagranie okna                                   | nagranie do zrobienia |
| 15  | `pod-spodem`  | prosta pętla wybucha, a nasza metoda działa na żywo              | prosta pętla i nasz program obok siebie         | szkic                 |
| 16  | `koniec`      | jedna zasada do zapamiętania i zaproszenie do aplikacji          | film tytułowy w tle                             | do zrobienia          |

Gdyby całość miała być krótsza, z części 1 wypada slajd 7, a z części 2 slajd 13, bo żaden inny się na nich nie opiera. Po wycięciu slajdu 13 trzeba na slajdzie 11 poprawić "trzy rzeczy" na "dwie". Slajdy 10 i 12 to jedna historia o procesorze, więc wypadają tylko razem. Slajd 15 opiera się na linijce kodu ze slajdu 6 `[agent, C:40]`.

Co wypadło z pierwszej wersji: `krzywizna` (jej wniosek o wąskich górkach jest teraz na slajdach 2 i 6), `siatka`, `wybuch`, `crank-nicolson` i `drgania` (połączone w jeden slajd `pod-spodem`) oraz `sprawdzenie`.

## Poza zakresem

- Pokaz aplikacji na żywo w planie czasu. Użytkownik wybrał nagranie na slajdzie (2026-12-15). Na ostatnim slajdzie Kuba zaprasza do włączonej aplikacji, więc musi być otwarta na komputerze obok `[agent, C:40]`.
- Slajdy dodatkowe na pytania, bo silnik ich nie obsługuje, a seed o nie nie prosi.
- Automatyczne przenoszenie `TRESC.md` do silnika skryptem. Przenosi agent (źródło: `SEED.md`), a animacji i tak nie da się wygenerować z opisu.
- Wyprowadzenie metody Cranka-Nicolsona, diagonalizacja, rząd zbieżności i testy. Użytkownik obciął metody numeryczne (2026-12-15).
- Wyprowadzenie równania ciepła z bilansu energii, liczba Biota i warunki brzegowe. Dla tych słuchaczy to za dużo na 15 minut `[agent, C:40]`.

## Wymagania funkcjonalne

- Dwie części: zjawisko i aplikacja. Razem 15 minut (źródło: `SEED.md`), podział około 9:6 (źródło: użytkownik, 2026-12-15).
- Część animacji w części 1 to nagrania z aplikacji (źródło: użytkownik, 2026-12-15). To slajdy 2, 7, 8 i 10.
- Część 2 pokazuje, jak się aplikacją bawić. Metody numeryczne mają jeden slajd (źródło: użytkownik, 2026-12-15, liczba slajdów `[agent, C:40]`).
- Styl 3Blue1Brown: jeden obraz na slajd, wzór pojawia się dopiero po intuicji, tekstu na slajdzie jest mało (źródło: `SEED.md`, szczegóły `[agent, C:40]`).
- Język jak w prezentacjach Thesis (źródło: `SEED.md`). Zasady wyciągnięte z `PO.md`, `DP.md` i poprawek użytkownika w tamtych tekstach:
  - proste zdania w pierwszej osobie, u Rafała i u Kuby "zrobiliśmy", bo projekt jest wspólny,
  - argument kończy się wnioskiem, co z niego wynika,
  - tytuł slajdu mówi, o co chodzi, a nie tylko nazywa temat,
  - bez haseł, sztucznego budowania napięcia i zdań w stylu "to nie jest X, to jest Y",
  - skrót rozwinięty przy pierwszym użyciu albo pominięty.
- `TRESC.md` jest jedynym źródłem prawdy o treści, czasie i kolejności slajdów. Po zmianie w nim agent poprawia `src/slides/`, nigdy odwrotnie (wynika z `SEED.md`). Plik leży przy silniku, a nie w `plans/`, bo ma żyć dłużej niż inicjatywa `[agent, C:40]`.
- Każdy slajd w `TRESC.md` ma stałe `id`, równe `id` slajdu w silniku, więc zmiana tytułu albo kolejności nie gubi powiązania `[agent, C:40]`.
- Liczba `[klik]` w tekście zgadza się z liczbą kroków w opisie animacji i w silniku.

## Scenariusze: wejście, przebieg, oczekiwany stan po runie

1. Użytkownik zmienia tekst do powiedzenia na jednym slajdzie. Agent przenosi go do `notes` slajdu o tym samym `id`, liczy słowa i mówi, czy czas dalej pasuje. Obraz slajdu się nie zmienia.
2. Użytkownik zmienia treść na slajdzie, np. wzór albo punkt listy. Agent poprawia `html` slajdu i robi zrzuty.
3. Użytkownik dopisuje albo usuwa `[klik]`. Agent dodaje albo usuwa krok animacji. Gdy z opisu nie wynika, co ma się stać po kliknięciu, pyta.
4. Użytkownik zmienia kolejność, usuwa albo dodaje slajd. Agent poprawia `src/slides/index.js` i `timing.js`, a w `TRESC.md` numery slajdów. Sprawdza też zdania, które odwołują się do innego slajdu, np. na slajdzie 5 do tytułowego, na 6 do górek ze slajdu 2, na 12 do procesora ze slajdu 10, na 13 do zdjęcia ze slajdu 6, a na 15 do linijki kodu ze slajdu 6.
5. Kuba redaguje swoją część. Edytuje ten sam plik, więc przed przeniesieniem zmian trzeba zrobić `git fetch`, bo Kuba pushuje prosto na `main`.

## Podważenie własnych założeń

- Czy jeden slajd o numeryce to nie za dużo, skoro ma być zabawa? Zostawiam go, bo wybuchająca pętla to dla informatyków też frajda, i widać na niej, po co w ogóle był projekt. Jeśli użytkownik uzna inaczej, slajd 15 wypada bez szkody dla reszty.
- Czy zabawa nie jest zmyślona pod slajdy? Nie. Każdy pomysł policzyłem solverem aplikacji z ustawieniami, które da się ustawić suwakami (`attachments/POMIARY.md`), więc słuchacz może go powtórzyć.
- Czy rekord 59 tysięcy stopni nie ośmiesza modelu? Pokazujemy go jako granicę modelu i mówimy to wprost. Prowadzący może o to dopytać, odpowiedź jest w tekście slajdu: model nie zna topnienia ani parowania.
- Czy smażenie kotleta to dobry przykład na czas rosnący z kwadratem odległości? Jako przybliżenie tak, dlatego w tekście jest "około". Prawdziwe mięso traci wodę i zmienia właściwości.
- Czy tempo 100 słów na minutę pasuje do Kuby? Nie wiadomo, zmierzone jest tylko tempo Rafała. Wyjdzie w próbie z zegarem (`prezentacja/docs/pokaz.md`).
- Czy 14:45 to nie za ciasno? Zapas to tylko 15 sekund na zmianę prelegenta i pomyłki. Więcej daje skrócenie tekstu przy redakcji albo rezygnacja ze slajdu 7 lub 13.
- Czy treść w dwóch miejscach, `TRESC.md` i `notes` w slajdach, nie łamie DRY? Łamie świadomie. Użytkownik chce osobnego pliku do edycji, a silnik potrzebuje notatek w slajdzie. Rozjazdowi zapobiega kierunek: zmiany idą tylko z `TRESC.md` do silnika.
- Czy agent powinien pisać treść za użytkownika, skoro w Thesis pisał ją sam? Tutaj tak, bo seed wprost na to pozwala. To propozycja do przeredagowania, a nie gotowy tekst.

## Reguły domenowe albo jawne TODO

Liczby, które padają w prezentacji, razem z ustawieniami i poleceniem do ich powtórzenia, stoją w `attachments/POMIARY.md`. Liczy je skrypt `attachments/liczby_do_slajdow.py`.

Jawne TODO dla PRD:

- Nagrać filmy dla slajdów 2, 7, 10, 12, 13 i 14, a `tytul`, `materialy` i `aplikacja` przenieść razem z generatorami ze szkiców do `prezentacja/filmy/`. Film `bilans` ze szkiców ma inne ustawienia (5 W, stal nierdzewna), więc trzeba go zrobić od nowa.
- Ustalić budżet wagi filmów. Sam film aplikacji ze szkiców waży 11 MB, a wszystkie trafiają do gita i do `dist/index.html`. Filmów jest teraz więcej niż w pierwszej wersji, więc muszą być krótsze albo mocniej skompresowane.
- Sprawdzić, czy liczby z gotowych filmów zgadzają się z `attachments/POMIARY.md`, bo na slajdzie stoją obok siebie.
- Slajd 6 potrzebuje zdjęcia, do którego mamy prawa, najlepiej własnego.
- Slajdy 2 i 13 sprawdzić na filmie: czy wąskie górki wyraźnie znikają szybciej i czy napis na stali jest czytelny.
- Kolory z `prezentacja/docs/conventions.md` przypisać do wielkości we wzorach, tak żeby ta sama wielkość miała ten sam kolor na każdym slajdzie.

## Uwagi o danych, wydajności i bezpieczeństwie

- Na slajdzie tytułowym są imiona i nazwiska autorów. Innych danych osobowych nie ma.
- Prezentacja działa z jednego pliku bez internetu, więc sieć na sali nie jest potrzebna.
- Powierzchnia 3D na slajdzie 2 jest teraz nagraniem z aplikacji, więc nie wymaga WebGL 2. Jeśli slajd 5 albo 15 przejmie ze szkicu powierzchnię rysowaną na żywo, będzie go wymagał. Komputer na sali trzeba sprawdzić wcześniej (`prezentacja/docs/pokaz.md`).

## Otwarte pytania

Brak.
