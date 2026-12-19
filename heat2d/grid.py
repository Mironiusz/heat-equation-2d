"""Siatka płytki i wielkości na jej węzłach: pole startowe, rozkłady mocy źródła i nagrzewnicy, punkty kontrolne."""

import math
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from heat2d.model import HeaterInput, HeaterSettings, ScenarioSettings, SourceSettings
from heat2d.settings import HEATER_SIGMA_RATIO, PROBE_LAYOUT, SOURCE_PROBE_LABEL

_MIN_SHORT_SIDE_NODES = 2
_MIN_SHORT_SIDE_NODES_DIRICHLET = 3


@dataclass(frozen=True)
class Grid:
    """Prostokątna siatka węzłów z wagami trapezowymi 1D w obu kierunkach.

    Pole temperatury ma kształt `(len(x_m), len(y_m))`, pierwszy indeks biegnie wzdłuż osi x.
    `dirichlet` oznacza zadaną temperaturę 0 na brzegu (scenariusz akademicki).
    """

    x_m: np.ndarray
    y_m: np.ndarray
    weights_x: np.ndarray
    weights_y: np.ndarray
    dirichlet: bool

    @property
    def shape(self) -> tuple[int, int]:
        """Kształt pola temperatury na tej siatce."""
        return (self.x_m.size, self.y_m.size)

    @property
    def spacing_x(self) -> float:
        """Odległość między sąsiednimi węzłami wzdłuż osi x."""
        return float(self.x_m[1] - self.x_m[0])

    @property
    def spacing_y(self) -> float:
        """Odległość między sąsiednimi węzłami wzdłuż osi y."""
        return float(self.y_m[1] - self.y_m[0])

    @cached_property
    def area_weights(self) -> np.ndarray:
        """Pole komórki przypisanej każdemu węzłowi (iloczyn wag trapezowych), w m^2.

        Liczone raz na siatkę, bo sesja używa go w każdym kroku czasu.
        """
        return np.outer(self.weights_x, self.weights_y)

    @cached_property
    def edge_lengths(self) -> np.ndarray:
        """Długość brzegu płytki przypisana każdemu węzłowi, w m.

        Węzły wnętrza mają 0, węzły krawędzi połowę odległości do sąsiadów wzdłuż krawędzi,
        a róg dostaje sumę udziałów z obu krawędzi, które się w nim spotykają. Liczone raz na siatkę.
        """
        lengths = np.zeros(self.shape)
        lengths[0, :] += self.weights_y
        lengths[-1, :] += self.weights_y
        lengths[:, 0] += self.weights_x
        lengths[:, -1] += self.weights_x
        return lengths


@dataclass(frozen=True)
class ProbePoint:
    """Punkt kontrolny wykresu w czasie: opis i indeksy najbliższego węzła siatki."""

    label: str
    index_x: int
    index_y: int


def build_grid(width_m: float, height_m: float, grid_nodes: int, dirichlet: bool) -> Grid:
    """Buduje siatkę węzłów płytki `width_m x height_m` z prawie kwadratowymi oczkami.

    Dłuższy bok dostaje `grid_nodes` węzłów, a krótszy `round((grid_nodes - 1) * krótszy / dłuższy) + 1`,
    ale nie mniej niż 2 (3 przy warunku Dirichleta, żeby zostało choć jedno wnętrze). Węzły leżą na krawędziach płytki.
    """
    minimum = _MIN_SHORT_SIDE_NODES_DIRICHLET if dirichlet else _MIN_SHORT_SIDE_NODES
    short_nodes = max(minimum, round((grid_nodes - 1) * min(width_m, height_m) / max(width_m, height_m)) + 1)
    nodes_x, nodes_y = (grid_nodes, short_nodes) if width_m >= height_m else (short_nodes, grid_nodes)
    x_m = np.linspace(0.0, width_m, nodes_x)
    y_m = np.linspace(0.0, height_m, nodes_y)
    return Grid(x_m=x_m, y_m=y_m, weights_x=_build_trapezoid_weights(x_m), weights_y=_build_trapezoid_weights(y_m), dirichlet=dirichlet)


def _build_trapezoid_weights(coordinates: np.ndarray) -> np.ndarray:
    """Zwraca wagi trapezowe węzłów: połowę odległości do każdego sąsiada, więc węzły końcowe mają pół oczka."""
    gaps = np.diff(coordinates)
    weights = np.zeros(coordinates.size)
    weights[:-1] += gaps / 2
    weights[1:] += gaps / 2
    return weights


