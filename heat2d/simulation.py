"""Sesja symulacji: jedyne miejsce stanu, które spina ustawienia, siatkę, solver i fizykę w przebieg klatki."""

import math
from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any

import numpy as np

from heat2d.grid import Grid, ProbePoint, build_grid, heater_power_w, initial_field, probe_points, source_distribution
from heat2d.model import (
    ColorRange,
    FrameResult,
    HeaterInput,
    HeaterSettings,
    Material,
    PlateSettings,
    ScenarioSettings,
    SimulationConfig,
    SourceSettings,
)
from heat2d.physics import (
    PlateCoefficients,
    academic_coefficients,
    error_norms,
    exact_academic_field,
    fit_source_to_plate,
    is_over_limit,
    max_heat_transfer,
    plate_coefficients,
    plate_energy_j,
    source_power_w,
    surface_and_edge_loss_w,
)
from heat2d.settings import (
    ACADEMIC_SIDE,
    AUTO_COLOR_SPAN_MIN,
    CHANGE_EFFECTS,
    COLOR_SPAN_MIN_K,
    HEATER_SCENARIOS,
    STARTUP_SCENARIO,
    ChangeEffect,
    ScenarioKind,
    SettingKey,
    SourceProfile,
)
from heat2d.solver import CrankNicolsonSolver, build_crank_nicolson_solver

_SCENARIO_FIELDS = {SettingKey.GRID_NODES: "grid_nodes", SettingKey.TIME_STEP: "time_step", SettingKey.TEMPO: "tempo"}

_PLATE_FIELDS = {
    SettingKey.MATERIAL: "material_key",
    SettingKey.PLATE_WIDTH: "width_m",
    SettingKey.PLATE_HEIGHT: "height_m",
    SettingKey.THICKNESS: "thickness_m",
    SettingKey.INITIAL_TEMPERATURE: "initial_temperature_c",
    SettingKey.AMBIENT_TEMPERATURE: "ambient_temperature_c",
    SettingKey.HEAT_TRANSFER: "heat_transfer_w_m2k",
}

_SOURCE_FIELDS = {
    SettingKey.SOURCE_PROFILE: "profile",
    SettingKey.SOURCE_POWER: "power_w",
    SettingKey.SOURCE_SIZE: "size_m",
    SettingKey.SOURCE_CENTER_X: "center_x_m",
    SettingKey.SOURCE_CENTER_Y: "center_y_m",
    SettingKey.CYCLE_ON: "cycle_on_s",
    SettingKey.CYCLE_OFF: "cycle_off_s",
}
_HEATER_FIELDS = {SettingKey.HEATER_POWER: "power_w", SettingKey.HEATER_RADIUS: "radius_m"}
_SOLVER_KEYS = frozenset(
    {
        SettingKey.MATERIAL,
        SettingKey.HEAT_TRANSFER,
        SettingKey.THICKNESS,
        SettingKey.AMBIENT_TEMPERATURE,
        SettingKey.TIME_STEP,
    }
)

ACADEMIC_COLOR_RANGE = ColorRange(0.0, 1.0)
"""Stała skala kolorów scenariusza akademickiego."""
_STEP_ROUNDING_TOLERANCE = 1e-9


@dataclass(frozen=True)
class _FrameHeat:
    """Składowe bilansu jednej klatki dla `_frame`: czas kroków, energia płytki na początku klatki i ciepła kroków w J."""

    duration_s: float
    energy_start_j: float
    source_j: float
    heater_j: float
    surface_j: float
    edges_j: float


def _replace_field[R](record: R, field_name: str, value: object) -> R:
    """Zwraca kopię zamrożonego rekordu z jednym polem podmienionym po nazwie.

    Nazwy pól pochodzą ze stałych tablic przypisania ustawień do pól rekordów, więc literówka kończy się
    od razu wyjątkiem `TypeError` z `dataclasses.replace`.
    """
    changes: dict[str, Any] = {field_name: value}
    return replace(record, **changes)  # type: ignore[type-var]  # R to zawsze rekord dataclass z model.py


