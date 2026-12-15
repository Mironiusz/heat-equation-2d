"""Reguły domenowe symulacji: granice parametrów, profil źródła, licznik kroków, błąd, energia, bilans mocy, skale kolorów i nagrzewnica.

Funkcje nie robią I/O i nie trzymają stanu, decydują wyłącznie na podstawie rekordów domenowych.
"""

import math
from dataclasses import replace

import numpy as np

from heat2d.heat2d_config import (
    AUTO_COLOR_SPAN_MIN,
    BIOT_LIMIT,
    COLOR_SPAN_MIN_K,
    HEAT_TRANSFER_MAX_W_M2K,
    HEATER_SCENARIOS,
    SOURCE_SIZE_RANGE,
)
from heat2d.heat2d_records import (
    ColorRange,
    ErrorNorms,
    FrameResult,
    Grid,
    Material,
    PlateCoefficients,
    PlateSettings,
    PowerBalance,
    ScenarioKind,
    SourceProfile,
    SourceSettings,
)

_STEP_ROUNDING_TOLERANCE = 1e-9


def resolve_heat_transfer_max(material: Material, thickness_m: float) -> float:
    """Zwraca największy dopuszczalny współczynnik przejmowania ciepła dla materiału i grubości.

    Górna granica to mniejsza z wartości: stały limit suwaka albo granica Biota `BIOT_LIMIT * k_poprzek / d`,
    powyżej której model cienkiej płytki przestaje być ważny.
    """
    return min(HEAT_TRANSFER_MAX_W_M2K, BIOT_LIMIT * material.conductivity_through.value / thickness_m)


def resolve_source_in_plate(source: SourceSettings, plate: PlateSettings) -> SourceSettings:
    """Dociąga kwadratowe źródło tak, żeby w całości leżało na płytce.

    Bok jest obcinany do `min(górna granica suwaka, szerokość, wysokość)`, a środek do przedziału
    `[bok / 2, wymiar - bok / 2]` w każdym kierunku. Źródło, które już leży na płytce, wraca bez zmian.
    """
    size = min(source.size_m, SOURCE_SIZE_RANGE.high, plate.width_m, plate.height_m)
    half = size / 2
    center_x = min(max(source.center_x_m, half), plate.width_m - half)
    center_y = min(max(source.center_y_m, half), plate.height_m - half)
    return replace(source, size_m=size, center_x_m=center_x, center_y_m=center_y)


def resolve_source_power_w(source: SourceSettings, time_s: float) -> float:
    """Zwraca moc źródła elementu w chwili `time_s`.

    Profil stały daje zawsze pełną moc. Profil cykliczny daje pełną moc w pierwszych `cycle_on_s` sekundach
    każdego okresu `cycle_on_s + cycle_off_s` i zero w pozostałej części okresu.
    """
    if source.profile == SourceProfile.CONSTANT:
        return source.power_w
    period = source.cycle_on_s + source.cycle_off_s
    return source.power_w if math.fmod(time_s, period) < source.cycle_on_s else 0.0


def resolve_steps_for_frame(time_debt: float, tempo: float, time_step: float) -> tuple[int, float]:
    """Liczy, ile kroków czasu wykonać w tej klatce, i nowy dług czasu przenoszony na następną klatkę.

    Każda klatka przesuwa czas o `tempo`. Wykonuje się tyle pełnych kroków `time_step`, ile mieści się w długu
    z poprzednich klatek plus `tempo`, z tolerancją `1e-9 * time_step` na błąd zaokrąglenia. Ułamek kroku,
    który się nie zmieścił, przechodzi na następną klatkę, więc średnio czas płynie dokładnie z tempem.
    """
    available = time_debt + tempo
    steps = math.floor(available / time_step + _STEP_ROUNDING_TOLERANCE)
    return steps, available - steps * time_step


def resolve_exact_academic(grid: Grid, time: float) -> np.ndarray:
    """Zwraca rozwiązanie dokładne scenariusza akademickiego `exp(-2 * pi^2 * t) * sin(pi * x) * sin(pi * y)` na węzłach siatki."""
    decay = math.exp(-2.0 * math.pi**2 * time)
    return decay * np.outer(np.sin(math.pi * grid.x_m), np.sin(math.pi * grid.y_m))


def resolve_error_norms(field: np.ndarray, exact: np.ndarray) -> ErrorNorms:
    """Liczy błąd maksymalny i średniokwadratowy pola akademickiego względem rozwiązania dokładnego.

    Oba pola obejmują całą siatkę, ale błąd jest liczony tylko po węzłach wnętrza, które liczy solver.
    Węzły brzegowe mają zadaną wartość 0 i nie niosą błędu metody, a ich doliczenie rozcieńczałoby RMS zależnie od siatki.
    """
    difference = field[1:-1, 1:-1] - exact[1:-1, 1:-1]
    return ErrorNorms(max_abs=float(np.max(np.abs(difference))), rms=float(np.sqrt(np.mean(difference**2))))


def resolve_plate_energy_j(field: np.ndarray, grid: Grid, coefficients: PlateCoefficients) -> float:
    """Zwraca energię cieplną płytki `C * suma(w * u)` liczoną względem 0 stopni C, w J."""
    return coefficients.heat_capacity * float(np.vdot(grid.area_weights, field))