def _build_nearest_index(coordinates: np.ndarray, value: float) -> int:
    """Zwraca indeks węzła najbliższego podanej współrzędnej."""
    return int(np.argmin(np.abs(coordinates - value)))


def build_source_distribution(grid: Grid, source: SourceSettings) -> np.ndarray:
    """Zwraca udział mocy źródła w każdym węźle, sumujący się dokładnie do 1.

    Moc dostają węzły leżące w kwadracie źródła, proporcjonalnie do pola swojej komórki. Gdy w kwadracie
    nie ma żadnego węzła, całość trafia do węzła najbliższego środkowi źródła.
    """
    half = source.size_m / 2
    inside = np.outer(np.abs(grid.x_m - source.center_x_m) <= half, np.abs(grid.y_m - source.center_y_m) <= half)
    share = np.where(inside, grid.area_weights, 0.0)
    total = float(share.sum())
    if total > 0.0:
        return share / total
    share[_build_nearest_index(grid.x_m, source.center_x_m), _build_nearest_index(grid.y_m, source.center_y_m)] = 1.0
    return share


def build_heater_power(grid: Grid, heater: HeaterInput, settings: HeaterSettings) -> np.ndarray:
    """Zwraca moc nagrzewnicy w W przypadającą na każdy węzeł płytki.

    Waga punktu to Gauss `g = exp(-r^2 / (2 * sigma^2))` przycięty do koła `r <= R`, `sigma = HEATER_SIGMA_RATIO * R`.
    Normalizacja to suma `g * dx * dy` po wszystkich punktach nieskończonej siatki o kroku płytki leżących w kole,
    więc węzeł płytki dostaje `P * g * pole_komórki / normalizacja`. Koło w całości na płytce oddaje dokładnie `P`,
    a koło wystające poza płytkę oddaje płytce tylko jej część. Gdy w kole nie ma żadnego punktu siatki,
    najbliższy węzeł dostaje `P * pole_komórki / (dx * dy)`. Nieaktywna nagrzewnica daje same zera.
    """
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
    if normalization == 0.0:
        nearest = (_build_nearest_index(grid.x_m, heater.x_m), _build_nearest_index(grid.y_m, heater.y_m))
        power[nearest] = settings.power_w * grid.area_weights[nearest] / (spacing_x * spacing_y)
        return power
    on_x = (index_x >= 0) & (index_x < grid.shape[0])
    on_y = (index_y >= 0) & (index_y < grid.shape[1])
    plate_x, plate_y = index_x[on_x], index_y[on_y]
    block = np.ix_(plate_x, plate_y)
    power[block] = settings.power_w * weights[np.ix_(on_x, on_y)] * grid.area_weights[block] / normalization
    return power


def build_initial_field(grid: Grid, scenario: ScenarioSettings) -> np.ndarray:
    """Buduje pole temperatury na starcie scenariusza.

    Scenariusz akademicki (bez płytki) startuje od `sin(pi * x) * sin(pi * y)` z zerami na brzegu,
    a scenariusze SI od jednorodnej temperatury początkowej płytki.
    """
    if scenario.plate is None:
        field = np.outer(np.sin(math.pi * grid.x_m), np.sin(math.pi * grid.y_m))
        field[[0, -1], :] = 0.0
        field[:, [0, -1]] = 0.0
        return field
    return np.full(grid.shape, scenario.plate.initial_temperature_c)


def build_probe_points(grid: Grid, scenario: ScenarioSettings) -> tuple[ProbePoint, ...]:
    """Zwraca punkty kontrolne jako najbliższe węzły do punktów z `PROBE_LAYOUT`, a w elemencie także do środka źródła.

    Scenariusz akademicki nie ma punktów kontrolnych, bo jego wykres pokazuje błąd.
    """
    plate = scenario.plate
    if plate is None:
        return ()
    targets = [(label, fraction_x * plate.width_m, fraction_y * plate.height_m) for label, fraction_x, fraction_y in PROBE_LAYOUT]
    if scenario.source is not None:
        targets.append((SOURCE_PROBE_LABEL, scenario.source.center_x_m, scenario.source.center_y_m))
    return tuple(ProbePoint(label, _build_nearest_index(grid.x_m, x_m), _build_nearest_index(grid.y_m, y_m)) for label, x_m, y_m in targets)