def steps_for_frame(time_debt: float, tempo: float, time_step: float) -> tuple[int, float]:
    """Liczy, ile kroków czasu wykonać w tej klatce, i nowy dług czasu przenoszony na następną klatkę.

    Każda klatka przesuwa czas o `tempo`. Wykonuje się tyle pełnych kroków `time_step`, ile mieści się w długu
    z poprzednich klatek plus `tempo`, z tolerancją `1e-9 * time_step` na błąd zaokrąglenia. Ułamek kroku,
    który się nie zmieścił, przechodzi na następną klatkę, więc średnio czas płynie dokładnie z tempem.
    """
    available = time_debt + tempo
    steps = math.floor(available / time_step + _STEP_ROUNDING_TOLERANCE)
    return steps, available - steps * time_step


def fixed_color_range(previous: ColorRange | None, field: np.ndarray, ambient_c: float, initial_c: float) -> ColorRange:
    """Wyznacza stałą skalę kolorów, która nigdy się nie zawęża.

    Przy starcie (`previous is None`) zakres obejmuje temperaturę otoczenia, temperaturę początkową i bieżące pole.
    Potem zakres tylko się rozszerza: w górę przy wyższej temperaturze, w dół przy płytce albo otoczeniu chłodniejszym
    od dotychczasowego minimum. Rozpiętość jest zawsze co najmniej `COLOR_SPAN_MIN_K`, poszerzana w górę od dolnej granicy.
    """
    field_low = float(np.min(field))
    field_high = float(np.max(field))
    if previous is None:
        low = min(ambient_c, initial_c, field_low)
        high = max(ambient_c, initial_c, field_high)
    else:
        low = min(previous.low, ambient_c, field_low)
        high = max(previous.high, ambient_c, field_high)
    return ColorRange(low, max(high, low + COLOR_SPAN_MIN_K))


def auto_color_range(field: np.ndarray) -> ColorRange:
    """Wyznacza automatyczną skalę kolorów z minimum i maksimum bieżącego pola.

    Gdy rozpiętość jest mniejsza od `AUTO_COLOR_SPAN_MIN` (pole prawie jednorodne), zakres jest symetrycznie
    poszerzany wokół środka do tej rozpiętości, bo zerowej rozpiętości nie da się narysować.
    """
    low = float(np.min(field))
    high = float(np.max(field))
    if high - low >= AUTO_COLOR_SPAN_MIN:
        return ColorRange(low, high)
    middle = (low + high) / 2
    return ColorRange(middle - AUTO_COLOR_SPAN_MIN / 2, middle + AUTO_COLOR_SPAN_MIN / 2)


def next_heater_mode(previous_mode: bool, old_kind: ScenarioKind | None, new_kind: ScenarioKind) -> bool:
    """Rozstrzyga, czy tryb nagrzewnicy jest włączony po przejściu ze scenariusza `old_kind` do `new_kind`.

    Scenariusz bez nagrzewnicy (akademicki) zawsze ją wyłącza. Wejście do płytki do grzania włącza tryb,
    a wyjście z niej do innego scenariusza wyłącza. Pozostałe przejścia zachowują poprzedni stan.
    `old_kind is None` oznacza start aplikacji.
    """
    if new_kind not in HEATER_SCENARIOS:
        return False
    if new_kind == ScenarioKind.HEATING_PLATE and old_kind != ScenarioKind.HEATING_PLATE:
        return True
    if old_kind == ScenarioKind.HEATING_PLATE and new_kind != ScenarioKind.HEATING_PLATE:
        return False
    return previous_mode


