"""Model domenowy symulacji równania ciepła w 2D.

Wszystkie wielkości wewnątrz rekordów są w SI (m, s, W, J), a temperatury w stopniach Celsjusza.
Scenariusz akademicki jest bezwymiarowy i używa tych samych rekordów z jednostkami umownymi.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum

import numpy as np

from heat2d.settings import ScenarioKind, SourceProfile


class LimitKind(StrEnum):
    """Rodzaj temperatury granicznej materiału: topnienie dla metali, zeszklenie dla laminatu."""

    MELTING = "topnienie"
    GLASS_TRANSITION = "zeszklenie"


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
        return (
            self.supplied_w,
            self.source_w,
            self.heater_w,
            self.lost_w,
            self.surface_w,
            self.edges_w,
            self.energy_rate_w,
        )
