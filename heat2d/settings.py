"""Wyliczenia i stałe modułu heat2d: scenariusze, klucze ustawień, ścieżki, limity, zakresy suwaków i skutki zmian.

Wartości startowe scenariuszy i tabela materiałów nie leżą tutaj, tylko w `config/simulation.toml`.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum, auto
from pathlib import Path
from typing import Literal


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
class Range:
    """Dolna i górna granica wartości, w SI."""

    low: float
    high: float


@dataclass(frozen=True)
class Unit:
    """Jednostka z okna i z pliku konfiguracyjnego, `to_si` przelicza ją na SI."""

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
    """Wiersz tabeli `SLIDERS`: wszystko, co program wie o jednym suwaku."""

    section: Section  # rekord, w którym leży wartość
    field: str  # nazwa pola w tym rekordzie
    label: str
    low: float  # zakres w SI
    high: float
    toml_key: str
    unit: Unit
    decimals: int | None  # miejsca po przecinku, None to skala logarytmiczna i trzy cyfry znaczące
    restarts: bool = False  # czy zmiana zaczyna symulację od nowa


@dataclass(frozen=True)
class SliderRange:
    """Zakres suwaka: dolna i górna granica oraz informacja, czy suwak działa w skali logarytmicznej."""

    low: float
    high: float
    log_scale: bool


REPO_ROOT = Path(__file__).resolve().parents[1]
"""Korzeń repozytorium, liczony od położenia pakietu."""

DEFAULT_CONFIG_PATH = REPO_ROOT / "config" / "simulation.toml"
"""Plik konfiguracyjny z tabelą materiałów i wartościami startowymi scenariuszy."""

OUTPUT_DIR = REPO_ROOT / "output"
"""Katalog eksportu PNG, ignorowany przez git i zakładany przy pierwszym zapisie."""

ACADEMIC_SIDE = 1.0
"""Bok bezwymiarowego kwadratu scenariusza akademickiego."""

STARTUP_SCENARIO = ScenarioKind.HEATING_PLATE
"""Scenariusz aktywny po uruchomieniu aplikacji."""

HEATER_SCENARIOS = frozenset({ScenarioKind.COOLING, ScenarioKind.HEATED_ELEMENT, ScenarioKind.HEATING_PLATE})
"""Scenariusze, w których działa nagrzewnica."""

SCENARIO_LABELS: Mapping[ScenarioKind, str] = {
    ScenarioKind.ACADEMIC: "Akademicki",
    ScenarioKind.COOLING: "Stygnięcie płytki",
    ScenarioKind.HEATED_ELEMENT: "Element z grzaniem",
    ScenarioKind.HEATING_PLATE: "Płytka do grzania",
}
"""Polskie nazwy scenariuszy pokazywane w interfejsie."""

BALANCE_CURVE_LABELS: Mapping[BalanceCurve, str] = {
    BalanceCurve.SUPPLIED: "Dostarczona",
    BalanceCurve.SOURCE: "Źródło elementu",
    BalanceCurve.HEATER: "Nagrzewnica",
    BalanceCurve.LOST: "Oddana",
    BalanceCurve.SURFACE: "Przez powierzchnie",
    BalanceCurve.EDGES: "Przez krawędzie",
    BalanceCurve.ENERGY_RATE: "dE/dt",
}
"""Polskie nazwy krzywych wykresu bilansu mocy w checkboxach, legendzie i etykiecie wartości."""

BALANCE_CURVES_AT_START = frozenset({BalanceCurve.SUPPLIED, BalanceCurve.LOST})
"""Krzywe bilansu widoczne po uruchomieniu aplikacji."""

FRAME_INTERVAL_MS = 16
"""Najkrótszy odstęp między początkami klatek w ms (około 60 FPS), timer typu `Qt.TimerType.PreciseTimer`."""

FRAME_RATE_THRESHOLD = 30.0
"""Najmniejsza liczba klatek na sekundę, którą musi trzymać siatka równa pełnemu limitowi."""

GRID_NODES_LIMIT_DEFAULT = 200
"""Domyślny limit siatki: najwyżej tyle węzłów na dłuższym boku płytki."""

GRID_NODES_FULL_LIMIT = 750
"""Pełny limit siatki (węzły na dłuższym boku): największe N co 50, przy którym okno trzyma co najmniej 30 FPS.

