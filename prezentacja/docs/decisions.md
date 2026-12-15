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

`filmy_aplikacja.py` sięga do prywatnych pól okna (`_fps_label`, `_heat_map._plot`), bo aplikacja nie ma publicznego interfejsu do sterowania myszą. Zmiana nazw tych pól zepsuje nagrywanie.

## D-006: animacje pola w bazie drgań własnych

Pole w dowolnej chwili to współczynniki startowe razy wzmocnienia. Nie ma historii kroków, więc oś czasu może skakać w obie strony i wynik jest zawsze ten sam. To ten sam pomysł, którym liczy solver `heat2d`.

## D-007: typografia nakładana na slajdzie

Standard repozytorium zakazuje w kodzie znaków typograficznych, a slajd powinien je mieć. Zamianę robi jedno miejsce, `src/lib/typography.js`.

## D-008: powierzchnia 3D w WebGL 2

Powierzchnia malowana na zwykłym canvasie była kanciasta, dlatego liczy ją karta graficzna. Gotowy obraz trafia na canvas slajdu, więc punkty i strzałki 2D leżą w tym samym rzucie. Bez WebGL 2 silnik zgłasza błąd, zamiast po cichu pokazać coś innego.
