# Silnik prezentacji

Stan dokumentu: 2026-12-15

Silnik do prezentacji, która wygląda jak film 3Blue1Brown: czarne tło, Computer Modern, wzory pisane piórem, powierzchnie 3D liczone na żywo i filmy z solvera `heat2d`. Wynikiem jest jeden plik HTML, który działa z dysku, bez internetu.

Treść jest w [TRESC.md](TRESC.md) i tam zaczyna się każda zmiana tytułu, czasu albo tekstu do powiedzenia. Potem przenosimy ją do slajdu w `src/slides/`, a `npm run snapshots` sprawdza, czy oba miejsca się zgadzają.

Gotowe są wszystkie slajdy, czyli 16. Zdjęcie ze slajdu `rozmycie` można podmienić bez zmian w kodzie: wystarczy nowy kwadratowy plik `src/zdjecia/rozmycie.jpg`, co najmniej 480 x 480 px.

## Start

Potrzebny jest node i npm, a do renderowania filmów także `venv/` repozytorium (`make install` w katalogu głównym).

```bash
cd prezentacja
npm ci
npx playwright install chromium ffmpeg
npm run dev
```

Playwright jest potrzebny tylko do zrzutów, PDF-ów i filmów, a zrzuty z `--firefox` wymagają jeszcze `npx playwright install firefox`. Do samego pisania slajdów wystarczy `npm ci` i `npm run dev`.

## Polecenia

| Polecenie                | Co robi                                                                                                                                                             |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `npm run dev`            | podgląd z odświeżaniem po każdym zapisie pliku                                                                                                                      |
| `npm run build`          | `dist/index.html`, czyli gotowa prezentacja w jednym pliku                                                                                                          |
| `npm run snapshots`      | zrzut każdego kroku z builda do `snapshots/`, kontrola slajdów i porównanie z `TRESC.md`; `-- id-slajdu` wybiera slajdy, a `-- --firefox` robi to samo w Firefoksie |
| `npm run pdf`            | trzy zapasowe PDF-y z builda w `dist/`                                                                                                                              |
| `npm run lint`           | prettier i kontrola znaków zakazanych oraz komentarzy linijkowych                                                                                                   |
| `npm run format`         | prettier z zapisem                                                                                                                                                  |
| `make films`             | z katalogu głównego repo: renderuje wszystkie filmy do `src/filmy/`                                                                                                 |
| `make films FILMS="..."` | renderuje tylko filmy o podanych nazwach                                                                                                                            |

## Klawisze

| Klawisz               | Działanie                                                              |
| --------------------- | ---------------------------------------------------------------------- |
| strzałka prawo, pilot | następny krok albo slajd                                               |
| strzałka lewo         | krok wstecz, od razu w stanie końcowym, bez animacji                   |
| `S`                   | okno prezentera: notatki, zegar, plan czasu i podgląd następnego kroku |
| `F`                   | pełny ekran                                                            |
| `Esc`                 | przegląd slajdów                                                       |

## Układ katalogu

```text
src/slides/       slajdy, ich kolejność (index.js) i plan czasu (timing.js)
src/components/   gotowe klocki: wzory i napisy, powierzchnia 3D, mapa ciepła, film, rozmycie zdjęcia
src/lib/          narzędzia pod spodem: canvas, kroki, kolory, liczby, typografia, drgania własne
src/styles/       theme.css, jedyne miejsce z kolorami
src/filmy/        gotowe filmy WebM i dane do nich
src/zdjecia/      zdjęcie do slajdu rozmycie
filmy/            generator filmów w Pythonie
scripts/          zrzuty, porównanie z TRESC.md, PDF-y i kontrola stylu
```

## Dokumentacja

- [TRESC.md](TRESC.md) - treść każdego slajdu i tekst do powiedzenia, do edycji bez zaglądania w kod.
- [docs/conventions.md](docs/conventions.md) - jak napisać slajd i film, lista klocków, znaczenie kolorów.
- [docs/decisions.md](docs/decisions.md) - decyzje D-001 do D-010 z uzasadnieniem.
- [docs/pokaz.md](docs/pokaz.md) - próba z zegarem, test na rzutniku i dzień prezentacji.
