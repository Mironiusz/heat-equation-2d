"""Fizyka płytki: współczynniki równania, granica Biota, moc źródła, energia, straty, bilans mocy i błąd."""

import math
from dataclasses import dataclass, replace

import numpy as np

from heat2d.grid import Grid
from heat2d.model import ErrorNorms, FrameResult, Material, PlateSettings, PowerBalance, SourceSettings
from heat2d.settings import BIOT_LIMIT, HEAT_TRANSFER_MAX_W_M2K, SOURCE_SIZE_RANGE, SourceProfile


@dataclass(frozen=True)
class PlateCoefficients:
    """Współczynniki równania węzłowego cienkiej płytki.

    `heat_capacity` = rho * c * d [J/(m^2 K)], `conductance` = k * d [W/K], `surface_loss` = 2 * h [W/(m^2 K)],
    `edge_loss` = h * d [W/(m K)], `ambient_c` = temperatura otoczenia. Dla scenariusza akademickiego (1, 1, 0, 0, 0).
    """

    heat_capacity: float
    conductance: float
    surface_loss: float
    edge_loss: float
    ambient_c: float


def build_plate_coefficients(material: Material, plate: PlateSettings) -> PlateCoefficients:
    """Składa współczynniki równania węzłowego cienkiej płytki z materiału i ustawień płytki."""
    return PlateCoefficients(
        heat_capacity=material.density.value * material.specific_heat.value * plate.thickness_m,
        conductance=material.conductivity.value * plate.thickness_m,
        surface_loss=2.0 * plate.heat_transfer_w_m2k,
        edge_loss=plate.heat_transfer_w_m2k * plate.thickness_m,
        ambient_c=plate.ambient_temperature_c,
    )


def build_academic_coefficients() -> PlateCoefficients:
    """Zwraca współczynniki bezwymiarowego scenariusza akademickiego: `u_t = u_xx + u_yy` bez ujścia ciepła."""
    return PlateCoefficients(heat_capacity=1.0, conductance=1.0, surface_loss=0.0, edge_loss=0.0, ambient_c=0.0)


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