def resolve_heat_loss_split_w(field: np.ndarray, grid: Grid, coefficients: PlateCoefficients) -> tuple[float, float]:
    """Zwraca moc oddawaną do otoczenia osobno przez obie powierzchnie i przez krawędzie płytki, w W.

    Ujście przez powierzchnie to `suma(2h * w * (u - T_ot))`, a przez krawędzie `suma(h d * l * (u - T_ot))` po wszystkich węzłach.
    """
    excess = field - coefficients.ambient_c
    surface = coefficients.surface_loss * float(np.vdot(grid.area_weights, excess))
    edges = coefficients.edge_loss * float(np.vdot(grid.edge_lengths, excess))
    return surface, edges


def resolve_heat_loss_w(field: np.ndarray, grid: Grid, coefficients: PlateCoefficients) -> float:
    """Zwraca moc oddawaną do otoczenia przez obie powierzchnie i krawędzie płytki razem, w W."""
    surface, edges = resolve_heat_loss_split_w(field, grid, coefficients)
    return surface + edges


def resolve_power_balance(frame: FrameResult) -> PowerBalance | None:
    """Zwraca moce średnie klatki: ciepło jej kroków podzielone przez ich czas `steps * dt`.

    `energy_rate_w` to różnica energii płytki na końcu i na początku klatki przez ten sam czas, a obie energie
    są liczone tymi samymi współczynnikami, więc zmiana materiału albo grubości na żywo nie daje skoku.
    Klatka bez kroków (pauza, odświeżenie po restarcie, tempo mniejsze od kroku czasu) nie ma punktu bilansu i daje `None`.
    """
    if frame.steps == 0:
        return None
    duration = frame.duration_s
    return PowerBalance(
        time=frame.time,
        supplied_w=frame.energy_supplied_j / duration,
        source_w=frame.heat_source_j / duration,
        heater_w=frame.heat_heater_j / duration,
        lost_w=frame.energy_lost_j / duration,
        surface_w=frame.heat_surface_j / duration,
        edges_w=frame.heat_edges_j / duration,
        energy_rate_w=(frame.energy_j - frame.energy_start_j) / duration,
    )


def resolve_over_limit(max_temperature_c: float, material: Material) -> bool:
    """Sprawdza, czy najwyższa temperatura płytki przekracza temperaturę graniczną materiału."""
    return max_temperature_c > material.temperature_limit_c.value


def resolve_fixed_color_range(previous: ColorRange | None, field: np.ndarray, ambient_c: float, initial_c: float) -> ColorRange:
    """Wyznacza stałą skalę kolorów, która nigdy się nie zawęża.

    Przy starcie (`previous is None`) zakres obejmuje temperaturę otoczenia, temperaturę początkową i bieżące pole.
    Potem zakres tylko się rozszerza: w górę przy wyższej temperaturze, w dół przy płytce albo otoczeniu chłodniejszym
    od dotychczasowego minimum. Rozpiętość jest zawsze co najmniej `COLOR_SPAN_MIN_K`, poszerzana w górę od dolnej granicy.
    """
    field_low = float(np.min(field))
    field_high = float(np.max(field))
    if previous is None:
        low = min(ambient_c, initial_c, field_low)
        high = max(ambient_c, initial_c, field_high)
    else:
        low = min(previous.low, ambient_c, field_low)
        high = max(previous.high, ambient_c, field_high)
    return ColorRange(low, max(high, low + COLOR_SPAN_MIN_K))


def resolve_auto_color_range(field: np.ndarray) -> ColorRange:
    """Wyznacza automatyczną skalę kolorów z minimum i maksimum bieżącego pola.

    Gdy rozpiętość jest mniejsza od `AUTO_COLOR_SPAN_MIN` (pole prawie jednorodne), zakres jest symetrycznie
    poszerzany wokół środka do tej rozpiętości, bo zerowej rozpiętości nie da się narysować.
    """
    low = float(np.min(field))
    high = float(np.max(field))
    if high - low >= AUTO_COLOR_SPAN_MIN:
        return ColorRange(low, high)
    middle = (low + high) / 2
    return ColorRange(middle - AUTO_COLOR_SPAN_MIN / 2, middle + AUTO_COLOR_SPAN_MIN / 2)


def resolve_heater_mode(previous_mode: bool, old_kind: ScenarioKind | None, new_kind: ScenarioKind) -> bool:
    """Rozstrzyga, czy tryb nagrzewnicy jest włączony po przejściu ze scenariusza `old_kind` do `new_kind`.

    Scenariusz bez nagrzewnicy (akademicki) zawsze ją wyłącza. Wejście do płytki do grzania włącza tryb,
    a wyjście z niej do innego scenariusza wyłącza. Pozostałe przejścia zachowują poprzedni stan.
    `old_kind is None` oznacza start aplikacji.
    """
    if new_kind not in HEATER_SCENARIOS:
        return False
    if new_kind == ScenarioKind.HEATING_PLATE and old_kind != ScenarioKind.HEATING_PLATE:
        return True
    if old_kind == ScenarioKind.HEATING_PLATE and new_kind != ScenarioKind.HEATING_PLATE:
        return False
    return previous_mode
