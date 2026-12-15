# Przygotowanie do pokazu

Stan dokumentu: 2026-12-15

## Pliki na pendrive

`npm run build`, a po nim `npm run pdf`. Build czyści `dist/`, więc PDF-y trzeba robić po każdym buildzie.

| Plik                             | Do czego                                                            |
| -------------------------------- | ------------------------------------------------------------------- |
| `index.html`                     | prezentacja                                                         |
| `rownanie-ciepla-2d-kroki.pdf`   | zapas na awarię przeglądarki: strona na każde kliknięcie, bez ruchu |
| `rownanie-ciepla-2d-notatki.pdf` | do ćwiczenia bez komputera: slajd, a po nim notatki i czas          |
| `rownanie-ciepla-2d.pdf`         | do rozesłania: każdy slajd w stanie końcowym                        |

## Próba z zegarem

1. Otwórz `dist/index.html?proba`. Adres z `?proba` mierzy czas każdego slajdu.
2. Naciśnij `S`. Okno prezentera pokazuje w polu "Pacing", ile zostało do planowanego końca slajdu.
3. Po próbie otwórz konsolę (`F12`) w oknie prezentacji i wpisz `__proba()`. Wynik to gotowe wpisy do `src/slides/timing.js`, zaokrąglone do 15 s.
4. Przed następną próbą wpisz `__proba.reset()`, bo czasy się sumują.

## Na sali

- Ciemne tło bywa słabo widoczne na słabym rzutniku. Sprawdź z ostatniego rzędu najmniejsze napisy i ciemny dół skali inferno.
- Slajdy mają 16:9. Na innym ekranie pojawią się pasy, nic nie zostanie ucięte.
- Na komputerze sali otwórz slajd z powierzchnią 3D i slajd z filmem. Pierwszy wymaga WebGL 2, drugi WebM.
- Prezentacja na rzutniku w pełnym ekranie (`F`), okno prezentera (`S`) na laptopie. Jeśli przeglądarka zablokuje okno, zezwól na wyskakujące okna.
- Powiększenie przeglądarki 100% (`Ctrl+0`).
