/**
 * Plan czasu: sekundy na slajd, po id. Po próbie z zegarem (`?proba`) poprawiamy liczby tylko tutaj.
 * Widok prezentera (S) pokazuje na tej podstawie, czy mówimy za wolno, a notatki podają docelową
 * godzinę końca slajdu. `npm run snapshots` zgłasza slajd bez czasu jako błąd i wypisuje sumę.
 */
export const TIMING = {
  'przyklad-film-w-tle': 15,
  'przyklad-wzory': 20,
  'przyklad-wykres': 20,
  'przyklad-powierzchnia': 30,
  'przyklad-film-na-klik': 20,
};

/** Zapis "2:15" z liczby sekund. */
export function clock(seconds) {
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
}
