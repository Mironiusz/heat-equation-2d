"""Model domenowy symulacji równania ciepła w 2D.

Wszystkie wielkości wewnątrz rekordów są w SI (m, s, W, J), a temperatury w stopniach Celsjusza.
Scenariusz akademicki jest bezwymiarowy i używa tych samych rekordów z jednostkami umownymi.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum, auto
from functools import cached_property

import numpy as np


class ScenarioKind(StrEnum):
    """Rodzaj scenariusza symulacji, wartość jest kluczem sekcji w pliku konfiguracyjnym."""

    ACADEMIC = "academic"
    COOLING = "cooling"
    HEATED_ELEMENT = "heated_element"
    HEATING_PLATE = "heating_plate"


class SourceProfile(StrEnum):
    """Profil mocy źródła elementu: stała moc albo cykl włącz/wyłącz."""

    CONSTANT = "constant"
    CYCLE = "cycle"


class LimitKind(StrEnum):
    """Rodzaj temperatury granicznej materiału: topnienie dla metali, zeszklenie dla laminatu."""

    MELTING = "topnienie"
    GLASS_TRANSITION = "zeszklenie"


class ColorScaleMode(StrEnum):
    """Tryb skali kolorów mapy ciepła i wysokości powierzchni 3D."""

    FIXED = "stala"
    AUTO = "automatyczna"


class BalanceCurve(StrEnum):
    """Krzywa wykresu bilansu mocy, kolejność wyliczenia to kolejność checkboxów, legendy i etykiety wartości."""

    SUPPLIED = "supplied"
    SOURCE = "source"
    HEATER = "heater"
    LOST = "lost"
    SURFACE = "surface"
    EDGES = "edges"
    ENERGY_RATE = "energy_rate"


class ChangeEffect(StrEnum):
    """Skutek zmiany ustawienia: restart symulacji, zmiana na żywo albo zmiana od następnego startu."""

    RESTART = auto()
    LIVE = auto()
    NEXT_START = auto()


class SettingKey(StrEnum):
    """Ustawienie, które użytkownik może zmienić w trakcie animacji."""

    SCENARIO = auto()
    MATERIAL = auto()
    GRID_NODES = auto()
    TIME_STEP = auto()
    TEMPO = auto()
    PLATE_WIDTH = auto()
    PLATE_HEIGHT = auto()
    THICKNESS = auto()
    INITIAL_TEMPERATURE = auto()
    AMBIENT_TEMPERATURE = auto()
    HEAT_TRANSFER = auto()
    SOURCE_PROFILE = auto()
    SOURCE_POWER = auto()
    SOURCE_SIZE = auto()
    SOURCE_CENTER_X = auto()
    SOURCE_CENTER_Y = auto()
    CYCLE_ON = auto()
    CYCLE_OFF = auto()
    HEATER_POWER = auto()
    HEATER_RADIUS = auto()


@dataclass(frozen=True)
class SliderRange:
    """Zakres suwaka: dolna i górna granica oraz informacja, czy suwak działa w skali logarytmicznej."""

    low: float
    high: float
    log_scale: bool


@dataclass(frozen=True)
class SourcedValue:
    """Wartość stałej materiałowej razem ze źródłem, z którego pochodzi."""

    value: float
    source: str


@dataclass(frozen=True)
class Material:
    """Materiał płytki: stałe fizyczne i temperatura graniczna, każda ze źródłem.

    `conductivity` to przewodność w płaszczyźnie płytki, a `conductivity_through` w poprzek płytki,
    używana tylko do liczby Biota.
    """

    key: str
    name: str
    limit_kind: LimitKind
    density: SourcedValue
    specific_heat: SourcedValue
    conductivity: SourcedValue
    conductivity_through: SourcedValue
    temperature_limit_c: SourcedValue


@dataclass(frozen=True)
class PlateSettings:
    """Ustawienia płytki w scenariuszu SI."""

    material_key: str
    width_m: float
    height_m: float
    thickness_m: float
    initial_temperature_c: float
    ambient_temperature_c: float
    heat_transfer_w_m2k: float


@dataclass(frozen=True)
class SourceSettings:
    """Ustawienia kwadratowego źródła ciepła elementu: moc, profil, bok, środek i czasy cyklu."""

    power_w: float
    profile: SourceProfile
    size_m: float
    center_x_m: float
    center_y_m: float
    cycle_on_s: float
    cycle_off_s: float


@dataclass(frozen=True)
class ScenarioSettings:
    """Ustawienia jednego scenariusza.

    `plate` jest `None` tylko w scenariuszu akademickim, a `source` jest ustawione tylko w elemencie z grzaniem.
    """

    kind: ScenarioKind
    grid_nodes: int
    time_step: float
    tempo: float
    plate: PlateSettings | None
    source: SourceSettings | None


@dataclass(frozen=True)
class HeaterSettings:
    """Ustawienia nagrzewnicy wspólne dla wszystkich scenariuszy SI."""

    power_w: float
    radius_m: float


@dataclass(frozen=True)
class SimulationConfig:
    """Pełna konfiguracja wczytana z pliku: materiały, ustawienia startowe scenariuszy i nagrzewnica."""

    materials: Mapping[str, Material]
    scenarios: Mapping[ScenarioKind, ScenarioSettings]
    heater: HeaterSettings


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


@dataclass(frozen=True)
class ProbePoint:
    """Punkt kontrolny wykresu w czasie: opis i indeksy najbliższego węzła siatki."""

    label: str
    index_x: int
    index_y: int


@dataclass(frozen=True)
class HeaterInput:
    """Stan nagrzewnicy w bieżącej klatce: czy grzeje i gdzie jest środek koła, w m od lewego dolnego rogu płytki."""

    active: bool
    x_m: float
    y_m: float


@dataclass(frozen=True)
class ErrorNorms:
    """Błąd maksymalny i średniokwadratowy względem rozwiązania dokładnego."""

    max_abs: float
    rms: float


@dataclass(frozen=True)
class ColorRange:
    """Zakres wartości mapowany na skalę kolorów."""

    low: float
    high: float


@dataclass(frozen=True)
class FrameResult:
    """Wynik jednej klatki animacji, czyli wszystko, czego potrzebuje widok.

    `generation` rośnie przy każdym restarcie, a `error` jest ustawiony tylko w scenariuszu akademickim.
    `duration_s` to czas fizyczny kroków klatki `steps * dt` we wszystkich scenariuszach.
    `energy_start_j` to energia płytki na początku klatki liczona współczynnikami po zmianach na żywo,
    a `heat_*_j` to ciepło kroków tej klatki: dostarczone przez źródło elementu i nagrzewnicę oraz oddane
    przez powierzchnie i krawędzie. Energie i ciepła mają sens tylko w scenariuszach SI, w akademickim są równe 0.
    Klatka bez kroków ma `duration_s = 0`, zerowe ciepła i `energy_start_j == energy_j`.
    """

    generation: int
    time: float
    steps: int
    duration_s: float
    field: np.ndarray
    max_temperature: float
    probe_values: tuple[float, ...]
    error: ErrorNorms | None
    over_limit: bool
    fixed_color_range: ColorRange
    energy_j: float
    energy_start_j: float
    heat_source_j: float
    heat_heater_j: float
    heat_surface_j: float
    heat_edges_j: float

    @property
    def energy_supplied_j(self) -> float:
        """Ciepło dostarczone w krokach tej klatki: ze źródła elementu i z nagrzewnicy."""
        return self.heat_source_j + self.heat_heater_j

    @property
    def energy_lost_j(self) -> float:
        """Ciepło oddane do otoczenia w krokach tej klatki: przez powierzchnie i przez krawędzie."""
        return self.heat_surface_j + self.heat_edges_j


@dataclass(frozen=True)
class PowerBalance:
    """Bilans mocy jednej klatki: moce średnie za klatkę w W w chwili `time` na końcu klatki.

    Moc oddana jest dodatnia, gdy ciepło płynie z płytki do otoczenia, a `energy_rate_w` to tempo zmiany energii płytki.
    """

    time: float
    supplied_w: float
    source_w: float
    heater_w: float
    lost_w: float
    surface_w: float
    edges_w: float
    energy_rate_w: float

    def values(self) -> tuple[float, ...]:
        """Moce w kolejności `BalanceCurve`."""
        return (self.supplied_w, self.source_w, self.heater_w, self.lost_w, self.surface_w, self.edges_w, self.energy_rate_w)