class SimulationSession:
    """Stan jednej sesji symulacji: ustawienia wszystkich scenariuszy, bieżące pole, czas i solver.

    Ustawienia każdego scenariusza są kopiowane z konfiguracji i zapamiętywane osobno, więc powrót do scenariusza
    zastaje jego ostatnie ustawienia. Nagrzewnica ma jedne ustawienia dla wszystkich scenariuszy.
    """

    def __init__(self, config: SimulationConfig) -> None:
        """Startuje scenariusz startowy z wartościami z konfiguracji i ustawia tryb nagrzewnicy regułą przejścia scenariusza."""
        self._config = config
        self._settings: dict[ScenarioKind, ScenarioSettings] = dict(config.scenarios)
        self._heater_settings = config.heater
        self._scenario = STARTUP_SCENARIO
        self._heater_mode = next_heater_mode(False, None, STARTUP_SCENARIO)
        self._generation = 0
        self._time_debt = 0.0
        self._fixed_range: ColorRange | None = None
        self.restart()

    @property
    def scenario(self) -> ScenarioKind:
        """Bieżący scenariusz."""
        return self._scenario

    @property
    def settings(self) -> ScenarioSettings:
        """Bieżące ustawienia aktywnego scenariusza."""
        return self._settings[self._scenario]

    @property
    def material(self) -> Material | None:
        """Materiał płytki bieżącego scenariusza, `None` w scenariuszu akademickim."""
        plate = self.settings.plate
        return None if plate is None else self._config.materials[plate.material_key]

    @property
    def materials(self) -> Mapping[str, Material]:
        """Tabela materiałów z konfiguracji, do wyboru w interfejsie."""
        return self._config.materials

    @property
    def grid(self) -> Grid:
        """Siatka bieżącej symulacji."""
        return self._grid

    @property
    def probe_points(self) -> tuple[ProbePoint, ...]:
        """Punkty kontrolne bieżącej symulacji, pusta krotka w scenariuszu akademickim."""
        return self._probes

    @property
    def time(self) -> float:
        """Czas symulacji od ostatniego restartu."""
        return self._time

    @property
    def heater_mode(self) -> bool:
        """Czy tryb nagrzewnicy jest włączony."""
        return self._heater_mode

    @property
    def heater_settings(self) -> HeaterSettings:
        """Bieżąca moc i promień nagrzewnicy."""
        return self._heater_settings

    def apply_changes(self, changes: Mapping[SettingKey, float | str]) -> bool:
        """Wpisuje zmiany ustawień i stosuje ich skutek, zwraca, czy był restart.

        Zmiany są wpisywane w kolejności, a zmiana scenariusza przełącza scenariusz, do którego trafiają kolejne.
        Jakakolwiek zmiana ze skutkiem `RESTART` daje jeden restart. Zmiana na żywo materiału, `h`, grubości,
        temperatury otoczenia albo kroku czasu przebudowuje współczynniki i solver bez ruszania pola i czasu.
        Temperatura początkowa jest tylko zapamiętywana do następnego startu. Po każdej zmianie `h` jest obcinane
        do granicy Biota, a źródło dociągane do płytki.
        """
        restart = False
        rebuild = False
        for key, value in changes.items():
            self._write_setting(key, value)
            restart = restart or CHANGE_EFFECTS[key] == ChangeEffect.RESTART
            rebuild = rebuild or key in _SOLVER_KEYS
        if restart:
            self.restart()
        elif rebuild:
            self._rebuild_solver()
        return restart

    def set_heater_mode(self, enabled: bool) -> None:
        """Włącza albo wyłącza tryb nagrzewnicy, a włączenie w scenariuszu bez nagrzewnicy odrzuca wyjątkiem `ValueError`."""
        if enabled and self._scenario not in HEATER_SCENARIOS:
            raise ValueError(f"Nagrzewnica nie działa w scenariuszu {self._scenario.value}")
        self._heater_mode = enabled

    def restart(self) -> None:
        """Startuje bieżący scenariusz od warunku początkowego: nowa siatka, solver, pole, czas 0 i skala stała od nowa."""
        settings = self.settings
        plate = settings.plate
        if plate is None:
            self._grid = build_grid(ACADEMIC_SIDE, ACADEMIC_SIDE, settings.grid_nodes, True)
        else:
            self._grid = build_grid(plate.width_m, plate.height_m, settings.grid_nodes, False)
        self._rebuild_solver()
        self._source_distribution = (
            None if settings.source is None else source_distribution(self._grid, settings.source)
        )
        self._probes = probe_points(self._grid, settings)
        self._zero_power = np.zeros(self._grid.shape)
        self._field = initial_field(self._grid, settings)
        self._time = 0.0
        self._time_debt = 0.0
        self._fixed_range = None
        self._generation += 1

    def advance_frame(self, heater: HeaterInput) -> FrameResult:
        """Przesuwa symulację o tempo jednej klatki i zwraca wynik klatki.

        Liczba kroków wynika z licznika reszty. Moc nagrzewnicy jest stała w obrębie klatki i równa zeru poza trybem
        nagrzewnicy, a moc źródła jest liczona na początku i na końcu każdego kroku. Ciepło ze źródła, z nagrzewnicy,
        przez powierzchnie i przez krawędzie jest sumowane osobno, trapezem w czasie, tak jak liczy je metoda
        Cranka-Nicolsona. Energia płytki na początku klatki jest liczona współczynnikami po zmianach na żywo
        zastosowanych przed klatką, tymi samymi co energia na jej końcu.
        """
        settings = self.settings
        steps, self._time_debt = steps_for_frame(self._time_debt, settings.tempo, settings.time_step)
        heater_power = self._heater_power(heater)
        heater_total = float(heater_power.sum())
        energy_start = self._energy(self._field)
        heat_source = heat_heater = heat_surface = heat_edges = 0.0
        surface_start, edges_start = self._heat_loss(self._field)
        for _ in range(steps):
            source_start, source_end = self._source_powers(settings.source, settings.time_step)
            power_start, power_end = self._step_powers(heater_power, source_start, source_end)
            self._field = self._solver.advance(self._field, power_start, power_end)
            self._time += settings.time_step
            surface_end, edges_end = self._heat_loss(self._field)
            heat_source += settings.time_step * (source_start + source_end) / 2
            heat_heater += settings.time_step * heater_total
            heat_surface += settings.time_step * (surface_start + surface_end) / 2
            heat_edges += settings.time_step * (edges_start + edges_end) / 2
            surface_start, edges_start = surface_end, edges_end
        return self._frame(
            steps,
            _FrameHeat(steps * settings.time_step, energy_start, heat_source, heat_heater, heat_surface, heat_edges),
        )

    def current_frame(self) -> FrameResult:
        """Zwraca wynik bieżącego stanu bez kroku czasu, do odświeżenia widoku w pauzie i po restarcie."""
        return self._frame(0, _FrameHeat(0.0, self._energy(self._field), 0.0, 0.0, 0.0, 0.0))

    def _write_setting(self, key: SettingKey, value: float | str) -> None:
        """Wpisuje jedną wartość do ustawień bieżącego scenariusza albo nagrzewnicy i pilnuje ograniczeń płytki."""
        settings = self.settings
        if key == SettingKey.SCENARIO:
            new_kind = ScenarioKind(str(value))
            self._heater_mode = next_heater_mode(self._heater_mode, self._scenario, new_kind)
            self._scenario = new_kind
        elif key in _SCENARIO_FIELDS:
            converted = round(float(value)) if key == SettingKey.GRID_NODES else float(value)
            self._settings[self._scenario] = _replace_field(settings, _SCENARIO_FIELDS[key], converted)
        elif key in _HEATER_FIELDS:
            self._heater_settings = _replace_field(self._heater_settings, _HEATER_FIELDS[key], float(value))
        elif key in _PLATE_FIELDS:
            plate = _replace_field(self._require_plate(key), _PLATE_FIELDS[key], self._convert_plate_value(key, value))
            self._settings[self._scenario] = self._fit_to_plate(settings, plate, settings.source)
        else:
            converted_source = SourceProfile(str(value)) if key == SettingKey.SOURCE_PROFILE else float(value)
            source = _replace_field(self._require_source(key), _SOURCE_FIELDS[key], converted_source)
            self._settings[self._scenario] = self._fit_to_plate(settings, self._require_plate(key), source)

    def _convert_plate_value(self, key: SettingKey, value: float | str) -> float | str:
        """Zamienia wartość ustawienia płytki na typ pola rekordu, a nieznany materiał odrzuca wyjątkiem `ValueError`."""
        if key != SettingKey.MATERIAL:
            return float(value)
        if value not in self._config.materials:
            raise ValueError(f"Nieznany materiał: {value}")
        return str(value)

    def _require_plate(self, key: SettingKey) -> PlateSettings:
        """Zwraca płytkę bieżącego scenariusza albo zgłasza `ValueError`, gdy ustawienie płytki trafia do akademickiego."""
        plate = self.settings.plate
        if plate is None:
            raise ValueError(f"Ustawienie {key.value} nie dotyczy scenariusza {self._scenario.value}")
        return plate

    def _require_source(self, key: SettingKey) -> SourceSettings:
        """Zwraca źródło bieżącego scenariusza albo zgłasza `ValueError`, gdy scenariusz nie ma źródła."""
        source = self.settings.source
        if source is None:
            raise ValueError(f"Ustawienie {key.value} nie dotyczy scenariusza {self._scenario.value}")
        return source

    def _fit_to_plate(
        self, settings: ScenarioSettings, plate: PlateSettings, source: SourceSettings | None
    ) -> ScenarioSettings:
        """Wpisuje płytkę i źródło do ustawień scenariusza, obcinając `h` do granicy Biota i dociągając źródło do płytki."""
        heat_transfer_max = max_heat_transfer(self._config.materials[plate.material_key], plate.thickness_m)
        plate = replace(plate, heat_transfer_w_m2k=min(plate.heat_transfer_w_m2k, heat_transfer_max))
        fitted_source = None if source is None else fit_source_to_plate(source, plate)
        return replace(settings, plate=plate, source=fitted_source)

    def _current_coefficients(self) -> PlateCoefficients:
        """Składa współczynniki równania dla bieżącego scenariusza."""
        plate = self.settings.plate
        if plate is None:
            return academic_coefficients()
        return plate_coefficients(self._config.materials[plate.material_key], plate)

    def _rebuild_solver(self) -> None:
        """Przebudowuje współczynniki i solver dla bieżącej siatki, bez ruszania pola i czasu."""
        self._coefficients = self._current_coefficients()
        self._solver: CrankNicolsonSolver = build_crank_nicolson_solver(
            self._grid, self._coefficients, self.settings.time_step
        )

    def _heater_power(self, heater: HeaterInput) -> np.ndarray:
        """Zwraca moc nagrzewnicy na węzłach w tej klatce, zero poza trybem nagrzewnicy albo bez wciśniętego przycisku."""
        if not (self._heater_mode and heater.active):
            return self._zero_power
        return heater_power_w(self._grid, heater, self._heater_settings)

    def _source_powers(self, source: SourceSettings | None, time_step: float) -> tuple[float, float]:
        """Zwraca moc źródła elementu na początku i na końcu bieżącego kroku, zero w scenariuszach bez źródła."""
        if source is None:
            return 0.0, 0.0
        return source_power_w(source, self._time), source_power_w(source, self._time + time_step)

    def _step_powers(
        self, heater_power: np.ndarray, source_start: float, source_end: float
    ) -> tuple[np.ndarray, np.ndarray]:
        """Składa moc na węzłach na początku i na końcu kroku: rozkład źródła razy moc plus nagrzewnica."""
        if self._source_distribution is None:
            return heater_power, heater_power
        return (
            self._source_distribution * source_start + heater_power,
            self._source_distribution * source_end + heater_power,
        )

    def _heat_loss(self, field: np.ndarray) -> tuple[float, float]:
        """Moc oddawana do otoczenia przez powierzchnie i przez krawędzie płytki, zera w scenariuszu akademickim."""
        if self.settings.plate is None:
            return 0.0, 0.0
        return surface_and_edge_loss_w(field, self._grid, self._coefficients)

    def _energy(self, field: np.ndarray) -> float:
        """Energia cieplna płytki bieżącymi współczynnikami, zero w scenariuszu akademickim."""
        if self.settings.plate is None:
            return 0.0
        return plate_energy_j(field, self._grid, self._coefficients)

    def _frame(self, steps: int, heat: _FrameHeat) -> FrameResult:
        """Składa wynik klatki: maksimum, punkty kontrolne, błąd albo ostrzeżenie, skalę stałą, energie i ciepła."""
        field = self._field
        max_temperature = float(np.max(field))
        probe_values = tuple(float(field[probe.index_x, probe.index_y]) for probe in self._probes)
        plate = self.settings.plate
        material = self.material
        if plate is None or material is None:
            error = error_norms(field, exact_academic_field(self._grid, self._time))
            return FrameResult(
                self._generation,
                self._time,
                steps,
                heat.duration_s,
                field,
                max_temperature,
                probe_values,
                error,
                False,
                ACADEMIC_COLOR_RANGE,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
                0.0,
            )
        self._fixed_range = fixed_color_range(
            self._fixed_range, field, plate.ambient_temperature_c, plate.initial_temperature_c
        )
        return FrameResult(
            generation=self._generation,
            time=self._time,
            steps=steps,
            duration_s=heat.duration_s,
            field=field,
            max_temperature=max_temperature,
            probe_values=probe_values,
            error=None,
            over_limit=is_over_limit(max_temperature, material),
            fixed_color_range=self._fixed_range,
            energy_j=plate_energy_j(field, self._grid, self._coefficients),
            energy_start_j=heat.energy_start_j,
            heat_source_j=heat.source_j,
            heat_heater_j=heat.heater_j,
            heat_surface_j=heat.surface_j,
            heat_edges_j=heat.edges_j,
        )
