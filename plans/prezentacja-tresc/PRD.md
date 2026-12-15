# PRD: Treść prezentacji o równaniu ciepła i aplikacji

Stan dokumentu: 2026-12-15, na podstawie `SEED.md` i `SHAPE.md` (wywiad zamknięty). Decyzje oznaczone `[agent, C:40]` podjął agent, a użytkownik może je zmienić przy akceptacji.

## Cel biznesowy

Rafał i Kuba mają w 15 minut opowiedzieć studentom informatyki, skąd się bierze równanie ciepła i co fajnego da się zrobić w ich aplikacji. Po prezentacji słuchacz ma pamiętać jedną zasadę, że każdy punkt dąży do średniej swoich sąsiadów, i mieć ochotę pobawić się aplikacją.

## Problem i jego skutki

- Silnik prezentacji działa, ale pokazuje tylko slajdy przykładowe. Nie ma czym wystąpić.
- Treść i podział na 16 slajdów są gotowe w `prezentacja/TRESC.md`, ale to sam tekst z opisem animacji. Bez obrazu nie da się zrobić próby ani sprawdzić, czy czasy się zgadzają.
- Większości nagrań z aplikacji, na których opiera się ta treść, jeszcze nie ma. Te ze szkiców są poza gitem, więc Kuba ich nie widzi.

## Zakres

- 16 slajdów według `prezentacja/TRESC.md`: 10 o zjawisku i 6 o aplikacji.
- Nagrania z aplikacji i filmy liczone jej solverem dla slajdów 1, 2, 7, 8, 10, 11, 12, 13 i 14. Film ze slajdu 1 wraca na slajdzie 16.
- Rysowane animacje dla slajdów 3, 4, 5, 6, 9 i 15.
- Tekst do powiedzenia w notatkach prelegenta, dla obu prelegentów.
- Zapasowe wydruki i zestaw plików na pendrive, tak jak robi je dzisiaj silnik.
- Dokumentacja silnika: opis, że w środku jest już prawdziwa prezentacja, i zasady przenoszenia zmian z `TRESC.md`.

## Poza zakresem

- Pokaz aplikacji na żywo w czasie 15 minut. Aplikacja jest włączona obok i czeka na chętnych po prezentacji.
- Zmiany w samej aplikacji. Nagrywamy ją taką, jaka jest.
- Slajdy dodatkowe na pytania.
- Automatyczne przenoszenie `TRESC.md` do slajdów. Przenosi agent.
- Metody numeryczne poza slajdem 15: wyprowadzenie metody, rząd zbieżności i testy.
- Wyprowadzenie równania z bilansu energii i warunki brzegowe.
- Dźwięk, lektor i wersja angielska `[agent, C:40]`.

## Wymagania funkcjonalne

### Treść

1. `TRESC.md` jest jedynym źródłem prawdy o kolejności, tytułach, czasach, tekście na slajdach i tekście do powiedzenia. Zmiany idą tylko z niego do slajdów.
2. Notatki prelegenta zawierają tekst do powiedzenia słowo w słowo. Każdy `[klik]` w tekście to jeden krok na slajdzie, opisany w `TRESC.md`.
3. Budowa nie czeka na koniec redakcji. Slajdy powstają z bieżącej wersji `TRESC.md`, a późniejsze poprawki w tekście przenosi się bez ruszania obrazu `[agent, C:40]`.
4. Gdy przy budowie okaże się, że czegoś z opisu nie da się pokazać albo liczba na filmie wychodzi inna, agent mówi o tym i proponuje zmianę w `TRESC.md`. Nie zmienia treści po cichu `[agent, C:40]`.

### Wygląd

5. Styl 3Blue1Brown: ciemne tło, jeden główny obraz na slajd, mało tekstu. Wzór pojawia się dopiero wtedy, gdy słuchacz widział już, o co chodzi.
6. Ta sama wielkość ma na każdym slajdzie ten sam kolor, także między wzorem, strzałką i wykresem. Znaczenia kolorów są już ustalone w silniku. Wyjątkiem są slajdy 10 i 12: moc dostarczana jest tam czerwona, a oddawana niebieska, bo tak rysuje je aplikacja i tak mówi tekst `[agent, C:40]`.
7. Temperaturę wszędzie pokazuje ta sama skala kolorów co w aplikacji. Tam, gdzie porównujemy płytki obok siebie (slajdy 8 i 13), obie strony mają ten sam zakres kolorów.
8. Wszystko, o czym prelegent mówi, da się przeczytać z ostatniego rzędu. Napisy w nagranym oknie aplikacji są na to za małe, więc omawiany fragment (suwak, temperatura, ostrzeżenie, bilans mocy) jest przybliżony albo powtórzony dużym napisem obok `[agent, C:40]`.

