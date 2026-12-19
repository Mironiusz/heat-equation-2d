"""Wyliczenia i stałe modułu heat2d: scenariusze, klucze ustawień, ścieżki, limity, zakresy suwaków i skutki zmian.

Wartości startowe scenariuszy i tabela materiałów nie leżą tutaj, tylko w `config/simulation.toml`.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum, auto
from pathlib import Path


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
