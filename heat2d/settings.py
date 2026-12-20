"""Stałe i tabela suwaków. Wartości startowe i materiały są w `config/simulation.toml`."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum, auto
from pathlib import Path
from typing import Literal


class ScenarioKind(StrEnum):
    """Wartość jest nazwą sekcji w pliku konfiguracyjnym."""

    ACADEMIC = "academic"
    COOLING = "cooling"
    HEATED_ELEMENT = "heated_element"
    HEATING_PLATE = "heating_plate"


class SourceProfile(StrEnum):
    CONSTANT = "constant"
    CYCLE = "cycle"


class ColorScaleMode(StrEnum):
    FIXED = "stala"
    AUTO = "automatyczna"


class BalanceCurve(StrEnum):
    """Kolejność jak w checkboxach, legendzie i etykiecie nad wykresem."""

    SUPPLIED = "supplied"
    SOURCE = "source"
    HEATER = "heater"
    LOST = "lost"
    SURFACE = "surface"
    EDGES = "edges"
    ENERGY_RATE = "energy_rate"


class SettingKey(StrEnum):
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
class Range:
    """Granice w SI."""

    low: float
    high: float

    def clip(self, value: float) -> float:
        return min(max(value, self.low), self.high)


@dataclass(frozen=True)
class Unit:
    """`to_si` przelicza wartość z tej jednostki na SI."""

    name: str
    to_si: float = 1.0


NO_UNIT = Unit("")
CM = Unit("cm", 0.01)
MM = Unit("mm", 0.001)
SECOND = Unit("s")
WATT = Unit("W")
CELSIUS = Unit("C")

type Section = Literal["scenario", "plate", "source", "heater"]


@dataclass(frozen=True)
class Slider:
    """Wiersz tabeli `SLIDERS`."""

    section: Section  # rekord, w którym leży wartość
    field: str  # nazwa pola w tym rekordzie
    label: str
    low: float  # zakres w SI
    high: float
    toml_key: str
    unit: Unit
    decimals: int | None  # miejsca po przecinku, None to skala logarytmiczna i trzy cyfry znaczące
    restarts: bool = False  # czy zmiana zaczyna symulację od nowa


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH = REPO_ROOT / "config" / "simulation.toml"
OUTPUT_DIR = REPO_ROOT / "output"

ACADEMIC_SIDE = 1.0
STARTUP_SCENARIO = ScenarioKind.HEATING_PLATE
HEATER_SCENARIOS = frozenset({ScenarioKind.COOLING, ScenarioKind.HEATED_ELEMENT, ScenarioKind.HEATING_PLATE})

SCENARIO_LABELS: Mapping[ScenarioKind, str] = {
    ScenarioKind.ACADEMIC: "Akademicki",
    ScenarioKind.COOLING: "Stygnięcie płytki",
    ScenarioKind.HEATED_ELEMENT: "Element z grzaniem",
    ScenarioKind.HEATING_PLATE: "Płytka do grzania",
}

BALANCE_CURVE_LABELS: Mapping[BalanceCurve, str] = {
    BalanceCurve.SUPPLIED: "Dostarczona",
    BalanceCurve.SOURCE: "Źródło elementu",
    BalanceCurve.HEATER: "Nagrzewnica",
    BalanceCurve.LOST: "Oddana",
    BalanceCurve.SURFACE: "Przez powierzchnie",
    BalanceCurve.EDGES: "Przez krawędzie",
    BalanceCurve.ENERGY_RATE: "dE/dt",
}

BALANCE_CURVES_AT_START = frozenset({BalanceCurve.SUPPLIED, BalanceCurve.LOST})

# około 60 klatek na sekundę
FRAME_INTERVAL_MS = 16

# oba limity siatki to liczba węzłów na dłuższym boku płytki
GRID_NODES_LIMIT_DEFAULT = 200

# Największa siatka (co 50 węzłów), przy której zmaksymalizowane okno ze wszystkimi panelami trzyma 30 FPS. Pomiar
# z 2026-12-15 na Linuksie z monitorem 144 Hz, mediany: 700 węzłów 36.9 FPS, 750 węzłów 33.0, 800 węzłów 29.6.
# Pomiar z 2026-12-10 na Windowsie z monitorem 120 Hz też dał 750. Na innym komputerze może być inaczej.
GRID_NODES_FULL_LIMIT = 750

# powyżej tej liczby Biota h * d / k_poprzek model cienkiej płytki przestaje być ważny
BIOT_LIMIT = 0.1

# sigma rozkładu Gaussa nagrzewnicy jako ułamek promienia koła
HEATER_SIGMA_RATIO = 0.5

COLOR_SPAN_MIN_K = 10.0
AUTO_COLOR_SPAN_MIN = 0.01

# gęstsze pole jest przerzedzane, żeby rysowanie 3D nie zabierało klatek
SURFACE_MAX_NODES = 200

# wysokość powierzchni 3D na górze skali kolorów jako ułamek dłuższego boku płytki
SURFACE_HEIGHT_RATIO = 0.3

COLORMAP_NAME = "inferno"

# ułamki szerokości i wysokości płytki
PROBE_LAYOUT: tuple[tuple[str, float, float], ...] = (
    ("środek", 0.5, 0.5),
    ("środek prawej krawędzi", 1.0, 0.5),
    ("prawy górny róg", 1.0, 1.0),
)

SOURCE_PROBE_LABEL = "środek źródła"

# Kolejność jak w oknie. Scenariusz, materiał i profil źródła to listy, więc ich tu nie ma.
# Górę h oraz bok i środek źródła ogranicza jeszcze płytka, liczy to SimulationSession.slider_range.
SLIDERS: Mapping[SettingKey, Slider] = {
    SettingKey.TEMPO: Slider(
        "scenario", "tempo", "Tempo (czas na klatkę)", 1e-3, 100.0, "tempo_s", SECOND, decimals=None
    ),
    SettingKey.GRID_NODES: Slider(
        "scenario",
        "grid_nodes",
        "Siatka (węzły na dłuższym boku)",
        20,
        GRID_NODES_LIMIT_DEFAULT,
        "grid_nodes",
        NO_UNIT,
        decimals=0,
        restarts=True,
    ),
    SettingKey.TIME_STEP: Slider(
        "scenario", "time_step", "Krok czasu dt", 1e-3, 10.0, "time_step_s", SECOND, decimals=None
    ),
    SettingKey.PLATE_WIDTH: Slider(
        "plate", "width_m", "Szerokość", 0.02, 0.50, "plate_width_cm", CM, decimals=1, restarts=True
    ),
    SettingKey.PLATE_HEIGHT: Slider(
        "plate", "height_m", "Wysokość", 0.02, 0.50, "plate_height_cm", CM, decimals=1, restarts=True
    ),
    SettingKey.THICKNESS: Slider("plate", "thickness_m", "Grubość d", 0.0002, 0.005, "thickness_mm", MM, decimals=2),
    SettingKey.INITIAL_TEMPERATURE: Slider(
        "plate", "initial_temperature_c", "Temp. początkowa", -20.0, 500.0, "initial_temperature_c", CELSIUS, decimals=0
    ),
    SettingKey.AMBIENT_TEMPERATURE: Slider(
        "plate", "ambient_temperature_c", "Temp. otoczenia", -20.0, 50.0, "ambient_temperature_c", CELSIUS, decimals=1
    ),
    SettingKey.HEAT_TRANSFER: Slider(
        "plate",
        "heat_transfer_w_m2k",
        "Przejmowanie ciepła h",
        2.0,
        100.0,
        "heat_transfer_w_m2k",
        Unit("W/(m^2 K)"),
        decimals=1,
    ),
    SettingKey.SOURCE_POWER: Slider("source", "power_w", "Moc P", 0.1, 50.0, "source_power_w", WATT, decimals=None),
    SettingKey.SOURCE_SIZE: Slider(
        "source", "size_m", "Bok źródła", 0.005, 0.10, "source_size_cm", CM, decimals=1, restarts=True
    ),
    SettingKey.SOURCE_CENTER_X: Slider(
        "source", "center_x_m", "Środek x", 0.0, 0.50, "source_center_x_cm", CM, decimals=1, restarts=True
    ),
    SettingKey.SOURCE_CENTER_Y: Slider(
        "source", "center_y_m", "Środek y", 0.0, 0.50, "source_center_y_cm", CM, decimals=1, restarts=True
    ),
    SettingKey.CYCLE_ON: Slider("source", "cycle_on_s", "Czas włączenia", 1.0, 600.0, "cycle_on_s", SECOND, decimals=0),
    SettingKey.CYCLE_OFF: Slider(
        "source", "cycle_off_s", "Czas wyłączenia", 1.0, 600.0, "cycle_off_s", SECOND, decimals=0
    ),
    SettingKey.HEATER_POWER: Slider("heater", "power_w", "Moc nagrzewnicy", 1.0, 200.0, "power_w", WATT, decimals=None),
    SettingKey.HEATER_RADIUS: Slider("heater", "radius_m", "Promień", 0.002, 0.030, "radius_mm", MM, decimals=1),
}

# scenariusz akademicki jest bezwymiarowy, więc ma własne zakresy
_ACADEMIC_RANGES = {
    SettingKey.TEMPO: Range(1e-6, 1e-2),
    SettingKey.GRID_NODES: Range(10, GRID_NODES_LIMIT_DEFAULT),
    SettingKey.TIME_STEP: Range(1e-6, 1e-2),
}


def slider_range(key: SettingKey, scenario: ScenarioKind, full_grid: bool = False) -> Range:
    bounds = Range(SLIDERS[key].low, SLIDERS[key].high)
    if scenario == ScenarioKind.ACADEMIC:
        bounds = _ACADEMIC_RANGES.get(key, bounds)
    if key == SettingKey.GRID_NODES and full_grid:
        bounds = Range(bounds.low, GRID_NODES_FULL_LIMIT)
    return bounds
