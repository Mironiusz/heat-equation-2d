import math
from dataclasses import dataclass, replace

import numpy as np

from heat2d.grid import Grid
from heat2d.model import ErrorNorms, FrameResult, Material, PlateSettings, PowerBalance, SourceSettings
from heat2d.settings import BIOT_LIMIT, SLIDERS, Range, SettingKey, SourceProfile


@dataclass(frozen=True)
class PlateCoefficients:
    """Współczynniki równania cienkiej płytki dla jednego węzła."""

    heat_capacity: float  # rho * c * d [J/(m^2 K)]
    conductance: float  # k * d [W/K]
    surface_loss: float  # 2 * h [W/(m^2 K)], bo są dwie powierzchnie
    edge_loss: float  # h * d [W/(m K)]
    ambient_c: float


def plate_coefficients(material: Material, plate: PlateSettings) -> PlateCoefficients:
    return PlateCoefficients(
        heat_capacity=material.density * material.specific_heat * plate.thickness_m,
        conductance=material.conductivity * plate.thickness_m,
        surface_loss=2.0 * plate.heat_transfer_w_m2k,
        edge_loss=plate.heat_transfer_w_m2k * plate.thickness_m,
        ambient_c=plate.ambient_temperature_c,
    )


# bezwymiarowe u_t = u_xx + u_yy bez ujścia ciepła
ACADEMIC_COEFFICIENTS = PlateCoefficients(
    heat_capacity=1.0, conductance=1.0, surface_loss=0.0, edge_loss=0.0, ambient_c=0.0
)


def max_heat_transfer(material: Material, thickness_m: float) -> float:
    """Góra suwaka `h` albo granica Biota, powyżej której model cienkiej płytki przestaje być ważny."""
    biot_limit = BIOT_LIMIT * material.conductivity_through / thickness_m
    return min(SLIDERS[SettingKey.HEAT_TRANSFER].high, biot_limit)


def max_source_size(plate: PlateSettings) -> float:
    return min(SLIDERS[SettingKey.SOURCE_SIZE].high, plate.width_m, plate.height_m)


def source_center_range(size_m: float, side_m: float) -> Range:
    """Położenia środka wzdłuż boku `side_m`, przy których źródło nie wystaje poza płytkę."""
    return Range(size_m / 2, side_m - size_m / 2)


def fit_source_to_plate(source: SourceSettings, plate: PlateSettings) -> SourceSettings:
    size = min(source.size_m, max_source_size(plate))
    return replace(
        source,
        size_m=size,
        center_x_m=source_center_range(size, plate.width_m).clip(source.center_x_m),
        center_y_m=source_center_range(size, plate.height_m).clip(source.center_y_m),
    )


def source_power_w(source: SourceSettings, time_s: float) -> float:
    """W cyklu najpierw jest `cycle_on_s` sekund pełnej mocy, a potem `cycle_off_s` sekund przerwy."""
    if source.profile == SourceProfile.CONSTANT:
        return source.power_w
    period = source.cycle_on_s + source.cycle_off_s
    return source.power_w if math.fmod(time_s, period) < source.cycle_on_s else 0.0


def exact_academic_field(grid: Grid, time: float) -> np.ndarray:
    """Rozwiązanie dokładne `exp(-2 pi^2 t) sin(pi x) sin(pi y)`."""
    decay = math.exp(-2.0 * math.pi**2 * time)
    return decay * np.outer(np.sin(math.pi * grid.x_m), np.sin(math.pi * grid.y_m))


def error_norms(field: np.ndarray, exact: np.ndarray) -> ErrorNorms:
    """Błąd tylko z węzłów wnętrza. Na brzegu zadane jest 0, więc węzły brzegowe zaniżałyby RMS."""
    difference = field[1:-1, 1:-1] - exact[1:-1, 1:-1]
    return ErrorNorms(max_abs=float(np.max(np.abs(difference))), rms=float(np.sqrt(np.mean(difference**2))))


def plate_energy_j(field: np.ndarray, grid: Grid, coefficients: PlateCoefficients) -> float:
    """Energia liczona od 0 stopni C."""
    return coefficients.heat_capacity * float(np.vdot(grid.area_weights, field))


def surface_and_edge_loss_w(field: np.ndarray, grid: Grid, coefficients: PlateCoefficients) -> tuple[float, float]:
    """Moc oddawana do otoczenia, ujemna, gdy płytka jest od niego chłodniejsza."""
    excess = field - coefficients.ambient_c
    surface = coefficients.surface_loss * float(np.vdot(grid.area_weights, excess))
    edges = coefficients.edge_loss * float(np.vdot(grid.edge_lengths, excess))
    return surface, edges


def power_balance(frame: FrameResult) -> PowerBalance | None:
    """`None` dla klatki bez kroków, np. w pauzie. Obie energie klatki są liczone tymi samymi współczynnikami,
    więc zmiana materiału na żywo nie daje skoku `dE/dt`."""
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


def is_over_limit(max_temperature_c: float, material: Material) -> bool:
    return max_temperature_c > material.temperature_limit_c
