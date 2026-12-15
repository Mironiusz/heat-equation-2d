# Review: Treść prezentacji o równaniu ciepła i aplikacji

Stan dokumentu: 2026-12-15, gotowe wszystkie 16 slajdów, czeka na obejrzenie całości (krok 9)

## Postęp

| Krok | Zakres                                             | Stan                               |
| ---- | -------------------------------------------------- | ---------------------------------- |
| 1    | Silnik bez `photo.js`                              | gotowe                             |
| 2    | Nagrywanie, filmy `tytul`, `pytanie`, `wentylator` | gotowe                             |
| 3    | Porównanie z `TRESC.md`, pierwsze pięć slajdów     | gotowe                             |
| 4    | Obejrzenie pięciu slajdów przez użytkownika        | użytkownik zlecił pozostałe slajdy |
| 5    | Osiem slajdów potrzebnych do wystąpienia           | gotowe                             |
| 6    | `odleglosc` i `pisanie`                            | gotowe                             |
| 7    | `photo.js` i `rozmycie`                            | gotowe, zdjęcie dał użytkownik     |
| 8    | Dokumentacja i pełne sprawdzenia                   | gotowe                             |
| 9    | Obejrzenie całości i próba z zegarem               | czeka na użytkownika i Kubę        |

## Sprawdzenia

Wszystko uruchomione 2026-12-15 na 16 slajdach, czyli 46 krokach.

| Sprawdzenie                                                      | Wynik                                                                                                                                           |
| ---------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `npm run lint`, `npm run build`                                  | przechodzą                                                                                                                                      |
| `npm run snapshots`                                              | 46 zrzutów bez błędów, powrót daje co do piksela ten sam obraz                                                                                  |
| to samo z `--firefox`                                            | tak samo                                                                                                                                        |
| Zrzuty nowych slajdów                                            | obejrzane w Chromium, poprawki niżej                                                                                                            |
| Gotowy plik otwarty z dysku i przeklikany klawiszem              | 45 kliknięć od początku do końca, bez błędów w konsoli, liczniki idą równo z filmami                                                            |
| `npm run pdf`                                                    | trzy pliki, najdłuższe notatki (`sasiedzi`) mieszczą się na jednej stronie                                                                      |
| `make check`                                                     | przechodzi, 88 testów, 100% pokrycia `heat2d`                                                                                                   |
| Wszystkie 9 generatorów filmów od zera, do katalogu tymczasowego | bez błędów w 3,5 minuty, pliki JSON z liczbami identyczne z gotowymi                                                                            |
| Waga                                                             | filmy 20,2 MB z 25 MB, `dist/index.html` 29,5 MB z 40 MB                                                                                        |
| Okno prezentera na slajdzie `rozmycie`                           | w Chromium oba okna idą równo, także po symulowanym zasłonięciu jednego z nich, 240 klatek na sekundę, a przy procesorze 4 razy wolniejszym 235 |
| Film: start, klik, krok wstecz, skok, szybkie klikanie           | sprawdzone przy kroku 3, zgodnie z D-009                                                                                                        |

## Znalezione i poprawione

- `wentylator`: po pierwszym kliku liczby na żywo wracały do stanu sprzed włączenia, choć film stał na końcu. `tl.set` na początku segmentu leży dokładnie na granicy kroków i działał już w poprzednim. Zamiast niego jest krótkie `tl.to`, a zasada trafiła do `docs/conventions.md`. Skrypt zrzutów takiego błędu nie widzi, wyszedł przy oglądaniu.
- `wentylator`: nagłówek tabeli był skrócony względem `TRESC.md`. Teraz jest pełny.
- `odleglosc`, `bilans`: pusty wykres na wejściu miał osie od -400 do 400, a potem skala jechała razem z krzywą. Osie są teraz stałe.
- `aplikacja`, `laminat-rekord`: zanim ruszył palnik, wykres aplikacji rozciągał błędy zaokrągleń (około 1e-12 °C) na całą wysokość i wyglądało to na zmianę temperatury. Palnik rusza od razu, a suwaki jadą na pauzie.
- `plytka`: wzór stał tuż pod tytułem. Jest niżej, a podpisy mają równe odstępy.
- Notatki w PDF: po przejściu na punkty listy wystawały na margines, a `sasiedzi` nie mieścił się na stronie. Pismo ma teraz 26 px zamiast 30.
- Okno prezentera i prezentacja rozjeżdżały się o czas, przez który jedno okno było zasłonięte, a slajd `rozmycie` przy trzech kopiach gubił klatki. Animacje trzymają się teraz zegara (D-011), a etapy rozmycia są kolorowane raz, przy starcie.

## Decyzje podjęte przy kodzie