### Nagrania z aplikacji

9. Nagrania pokazują prawdziwe działanie aplikacji albo jej solvera, z ustawieniami w zakresie suwaków. Nic nie jest dorysowane do wyniku.
10. Liczby na slajdzie, w tekście i w nagraniu zgadzają się po zaokrągleniu. Źródłem jest `attachments/POMIARY.md`.
11. Gdy nagranie jest przyspieszone, obok widać czas symulacji, żeby było jasne, ile to trwa naprawdę (slajdy 7, 10 i 12) `[agent, C:40]`.
12. Nagranie rusza na kliknięcie i jest krótsze niż tekst, który się przy nim mówi. Po końcu zostaje na ostatniej klatce. W pętli gra tylko film tytułowy `[agent, C:40]`.
13. Slajdy 10 i 12 to jeden ciąg: nagranie Kuby zaczyna się od stanu, na którym skończył Rafał.

### Prowadzenie

14. Krok wstecz i skok do dowolnego slajdu zawsze dają ten sam obraz, więc po pytaniu z sali można wrócić do dowolnego miejsca.
15. Prelegent widzi u siebie notatki, zegar i plan czasu, a na rzutniku jest sam slajd.
16. Prezentacja działa z jednego pliku, bez internetu i bez instalowania czegokolwiek, w aktualnym Chrome, Edge i Firefoksie.
17. Żaden slajd nie wymaga karty graficznej z obsługą 3D. Powierzchnia 3D jest tylko na nagraniach `[agent, C:40]`.
18. Wszystkie nagrania razem ważą najwyżej 25 MB, a gotowy plik najwyżej 40 MB `[agent, C:40]`.
19. Na wypadek awarii są wydruki: strona na każde kliknięcie oraz wersja z notatkami do ćwiczenia.

### Redakcja po zbudowaniu

20. Po zmianie w `TRESC.md` agent przenosi ją na slajd o tym samym `id`, liczy słowa i mówi, czy czas dalej pasuje. Przy nowym `[klik]` bez opisu, co ma się stać, pyta.
21. Przy zmianie kolejności albo usunięciu slajdu agent sprawdza zdania, które odwołują się do innych slajdów. Ich listę ma `SHAPE.md`, scenariusz 4.

## Kryteria akceptacji

1. Prezentacja ma 16 slajdów w kolejności i z tytułami z `TRESC.md`. Slajdów przykładowych w niej nie ma.
2. Notatki każdego slajdu są takie same jak tekst do powiedzenia w `TRESC.md`, a liczba kroków zgadza się z liczbą `[klik]`. Sprawdza to porównanie automatyczne, a nie czytanie.
3. Plan czasu w oknie prelegenta zgadza się z czasami w `TRESC.md`.
4. Każda temperatura, moc i czas na slajdzie zgadza się z `attachments/POMIARY.md`, a liczby na żywo przy nagraniu kończą na wartościach podanych na slajdzie.
5. Na slajdzie 2 wąska górka znika wyraźnie szybciej niż szeroka. Na slajdzie 13 napis na stali da się przeczytać po skończeniu pisania, a na miedzi pierwszej litery prawie nie widać.
6. Na slajdzie 12 pierwsza klatka nagrania ma tę samą temperaturę, którą pokazuje koniec slajdu 10, czyli 176 °C.
7. Na slajdzie 15 obie strony startują z tego samego stanu i mają ten sam krok czasu, a wybucha tylko lewa.
8. Przejście całej prezentacji w przód, w tył i skokami daje na każdym kroku ten sam obraz.
9. Gotowy plik otwarty z dysku przy wyłączonej sieci pokazuje wszystkie slajdy i filmy w Chrome i w Firefoksie oraz mieści się w limicie z wymagania 18.
10. Automatyczne kontrole silnika przechodzą bez błędów, a agent obejrzał obraz każdego kroku i nic się na nim nie nakłada.
11. Wydruki zapasowe powstają i mają komplet slajdów.
12. Użytkownik obejrzał gotowe slajdy i je zaakceptował. Pierwszych kilka slajdów ogląda wcześniej, zanim powstanie reszta, żeby styl dało się poprawić tanio `[agent, C:40]`.
13. Próba z zegarem obu prelegentów mieści się w 15 minutach. To kryterium sprawdzają Rafał i Kuba, a agent poprawia potem czasy i skraca tekst tam, gdzie wskażą.

