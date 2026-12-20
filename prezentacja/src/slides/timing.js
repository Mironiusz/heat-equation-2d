// Sekundy na slajd. Najpierw zmieniamy `TRESC.md`, a potem ten plik. Zgodność sprawdza `npm run snapshots`.
export const TIMING = {
  tytul: 25,
  pytanie: 50,
  fourier: 65,
  sasiedzi: 85,
  'dwa-wymiary': 40,
  rozmycie: 50,
  odleglosc: 50,
  materialy: 60,
  plytka: 60,
  bilans: 60,
  aplikacja: 60,
  wentylator: 50,
  pisanie: 60,
  laminat: 60,
  'pod-spodem': 80,
  koniec: 30,
};

/** Zapis "2:15" z liczby sekund. */
export function clock(seconds) {
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
}
