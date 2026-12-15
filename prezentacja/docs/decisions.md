# Decyzje

Stan dokumentu: 2026-12-15

## D-001: reveal.js i GSAP, jedno kliknięcie to jeden krok

Rdzeń pochodzi z silnika poprzednich prezentacji autora. reveal.js daje slajdy, okno prezentera, przegląd i druk, a GSAP osie czasu. Każdy krok to niewidoczny fragment reveal.js, więc stan slajdu wynika tylko z liczby kliknięć. Krok do przodu jest animowany, a krok wstecz i skok ustawiają stan od razu.

Odrzucone: Manim. Daje gotowy film, którego nie da się zatrzymać na pytanie ani cofnąć o krok, i wymaga osobnego środowiska z LaTeX-em.

Z poprzedniej wersji nie przeszły: mapa etapów, slajdy zapasowe, warianty, odnośniki między slajdami, komponenty diagramów i zasady uczelni dotyczące obrony.

## D-002: jeden plik HTML offline

Build wkleja kod, fonty i filmy do `dist/index.html`. Prezentacja działa z pendrive'a bez sieci i bez serwera. Koszt: plik rośnie z każdym filmem o około 4/3 jego rozmiaru.

## D-003: wygląd

Tło `#000004` to najniższy kolor skali inferno, więc zimna płytka zlewa się z tłem i film nie ma widocznej ramki. Krój to Computer Modern (`@fontsource/cmu-serif`), bo ma komplet polskich znaków i pasuje do wzorów.

## D-004: wzory jako kontury

MathJax zamienia LaTeX na osobny kontur każdego znaku. Tylko tak da się pisać wzór piórem i przesuwać pojedyncze znaki między wzorami. KaTeX z poprzedniego silnika odpadł, bo składa wzór z tekstu i ramek CSS.

MathJax składa wzory przy starcie strony, a nie przy buildzie, więc w `dist/index.html` jest cała biblioteka.

## D-005: filmy z prawdziwego solvera

Filmy renderuje kod z `heat2d`, a nie osobna animacja, więc pokazują to, co liczy projekt. Koduje je ffmpeg, który przychodzi z Playwrightem, żeby nie dokładać zależności systemowej. Ta wersja ffmpega umie tylko VP8 w WebM, a to odtwarzają Chrome, Edge i Firefox.

`filmy_aplikacja.py` sięga do prywatnych części okna (`_fps_label`, `_heat_map._plot`, `_timer`, `_on_frame`), bo aplikacja nie ma publicznego interfejsu do sterowania myszą ani do liczenia po jednej klatce. `filmy_zjawisko.py` z tego samego powodu bierze `_plot_item` wykresów, żeby ustawić osie i przenieść legendę. Zmiana tych nazw zepsuje nagrywanie, ale gotowych filmów nie ruszy.

Nagrywanie samo woła każdą klatkę okna. Gdy robił to timer okna, symulacja biegła dalej w czasie zapisu i na filmie brakowało jej kawałków.

Filmy renderujemy na jednym komputerze, Windowsie Rafała, bo wygląd okna zależy od systemu i fontów. Reszta dostaje gotowe pliki z gita.

## D-006: animacje pola w bazie drgań własnych

Pole w dowolnej chwili to współczynniki startowe razy wzmocnienia. Nie ma historii kroków, więc oś czasu może skakać w obie strony i wynik jest zawsze ten sam. To ten sam pomysł, którym liczy solver `heat2d`.

## D-007: typografia nakładana na slajdzie

Standard repozytorium zakazuje w kodzie znaków typograficznych, a slajd powinien je mieć. Zamianę robi jedno miejsce, `src/lib/typography.js`.

## D-008: powierzchnia 3D w WebGL 2

Powierzchnia malowana na zwykłym canvasie była kanciasta, dlatego liczy ją karta graficzna. Gotowy obraz trafia na canvas slajdu, więc punkty i strzałki 2D leżą w tym samym rzucie. Bez WebGL 2 silnik zgłasza błąd, zamiast po cichu pokazać coś innego.

Żaden slajd nie używa teraz powierzchni 3D na żywo, te na slajdach są z filmów. `components/surface.js` zostaje jako klocek, ale zrzuty go nie sprawdzają.

## D-009: film gra tylko w swoim kroku

Film rusza od początku w kroku `fromStep` i po końcu zostaje na ostatniej klatce. Przed tym krokiem stoi na pierwszej klatce, a po nim, po kroku wstecz i po skoku od razu na ostatniej. Obraz w spoczynku zależy więc tylko od numeru kroku, tak jak w D-001. O tym, czy krok się odgrywa, czy wskakuje od razu, decyduje tylko `lib/steps.js`, a film dostaje tę decyzję.

Klik przed końcem animacji od razu kończy poprzedni krok, żeby prelegent nie musiał czekać na film.

## D-010: treść pochodzi z `TRESC.md`

Tytuły, czasy, tekst do powiedzenia i liczbę kliknięć zmieniamy najpierw w `TRESC.md`, a dopiero potem na slajdzie. Slajdy nie są z tego pliku generowane, tylko porównywane z nim przez `npm run snapshots`. Generowanie wymagałoby opisania animacji w markdownie, a porównanie daje to samo bezpieczeństwo za kilkadziesiąt linii kodu.

Porównanie rozróżnia punkt listy i akapit, bo w oknie prezentera wyglądają inaczej.

Napisów na samym slajdzie (tabele, wzory, podpisy) skrypt nie porównuje. Sprawdza się je na zrzutach.

## D-011: animacje trzymają się zegara

Przeglądarka nie rysuje zasłoniętego okna. GSAP po takiej przerwie domyślnie dogrywa animację od miejsca, w którym stanęła, więc prezentacja i okno prezentera rozjeżdżały się o cały czas zasłonięcia. `lib/steps.js` wyłącza to zachowanie (`lagSmoothing(0)`) i odświeża zegar GSAP przed startem kroku. Po odsłonięciu animacja jest od razu tam, gdzie w drugim oknie.

Ceną jest to, że po długim przycięciu komputera animacja przeskakuje, zamiast się wydłużyć. Okna mogą się jeszcze różnić o kilkadziesiąt milisekund, a po szybkim podwójnym kliku z okna prezentera o około 0,4 s, bo tak reveal.js przekazuje kroki między oknami.