1. [agent, C:40] Film `pytanie` dzieli się na 860 px mapy i 580 px powierzchni, a nie po połowie. Przy połowie blacha na mapie była za mała.
2. [agent, C:40] Nowe `resolve_mark_s` liczy sekundy filmu, w których pojawiają się wiersze tabeli. Plan mówił o `marks_s`, ale nie o tym, skąd się biorą.
3. [agent, C:40] Zrzuty z Firefoksa idą do `snapshots/firefox/`, żeby nie nadpisywały tych z Chromium. Zwykłe `npm run snapshots` kasuje cały katalog `snapshots/`, więc najpierw puszcza się Chromium, a potem Firefoksa.
4. [agent, C:40] `npm run snapshots` z nieznanym `id` kończy się błędem, bo literówka dawała wcześniej zero zrzutów i żadnego ostrzeżenia.
5. [agent, C:40] `content.mjs` ma dwie funkcje: `compareSlides` dla wybranych slajdów i `compareContent` dla całości. Bez tego sprawdzenie z kroku 3 planu zgłaszałoby brakujące slajdy.
6. [agent, C:40] Dwa stare sprawdzenia (liczba `[klik]` i brak czasu) zniknęły ze skryptu zrzutów, bo porównanie z `TRESC.md` łapie oba.
7. [agent, C:40] `fourier`: styczna kończy na gorącym, płaskim lewym końcu, bo tekst mówi wtedy, że bez różnicy temperatur nic nie płynie, nawet jeśli jest gorąco.
8. [agent, C:40] `sasiedzi`: wzory stoją na 250, a nie tuż pod tytułem, i wszystkie trzy mają ten sam rozmiar.
9. [agent, C:40] Ze `steps.js` zniknęły warunki na slajd bez osi czasu, bo każdy slajd ją ma.
10. [agent, C:40] `pdf.mjs` uruchamia przeglądarkę przez wspólne `launchBrowser`, a `rehearsal.js` po próbie odsyła najpierw do `TRESC.md`. Plan tych plików nie wymieniał.
11. [agent, C:40] W trakcie kroków 5-6 pełne zdania w `TRESC.md` zmieniły się na punkty. Nie zrobił tego agent, więc przyjął to jako redakcję użytkownika. Tytuły, czasy, kliknięcia i napisy zostały bez zmian. W `notes` punkt to `<li>`, a `npm run snapshots` odróżnia go od akapitu.
12. [agent, C:40] Dyfuzyjności ze slajdu `materialy` generator tylko sprawdza i nie zapisuje ich do JSON-a, bo slajd ma je na stałe.
13. [agent, C:40] Na `pod-spodem` podpisy płytek to "Prosta pętla" i "Nasz program", bez "Po lewej" i "Po prawej", bo stoją pod swoimi płytkami.
14. [agent, C:40] Na `pisanie` nad tabelą stoi "Jedna prosta kreska, 12 cm". Tego napisu nie ma w `TRESC.md`, jest tylko w jego opisie dla HTML i w planie. Bez niego wygląda, jakby tabela dotyczyła napisu z filmu.
15. [agent, C:40] `createPhotoBlur` jest funkcją asynchroniczną, na którą czeka moduł slajdu, zamiast oddawać osobne `ready` jak w planie. Dzięki temu `main.js` nie musi nic wiedzieć o zdjęciach.
16. [agent, C:40] Zdjęcie jest przycięte do 670 x 670 px, bo po lewej miało czarny pasek, a pętla liczy je na siatce 420 x 420.
17. [użytkownik] Na zdjęciu jest rozpoznawalna osoba, choć decyzja 2 planu tego nie przewidywała. Takie zdjęcie dał użytkownik i 2026-12-15 potwierdził, że ma zgodę tej osoby na pokazanie go i wrzucenie do repo.

## Wynik review

Kroki 1-3 przeszły `implementation-dod-review` bez blockerów. Kroki 5, 6 i 8 sprawdzone według Definition of Done z `PLAN.md`. Otwarta jest tylko akceptacja całości przez użytkownika.

Ryzyka:

- `TRESC.md` ma teraz 1187 słów na 14:45, czyli około 80 na minutę zamiast 100. Punkty i tak rozwija się przy mówieniu, więc czasy zostały. Rozstrzygnie to próba z zegarem.
- Prezentacja sięga do prywatnych części aplikacji (`_timer`, `_on_frame`, `_plot_item`). Zmiana w GUI może zepsuć nagrywanie nowych filmów, ale nie gotowe.
- Liczby na slajdach stoją osobno w slajdzie i w generatorze filmu. Generator pilnuje swoich, a slajd sprawdza się na zrzucie.
- Żaden slajd nie używa `surface.js`, `trace`, `createRod`, `hotSpot`, `drawAxes` ani `faded`. `surface.js` zostaje na stałe (decyzja 5 planu), a resztę można usunąć, jeśli po obejrzeniu całości nic nowego nie dojdzie.

Nie sprawdzono:

- Rzutnik i komputer na sali, płynność na słabszym laptopie i prawdziwy pilot.
- Generowanie filmów na Linuksie Kuby.
- W `docs/standards` nie ma plików `README.md`, `standard_review.md` ani `standard_agent_docs.md`, do których odsyłają skille, więc review szło według standardów, które są. Z tego samego powodu nic nie trafiło do `agent_docs/`.