## Reguły domenowe

- Równanie na slajdzie 9 to równanie, które rozwiązuje aplikacja: przewodzenie w płytce, chłodzenie górą i dołem oraz dostarczana moc. Chłodzenia przez krawędzie nie pokazujemy, bo przy cienkiej płytce to kilka procent strat `[agent, C:40]`.
- Linijka kodu na slajdzie 6 to najprostsza metoda krokowa dla równania ciepła. Dla małego kroku daje rozmycie Gaussa, a za duży krok ją psuje, co widać na slajdzie 15. Na slajdzie 6 krok musi więc być bezpieczny, a na 15 za duży.
- Zasada ze slajdu 7, dwa razy dalej to cztery razy dłużej, jest przybliżeniem. Na płytce wychodzi 3,9, dlatego w tekście jest "prawie".
- Rekord ze slajdu 14 to wynik modelu, który nie zna topnienia ani parowania. Tekst mówi to wprost i tak musi zostać po redakcji, bo inaczej slajd wprowadza w błąd.
- Temperatury na slajdzie 13 dotyczą jednej prostej kreski, a nie napisu z nagrania, i slajd to podpisuje.

## Zależności i wpływ na inne moduły

- **Zdjęcie na slajd 6** daje użytkownik. Musi być jego albo na wolnej licencji, bez rozpoznawalnych osób, bo trafi do repozytorium i do gotowego pliku `[agent, C:40]`. Bez zdjęcia slajd 6 nie powstanie, a reszta tak.
- **Redakcja tekstu** przez Rafała i Kubę. Nie blokuje budowy (wymaganie 3). Kuba zobaczy swoją część dopiero po wypchnięciu zmian na wspólne repozytorium, a o tym decyduje użytkownik.
- **Aplikacja** się nie zmienia, ale nagrania zależą od jej wyglądu. Po zmianie wyglądu okna nagrania trzeba zrobić od nowa.
- **Silnik prezentacji** może dostać brakujące klocki, np. pokazywanie zdjęcia. Jego dotychczasowe zasady zostają.
- **Slajdy przykładowe** znikają z prezentacji, ale dokumentacja silnika się na nie powołuje, więc ktoś dalej musi mieć z czego się uczyć. Co z nimi zrobić, ustala `PLAN.md`.

## Ryzyka i uwagi

- Zapas czasu to 15 sekund. Pierwsze do wycięcia są slajdy 7 i 13, bo żaden inny się na nich nie opiera.
- Tempo Kuby jest nieznane. Wyjdzie dopiero na próbie.
- Nagrania całego okna ważą najwięcej, około 3,5 MB na 10 sekund. Jeśli limit z wymagania 18 okaże się za ciasny, skracamy nagrania, a nie pogarszamy obraz, bo na rzutniku widać każdą kaszę w ciemnych kolorach.
- Ciemne kolory bywają słabo widoczne na słabym rzutniku. Trzeba to sprawdzić na sali przed pokazem.
- Termin prezentacji nie jest zapisany w żadnym dokumencie. Jeśli jest blisko, kolejność budowy trzeba ustawić tak, żeby najpierw powstały slajdy, bez których nie da się wystąpić.

## Otwarte pytania

Brak blokujących. Do potwierdzenia przy akceptacji zostają decyzje `[agent, C:40]`, przede wszystkim:

- Budowa rusza przed końcem redakcji tekstu (wymaganie 3).
- Przybliżanie fragmentów okna i zegar przy przyspieszonych nagraniach (wymagania 8 i 11).
- Bez rysowania 3D na żywo (wymaganie 17).
- Limity 25 MB na nagrania i 40 MB na gotowy plik (wymaganie 18).
- Pokazanie kilku pierwszych slajdów przed zrobieniem reszty (kryterium 12).
- Inne kolory mocy na slajdach 10 i 12 niż we wzorze na slajdzie 9 (wymaganie 6).
