# Prezentacja

Slajdy w jednym pliku HTML, który działa z dysku, bez internetu. Filmy na slajdach są nagrane z solvera i z okna aplikacji.

## Pokaz

1. Otwórz `dist/index.html` w Chrome, Edge albo Firefoksie.
2. Naciśnij `S` i przenieś okno prezentera na laptopa. Gdy przeglądarka je zablokuje, zezwól na wyskakujące okna.
3. Na rzutniku naciśnij `F`.

| Klawisz               | Działanie                   |
| --------------------- | --------------------------- |
| strzałka prawo, pilot | następny krok albo slajd    |
| strzałka lewo         | krok wstecz, bez animacji   |
| `S`                   | okno prezentera z notatkami |
| `F`                   | pełny ekran                 |
| `Esc`                 | przegląd slajdów            |

Na sali sprawdź:

- czy film na drugim slajdzie rusza,
- czy z ostatniego rzędu widać najmniejsze napisy i ciemny dół skali kolorów,
- czy powiększenie przeglądarki to 100% (`Ctrl+0`).

Gdy przeglądarka zawiedzie, otwórz `dist/rownanie-ciepla-2d-kroki.pdf`, ma stronę na każde kliknięcie. Do rozesłania jest `rownanie-ciepla-2d.pdf`, a do ćwiczenia z notatkami `rownanie-ciepla-2d-notatki.pdf`.

## Próba z zegarem

1. Otwórz `dist/index.html?proba` i naciśnij `S`. Pole "Pacing" pokazuje, ile zostało do planowanego końca slajdu.
2. Po próbie otwórz konsolę (`F12`) w oknie prezentacji i wpisz `__proba()`.
3. Przepisz czasy do nagłówków w `TRESC.md`, a gotowe wpisy wklej do `src/slides/timing.js`.
4. Przed następną próbą wpisz `__proba.reset()`, bo czasy się sumują.

## Zmiana slajdu

Pierwszy raz, w katalogu `prezentacja/`:

```bash
npm ci
npx playwright install chromium ffmpeg
```

1. Tekst, tytuł i czas zmień najpierw w [TRESC.md](TRESC.md), a potem w `src/slides/` i `src/slides/timing.js`.
2. Uruchom po kolei `npm run lint`, `npm run build`, `npm run snapshots` i `npm run pdf`. Build czyści `dist/`, więc PDF-y zawsze na końcu.
3. Obejrzyj zrzuty w `snapshots/`. Skrypt porównuje tekst z `TRESC.md`, ale nie widzi, że napis zasłania rysunek.

Podgląd w trakcie pracy to `npm run dev`. Nowy slajd to kopia najbliższego gotowego z `src/slides/`, wpis w `TRESC.md`, miejsce w `src/slides/index.js` i czas w `timing.js`. W `animate` musi być tyle kroków, ile znaczników `[klik]`.

Film nagrywa od nowa `make films FILMS="nazwa"` w katalogu głównym. Wszystkie są z Windowsa Rafała, bo wygląd okna zależy od systemu i fontów.

## Skąd są liczby

Większości pilnuje generator filmów: gdy wynik symulacji nie zgadza się ze slajdem, film nie powstanie. Pozostałe:

| Slajd        | Liczba                                | Skąd                                                                                                                                     |
| ------------ | ------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `materialy`  | dyfuzyjność ponad 260 razy większa    | `config/simulation.toml`: miedź 116,6 mm^2/s, laminat 0,438 mm^2/s                                                                       |
| `pisanie`    | 37 i 24 °C po 3 s, 30 i 22 °C po 10 s | "Płytka do grzania", 1 mm, palnik 120 W, promień 6 mm, prosta kreska 12 cm w niecałą sekundę, najwyższa temperatura od zgaszenia palnika |
| `laminat`    | powierzchnia Słońca 5 500 °C          | 5772 K, rezolucja B3 Międzynarodowej Unii Astronomicznej z 2015 roku ([arXiv:1510.07674](https://arxiv.org/abs/1510.07674))              |
| `laminat`    | rekord ponad 60 000 °C                | na filmie 61 128 °C; to wynik modelu bez topnienia i zależy od siatki, dla 100-750 węzłów na płytce 10 x 10 cm od 59 do 69 tysięcy       |
| `pod-spodem` | ponad sześć tysięcy kroków na sekundę | prosta pętla jest stabilna przy kroku do `dx^2 / (4 * alpha)`; miedź, 20 cm i 750 węzłów dają 0,153 ms                                   |
| `pod-spodem` | około 6 ms na krok                    | cały krok solvera przy 700 x 700 węzłów na Ryzenie 9 9950X3D, z tego około 3 ms to cztery mnożenia macierzy                              |
