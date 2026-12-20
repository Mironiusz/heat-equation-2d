"""Rekordy z ustawieniami i wynikami. Wielkości są w SI, temperatury w stopniach Celsjusza,
a scenariusz akademicki jest bezwymiarowy."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum

import numpy as np

from heat2d.settings import ScenarioKind, SourceProfile


class LimitKind(StrEnum):
    """Topnienie dotyczy metali, a zeszklenie laminatu."""

    MELTING = "topnienie"
    GLASS_TRANSITION = "zeszklenie"


@dataclass(frozen=True)
class Material:
    """`conductivity` to przewodność w płaszczyźnie płytki, a `conductivity_through` w poprzek.
    Ta druga służy tylko do liczby Biota."""

    key: str
    name: str
    limit_kind: LimitKind
    density: float
    specific_heat: float
    conductivity: float
    conductivity_through: float
    temperature_limit_c: float


@dataclass(frozen=True)
class PlateSettings:
    material_key: str
    width_m: float
    height_m: float
    thickness_m: float
    initial_temperature_c: float
    ambient_temperature_c: float
    heat_transfer_w_m2k: float


@dataclass(frozen=True)
class SourceSettings:
    power_w: float
    profile: SourceProfile
    size_m: float
    center_x_m: float
    center_y_m: float
    cycle_on_s: float
    cycle_off_s: float


@dataclass(frozen=True)
class ScenarioSettings:
    """Scenariusz akademicki nie ma `plate`, a `source` ma tylko element z grzaniem."""

    grid_nodes: int
    time_step: float
    tempo: float
    plate: PlateSettings | None
    source: SourceSettings | None


@dataclass(frozen=True)
class HeaterSettings:
    """Wspólne dla wszystkich scenariuszy."""

    power_w: float
    radius_m: float


@dataclass(frozen=True)
class SimulationConfig:
    materials: Mapping[str, Material]
    scenarios: Mapping[ScenarioKind, ScenarioSettings]
    heater: HeaterSettings


@dataclass(frozen=True)
class HeaterInput:
    """Środek koła jest liczony od lewego dolnego rogu płytki."""

    active: bool
    x_m: float
    y_m: float


@dataclass(frozen=True)
class ErrorNorms:
    max_abs: float
    rms: float


@dataclass(frozen=True)
class ColorRange:
    low: float
    high: float


@dataclass(frozen=True)
class FrameResult:
    """`generation` rośnie przy każdym restarcie, `error` jest tylko w scenariuszu akademickim, a `heat_*_j` to ciepło
    z kroków tej klatki. W scenariuszu akademickim energie i ciepła są zerami."""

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
        return self.heat_source_j + self.heat_heater_j

    @property
    def energy_lost_j(self) -> float:
        return self.heat_surface_j + self.heat_edges_j


@dataclass(frozen=True)
class PowerBalance:
    """Moce średnie za klatkę. Moc oddana jest dodatnia, gdy ciepło płynie z płytki do otoczenia."""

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
