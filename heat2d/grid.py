import math
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from heat2d.model import HeaterInput, HeaterSettings, ScenarioSettings, SourceSettings
from heat2d.settings import HEATER_SIGMA_RATIO, PROBE_LAYOUT, SOURCE_PROBE_LABEL

_MIN_SHORT_SIDE_NODES = 2
# przy zadanym brzegu musi zostać choć jeden węzeł wnętrza
_MIN_SHORT_SIDE_NODES_DIRICHLET = 3


@dataclass(frozen=True)
class Grid:
    """Pole temperatury ma kształt `(len(x_m), len(y_m))`, więc pierwszy indeks biegnie wzdłuż osi x.
    `dirichlet` oznacza zadane 0 na brzegu."""

    x_m: np.ndarray
    y_m: np.ndarray
    weights_x: np.ndarray
    weights_y: np.ndarray
    dirichlet: bool

    @property
    def shape(self) -> tuple[int, int]:
        return (self.x_m.size, self.y_m.size)

    @property
    def spacing_x(self) -> float:
        return float(self.x_m[1] - self.x_m[0])

    @property
    def spacing_y(self) -> float:
        return float(self.y_m[1] - self.y_m[0])

    @cached_property
    def area_weights(self) -> np.ndarray:
        """Pole komórki każdego węzła w m^2. Liczone raz, bo sesja używa go w każdym kroku."""
        return np.outer(self.weights_x, self.weights_y)

    @cached_property
    def edge_lengths(self) -> np.ndarray:
        """Długość brzegu płytki przy każdym węźle: wnętrze ma 0, a róg dostaje udziały z obu krawędzi."""
        lengths = np.zeros(self.shape)
        lengths[0, :] += self.weights_y
        lengths[-1, :] += self.weights_y
        lengths[:, 0] += self.weights_x
        lengths[:, -1] += self.weights_x
        return lengths


@dataclass(frozen=True)
class ProbePoint:
    """Punkt kontrolny wykresu, czyli najbliższy węzeł siatki."""

    label: str
    index_x: int
    index_y: int


def build_grid(width_m: float, height_m: float, grid_nodes: int, dirichlet: bool) -> Grid:
    """Dłuższy bok dostaje `grid_nodes` węzłów, a krótszy tyle, żeby oczka były prawie kwadratowe."""
    minimum = _MIN_SHORT_SIDE_NODES_DIRICHLET if dirichlet else _MIN_SHORT_SIDE_NODES
    short_nodes = max(minimum, round((grid_nodes - 1) * min(width_m, height_m) / max(width_m, height_m)) + 1)
    nodes_x, nodes_y = (grid_nodes, short_nodes) if width_m >= height_m else (short_nodes, grid_nodes)
    x_m = np.linspace(0.0, width_m, nodes_x)
    y_m = np.linspace(0.0, height_m, nodes_y)
    return Grid(
        x_m=x_m, y_m=y_m, weights_x=trapezoid_weights(x_m), weights_y=trapezoid_weights(y_m), dirichlet=dirichlet
    )


def trapezoid_weights(coordinates: np.ndarray) -> np.ndarray:
    """Połowa odległości do każdego sąsiada, więc węzły na końcach mają pół oczka."""
    gaps = np.diff(coordinates)
    weights = np.zeros(coordinates.size)
    weights[:-1] += gaps / 2
    weights[1:] += gaps / 2
    return weights


def _nearest_node(coordinates: np.ndarray, value: float) -> int:
    return int(np.argmin(np.abs(coordinates - value)))


def source_distribution(grid: Grid, source: SourceSettings) -> np.ndarray:
    """Udział każdego węzła w mocy źródła, razem 1."""
    half = source.size_m / 2
    inside = np.outer(np.abs(grid.x_m - source.center_x_m) <= half, np.abs(grid.y_m - source.center_y_m) <= half)
    share = np.where(inside, grid.area_weights, 0.0)
    total = float(share.sum())
    if total > 0.0:
        return share / total
    # źródło zmieściło się między węzłami
    share[_nearest_node(grid.x_m, source.center_x_m), _nearest_node(grid.y_m, source.center_y_m)] = 1.0
    return share


def heater_power_w(grid: Grid, heater: HeaterInput, settings: HeaterSettings) -> np.ndarray:
    """Waga węzła to `exp(-r^2 / (2 sigma^2))` przycięte do koła nagrzewnicy. Suma wag obejmuje też punkty koła
    poza płytką, jakby siatka była nieskończona. Dzięki temu koło w całości na płytce oddaje pełną moc,
    a wystające tylko część."""
    power = np.zeros(grid.shape)
    if not heater.active:
        return power
    radius = settings.radius_m
    spacing_x, spacing_y = grid.spacing_x, grid.spacing_y
    index_x = np.arange(math.ceil((heater.x_m - radius) / spacing_x), math.floor((heater.x_m + radius) / spacing_x) + 1)
    index_y = np.arange(math.ceil((heater.y_m - radius) / spacing_y), math.floor((heater.y_m + radius) / spacing_y) + 1)
    squared = ((index_x * spacing_x - heater.x_m) ** 2)[:, None] + ((index_y * spacing_y - heater.y_m) ** 2)[None, :]
    sigma = HEATER_SIGMA_RATIO * radius
    weights = np.where(squared <= radius**2, np.exp(-squared / (2 * sigma**2)), 0.0)
    normalization = float(weights.sum()) * spacing_x * spacing_y
    # koło zmieściło się między węzłami
    if normalization == 0.0:
        nearest = (_nearest_node(grid.x_m, heater.x_m), _nearest_node(grid.y_m, heater.y_m))
        power[nearest] = settings.power_w * grid.area_weights[nearest] / (spacing_x * spacing_y)
        return power
    on_x = (index_x >= 0) & (index_x < grid.shape[0])
    on_y = (index_y >= 0) & (index_y < grid.shape[1])
    plate_x, plate_y = index_x[on_x], index_y[on_y]
    block = np.ix_(plate_x, plate_y)
    power[block] = settings.power_w * weights[np.ix_(on_x, on_y)] * grid.area_weights[block] / normalization
    return power


def initial_field(grid: Grid, scenario: ScenarioSettings) -> np.ndarray:
    if scenario.plate is None:
        field = np.outer(np.sin(math.pi * grid.x_m), np.sin(math.pi * grid.y_m))
        # sin(pi) w komputerze nie wychodzi dokładnie 0
        field[[0, -1], :] = 0.0
        field[:, [0, -1]] = 0.0
        return field
    return np.full(grid.shape, scenario.plate.initial_temperature_c)


def probe_points(grid: Grid, scenario: ScenarioSettings) -> tuple[ProbePoint, ...]:
    """Scenariusz akademicki nie ma punktów kontrolnych, bo jego wykres pokazuje błąd."""
    plate = scenario.plate
    if plate is None:
        return ()
    targets = [
        (label, fraction_x * plate.width_m, fraction_y * plate.height_m)
        for label, fraction_x, fraction_y in PROBE_LAYOUT
    ]
    if scenario.source is not None:
        targets.append((SOURCE_PROBE_LABEL, scenario.source.center_x_m, scenario.source.center_y_m))
    return tuple(
        ProbePoint(label, _nearest_node(grid.x_m, x_m), _nearest_node(grid.y_m, y_m)) for label, x_m, y_m in targets
    )