Pomiar `tools/measure_frame_rate.py` z 2026-12-15 (Linux z Waylandem, monitor 144 Hz, płytka do grzania, jeden krok
na klatkę, okno zmaksymalizowane, cztery panele i siedem krzywych bilansu), mediany z 6 przebiegów (dla 750 z 10):
N = 700 -> 36.9 FPS, 750 -> 33.0 FPS (od 27.6 do 35.3, 9 z 10 przebiegów co najmniej 30), 800 -> 29.6 FPS,
850 -> 29.3 FPS. Poprzedni pomiar z 2026-12-10 na Windowsie z monitorem 120 Hz i trzema panelami też dał 750.
Na innym komputerze wynik może być inny.
"""

HEAT_TRANSFER_MAX_W_M2K = 100.0
"""Górna granica współczynnika przejmowania ciepła niezależna od liczby Biota."""

BIOT_LIMIT = 0.1
"""Największa liczba Biota `h * d / k_poprzek`, przy której model cienkiej płytki jest jeszcze ważny."""

HEATER_SIGMA_RATIO = 0.5
"""Szerokość rozkładu Gaussa nagrzewnicy względem promienia koła: `sigma = HEATER_SIGMA_RATIO * R`."""

COLOR_SPAN_MIN_K = 10.0
"""Minimalna rozpiętość stałej skali kolorów w K, poszerzana w górę od dolnej granicy."""

AUTO_COLOR_SPAN_MIN = 0.01
"""Minimalna rozpiętość automatycznej skali kolorów, poszerzana symetrycznie przy polu jednorodnym."""

SURFACE_MAX_NODES = 200
"""Najwięcej węzłów na bok powierzchni 3D, gęstsze pole jest przerzedzane."""

SURFACE_HEIGHT_RATIO = 0.3
"""Wysokość powierzchni 3D dla górnej granicy skali kolorów, jako ułamek dłuższego boku płytki."""

COLORMAP_NAME = "inferno"
"""Kolormapa mapy ciepła i powierzchni 3D."""

PROBE_LAYOUT: tuple[tuple[str, float, float], ...] = (
    ("środek", 0.5, 0.5),
    ("środek prawej krawędzi", 1.0, 0.5),
    ("prawy górny róg", 1.0, 1.0),
)
"""Punkty kontrolne scenariuszy SI jako ułamki szerokości i wysokości płytki."""

SOURCE_PROBE_LABEL = "środek źródła"
"""Opis dodatkowego punktu kontrolnego w środku źródła elementu z grzaniem."""

CHANGE_EFFECTS: Mapping[SettingKey, ChangeEffect] = {
    SettingKey.SCENARIO: ChangeEffect.RESTART,
    SettingKey.GRID_NODES: ChangeEffect.RESTART,
    SettingKey.PLATE_WIDTH: ChangeEffect.RESTART,
    SettingKey.PLATE_HEIGHT: ChangeEffect.RESTART,
    SettingKey.SOURCE_SIZE: ChangeEffect.RESTART,
    SettingKey.SOURCE_CENTER_X: ChangeEffect.RESTART,
    SettingKey.SOURCE_CENTER_Y: ChangeEffect.RESTART,
    SettingKey.INITIAL_TEMPERATURE: ChangeEffect.NEXT_START,
    SettingKey.MATERIAL: ChangeEffect.LIVE,
    SettingKey.TIME_STEP: ChangeEffect.LIVE,
    SettingKey.TEMPO: ChangeEffect.LIVE,
    SettingKey.THICKNESS: ChangeEffect.LIVE,
    SettingKey.AMBIENT_TEMPERATURE: ChangeEffect.LIVE,
    SettingKey.HEAT_TRANSFER: ChangeEffect.LIVE,
    SettingKey.SOURCE_PROFILE: ChangeEffect.LIVE,
    SettingKey.SOURCE_POWER: ChangeEffect.LIVE,
    SettingKey.CYCLE_ON: ChangeEffect.LIVE,
    SettingKey.CYCLE_OFF: ChangeEffect.LIVE,
    SettingKey.HEATER_POWER: ChangeEffect.LIVE,
    SettingKey.HEATER_RADIUS: ChangeEffect.LIVE,
}
"""Skutek zmiany każdego ustawienia (wymagania 8-10 z PRD)."""

HEAT_TRANSFER_RANGE = SliderRange(2.0, HEAT_TRANSFER_MAX_W_M2K, False)
"""Zakres współczynnika przejmowania ciepła w W/(m^2 K), górę dodatkowo obcina liczba Biota."""

AMBIENT_TEMPERATURE_RANGE = SliderRange(-20.0, 50.0, False)
"""Zakres temperatury otoczenia w stopniach C."""

INITIAL_TEMPERATURE_RANGE = SliderRange(-20.0, 500.0, False)
"""Zakres temperatury początkowej w stopniach C."""

PLATE_SIZE_RANGE = SliderRange(0.02, 0.50, False)
"""Zakres każdego boku płytki w m."""

THICKNESS_RANGE = SliderRange(0.0002, 0.005, False)
"""Zakres grubości płytki w m."""

SOURCE_POWER_RANGE = SliderRange(0.1, 50.0, True)
"""Zakres mocy źródła elementu w W."""

SOURCE_SIZE_RANGE = SliderRange(0.005, 0.10, False)
"""Zakres boku źródła w m, górę dodatkowo obcina krótszy bok płytki."""

CYCLE_RANGE = SliderRange(1.0, 600.0, False)
"""Zakres czasu włączenia i wyłączenia cyklu źródła w s."""

HEATER_POWER_RANGE = SliderRange(1.0, 200.0, True)
"""Zakres mocy nagrzewnicy w W."""

HEATER_RADIUS_RANGE = SliderRange(0.002, 0.030, False)
"""Zakres promienia nagrzewnicy w m."""

GRID_NODES_MIN: Mapping[ScenarioKind, int] = {
    ScenarioKind.ACADEMIC: 10,
    ScenarioKind.COOLING: 20,
    ScenarioKind.HEATED_ELEMENT: 20,
    ScenarioKind.HEATING_PLATE: 20,
}
"""Najmniejsza liczba węzłów na dłuższym boku w każdym scenariuszu."""
_SI_TIME_STEP_RANGE = SliderRange(1e-3, 10.0, True)
_SI_TEMPO_RANGE = SliderRange(1e-3, 100.0, True)

TIME_STEP_RANGES: Mapping[ScenarioKind, SliderRange] = {
    ScenarioKind.ACADEMIC: SliderRange(1e-6, 1e-2, True),
    ScenarioKind.COOLING: _SI_TIME_STEP_RANGE,
    ScenarioKind.HEATED_ELEMENT: _SI_TIME_STEP_RANGE,
    ScenarioKind.HEATING_PLATE: _SI_TIME_STEP_RANGE,
}
"""Zakres kroku czasu w każdym scenariuszu (w akademickim bezwymiarowy, w pozostałych w s)."""

TEMPO_RANGES: Mapping[ScenarioKind, SliderRange] = {
    ScenarioKind.ACADEMIC: SliderRange(1e-6, 1e-2, True),
    ScenarioKind.COOLING: _SI_TEMPO_RANGE,
    ScenarioKind.HEATED_ELEMENT: _SI_TEMPO_RANGE,
    ScenarioKind.HEATING_PLATE: _SI_TEMPO_RANGE,
}
"""Zakres tempa animacji, czyli czasu fizycznego na klatkę, w każdym scenariuszu."""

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
"""Wszystkie suwaki w kolejności z okna. Scenariusz, materiał i profil źródła to listy, więc ich tu nie ma.

Górę `h` oraz bok i środek źródła ogranicza dodatkowo płytka, liczy to `SimulationSession.slider_range`.
"""

_ACADEMIC_RANGES = {
    SettingKey.TEMPO: Range(1e-6, 1e-2),
    SettingKey.GRID_NODES: Range(10, GRID_NODES_LIMIT_DEFAULT),
    SettingKey.TIME_STEP: Range(1e-6, 1e-2),
}


def slider_range(key: SettingKey, scenario: ScenarioKind, full_grid: bool = False) -> Range:
    """Zwraca zakres suwaka w scenariuszu, `full_grid` podnosi górę siatki do `GRID_NODES_FULL_LIMIT`."""
    bounds = Range(SLIDERS[key].low, SLIDERS[key].high)
    if scenario == ScenarioKind.ACADEMIC:
        bounds = _ACADEMIC_RANGES.get(key, bounds)
    if key == SettingKey.GRID_NODES and full_grid:
        bounds = Range(bounds.low, GRID_NODES_FULL_LIMIT)
    return bounds
