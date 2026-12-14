# Seed: Bilans mocy na żywo

Źródło: rozmowa z użytkownikiem
Data: 2026-12-14

## Treść dosłowna

Bilans mocy na żywo, przygotuj seed

## Kontekst z rozmowy

Użytkownik wybrał ten pomysł z listy rozszerzeń zaproponowanej przez agenta. Opis pomysłu w brzmieniu agenta, bez decyzji użytkownika co do szczegółów:

> Bilans mocy na żywo. `FrameResult` ma już `energy_j`, `energy_supplied_j` i `energy_lost_j`, ale GUI ich nie pokazuje, korzystają z nich tylko testy. Wystarczy wykres "moc dostarczona i oddana (przez powierzchnie i przez krawędzie)". W elemencie z grzaniem byłoby wtedy widać, jak krzywe się schodzą, czyli równowagę z kryterium 7 na ekranie zamiast tylko w teście.

W tej samej propozycji agent zalecił połączenie bilansu z liczbami charakterystycznymi w pasku stanu: dyfuzyjnością, czasem wyrównania `L^2 / alpha`, stałą stygnięcia `rho * c * d / (2 * h)`, liczbą Biota i liczbą Fouriera `alpha * t / L^2`. Użytkownik wybrał sam bilans mocy, więc liczby charakterystyczne nie wchodzą do tego seeda.

## Związek z pierwotnym projektem

- Cel z `plans/rownanie-ciepla-2d/PRD.md`: zrozumieć i pokazać, jak ciepło rozchodzi się w płytce, oglądając i sterując symulacją na żywo, z weryfikacją poprawności.
- Bilans energii jest już wymaganiem weryfikacji (kryteria akceptacji 6 i 7 w tym PRD), ale sprawdzają go tylko testy automatyczne, a w oknie aplikacji go nie widać.

## Fakty z repozytorium (2026-12-14)

- `FrameResult` w `heat2d/heat2d_records.py` ma pola `energy_j`, `energy_supplied_j` i `energy_lost_j`. W scenariuszu akademickim wszystkie są równe 0. `energy_supplied_j` i `energy_lost_j` dotyczą tylko kroków policzonych w danej klatce.
- `SimulationSession.advance_frame` w `heat2d/heat2d_logic.py` sumuje ciepło dostarczone (źródło elementu plus nagrzewnica) i oddane trapezem w czasie, tak jak liczy je metoda Cranka-Nicolsona. Moc nagrzewnicy to suma po węzłach płytki, więc obejmuje tylko część koła leżącą na płytce.
- `resolve_heat_loss_w` w `heat2d/heat2d_helpers/heat2d_helpers_domain.py` liczy osobno ujście przez powierzchnie i przez krawędzie, ale zwraca tylko ich sumę. Podziału na powierzchnie i krawędzie nie ma dziś w `FrameResult`.
- Kod okna w `heat2d/heat2d_gui/` nie odwołuje się do żadnego pola energii. Pasek stanu pokazuje ostrzeżenie, czas, kroki na klatkę, FPS i maksimum temperatury.
- Bilans sprawdzają testy `test_energy_balance_holds_with_active_heater` i `test_element_reaches_power_balance_at_constant_power` w `tests/heat2d/test_heat2d_cases.py` oraz `test_energy_and_heat_loss` w `tests/heat2d/test_heat2d_domain_units.py`.
- Wykres w czasie (`TimePlotPanel` w `heat2d/heat2d_gui/heat2d_gui_panels.py`) pokazuje w scenariuszach SI punkty kontrolne, a w akademickim błąd. Okno ma trzy panele, każdy włączany checkboxem.
