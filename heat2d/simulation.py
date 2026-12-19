import math
from collections.abc import Mapping
from dataclasses import replace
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
    ACADEMIC_COEFFICIENTS,
    PlateCoefficients,
    error_norms,
    exact_academic_field,
    fit_source_to_plate,
    is_over_limit,
    max_heat_transfer,
    max_source_size,
    plate_coefficients,
    plate_energy_j,
    source_center_range,
    source_power_w,
    surface_and_edge_loss_w,
)
from heat2d.settings import (
    ACADEMIC_SIDE,
    AUTO_COLOR_SPAN_MIN,
    COLOR_SPAN_MIN_K,
    HEATER_SCENARIOS,
    SLIDERS,
    STARTUP_SCENARIO,
    Range,
    ScenarioKind,
    Section,
    SettingKey,
    SourceProfile,
    slider_range,
)
from heat2d.solver import CrankNicolsonSolver

ACADEMIC_COLOR_RANGE = ColorRange(0.0, 1.0)
_STEP_ROUNDING_TOLERANCE = 1e-9


def steps_for_frame(time_debt: float, tempo: float, time_step: float) -> tuple[int, float]:
    """Zwraca liczbę kroków i resztę czasu, która przechodzi na następną klatkę. Tolerancja jest na zaokrąglenia,
    bo np. 0.3 / 0.1 wychodzi trochę poniżej 3."""
    available = time_debt + tempo
    steps = math.floor(available / time_step + _STEP_ROUNDING_TOLERANCE)
    return steps, available - steps * time_step


def fixed_color_range(previous: ColorRange | None, field: np.ndarray, ambient_c: float, initial_c: float) -> ColorRange:
    """Skala tylko się rozszerza, a od nowa zaczyna się po restarcie, gdy `previous` jest puste."""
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
    """Prawie jednorodne pole dostaje skalę szerszą od siebie, bo zerowej rozpiętości nie da się narysować."""
    low = float(np.min(field))
    high = float(np.max(field))
    if high - low >= AUTO_COLOR_SPAN_MIN:
        return ColorRange(low, high)
    middle = (low + high) / 2
    return ColorRange(middle - AUTO_COLOR_SPAN_MIN / 2, middle + AUTO_COLOR_SPAN_MIN / 2)


def next_heater_mode(previous_mode: bool, old_kind: ScenarioKind | None, new_kind: ScenarioKind) -> bool:
    """Wejście do płytki do grzania włącza nagrzewnicę, a wyjście z niej wyłącza. Inne przejścia zachowują jej stan.
    `old_kind` jest puste przy starcie aplikacji."""
    if new_kind not in HEATER_SCENARIOS:
        return False
    if new_kind == ScenarioKind.HEATING_PLATE and old_kind != ScenarioKind.HEATING_PLATE:
        return True
    if old_kind == ScenarioKind.HEATING_PLATE and new_kind != ScenarioKind.HEATING_PLATE:
        return False
    return previous_mode


class SimulationSession:
    """Każdy scenariusz pamięta swoje ostatnie ustawienia, a nagrzewnica ma jedne wspólne."""

    def __init__(self, config: SimulationConfig) -> None:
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
        return self._scenario

    @property
    def settings(self) -> ScenarioSettings:
        return self._settings[self._scenario]

    @property
    def material(self) -> Material | None:
        plate = self.settings.plate
        return None if plate is None else self._config.materials[plate.material_key]

    @property
    def materials(self) -> Mapping[str, Material]:
        return self._config.materials

    @property
    def grid(self) -> Grid:
        return self._grid

    @property
    def probe_points(self) -> tuple[ProbePoint, ...]:
        return self._probes

    @property
    def time(self) -> float:
        return self._time

    @property
    def heater_mode(self) -> bool:
        return self._heater_mode

    @property
    def heater_settings(self) -> HeaterSettings:
        return self._heater_settings

    def slider_value(self, key: SettingKey) -> float | None:
        """`None`, gdy scenariusz nie ma płytki albo źródła, których dotyczy suwak."""
        row = SLIDERS[key]
        record = self._record(row.section)
        return None if record is None else getattr(record, row.field)

    def slider_range(self, key: SettingKey, full_grid: bool = False) -> Range:
        """Zakres z tabeli, zawężony przez materiał, płytkę i bok źródła."""
        bounds = slider_range(key, self._scenario, full_grid)
        plate, source = self.settings.plate, self.settings.source
        if plate is not None and key == SettingKey.HEAT_TRANSFER:
            material = self._config.materials[plate.material_key]
            return Range(bounds.low, max_heat_transfer(material, plate.thickness_m))
        if plate is None or source is None:
            return bounds
        if key == SettingKey.SOURCE_SIZE:
            return Range(bounds.low, max_source_size(plate))
        if key == SettingKey.SOURCE_CENTER_X:
            return source_center_range(source.size_m, plate.width_m)
        if key == SettingKey.SOURCE_CENTER_Y:
            return source_center_range(source.size_m, plate.height_m)
        return bounds

    def apply_changes(self, changes: Mapping[SettingKey, float | str]) -> bool:
        """Wpisuje zmiany po kolei, bo te po zmianie scenariusza trafiają już do nowego. Zwraca, czy był restart.
        Bez restartu pole i czas zostają."""
        restarts = False
        for key, value in changes.items():
            self._write_setting(key, value)
            restarts = restarts or key == SettingKey.SCENARIO or (key in SLIDERS and SLIDERS[key].restarts)
        if restarts:
            self.restart()
        elif (self._current_coefficients(), self.settings.time_step) != (self._coefficients, self._solver_time_step):
            self._rebuild_solver()
        return restarts

    def set_heater_mode(self, enabled: bool) -> None:
        if enabled and self._scenario not in HEATER_SCENARIOS:
            raise ValueError(f"Nagrzewnica nie działa w scenariuszu {self._scenario.value}")
        self._heater_mode = enabled

    def restart(self) -> None:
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
        """Ciepło jest sumowane trapezem w czasie, tak jak liczy je metoda Cranka-Nicolsona."""
        settings = self.settings
        steps, self._time_debt = steps_for_frame(self._time_debt, settings.tempo, settings.time_step)
        heater_power = self._heater_power(heater)
        heater_total = float(heater_power.sum())
        # współczynniki są już po zmianach na żywo, te same co dla energii na końcu klatki
        energy_start = self._energy()
        heat_source = heat_heater = heat_surface = heat_edges = 0.0
        surface_start, edges_start = self._heat_loss()
        for _ in range(steps):
            source_start, source_end = self._source_powers(settings.source, settings.time_step)
            power_start, power_end = self._step_powers(heater_power, source_start, source_end)
            self._field = self._solver.advance(self._field, power_start, power_end)
            self._time += settings.time_step
            surface_end, edges_end = self._heat_loss()
            heat_source += settings.time_step * (source_start + source_end) / 2
            heat_heater += settings.time_step * heater_total
            heat_surface += settings.time_step * (surface_start + surface_end) / 2
            heat_edges += settings.time_step * (edges_start + edges_end) / 2
            surface_start, edges_start = surface_end, edges_end
        return self._frame(steps, energy_start, heat_source, heat_heater, heat_surface, heat_edges)

    def current_frame(self) -> FrameResult:
        """Wynik bez kroku czasu, do odświeżenia widoku w pauzie i po restarcie."""
        return self._frame(0, self._energy(), 0.0, 0.0, 0.0, 0.0)

    def _record(self, section: Section) -> ScenarioSettings | PlateSettings | SourceSettings | HeaterSettings | None:
        if section == "heater":
            return self._heater_settings
        if section == "scenario":
            return self.settings
        return self.settings.plate if section == "plate" else self.settings.source

    def _write_setting(self, key: SettingKey, value: float | str) -> None:
        if key == SettingKey.SCENARIO:
            new_kind = ScenarioKind(str(value))
            self._heater_mode = next_heater_mode(self._heater_mode, self._scenario, new_kind)
            self._scenario = new_kind
        elif key == SettingKey.MATERIAL:
            if value not in self._config.materials:
                raise ValueError(f"Nieznany materiał: {value}")
            self._write_field(key, "plate", "material_key", str(value))
        elif key == SettingKey.SOURCE_PROFILE:
            self._write_field(key, "source", "profile", SourceProfile(str(value)))
        else:
            number = round(float(value)) if key == SettingKey.GRID_NODES else float(value)
            self._write_field(key, SLIDERS[key].section, SLIDERS[key].field, number)

    def _write_field(self, key: SettingKey, section: Section, field: str, value: object) -> None:
        record = self._record(section)
        if record is None:
            raise ValueError(f"Ustawienie {key.value} nie dotyczy scenariusza {self._scenario.value}")
        changes: dict[str, Any] = {field: value}
        changed: Any = replace(record, **changes)
        if section == "heater":
            self._heater_settings = changed
            return
        # "plate" i "source" to także nazwy pól w ScenarioSettings
        settings = changed if section == "scenario" else replace(self.settings, **{section: changed})
        self._settings[self._scenario] = self._fit_to_plate(settings)

    def _fit_to_plate(self, settings: ScenarioSettings) -> ScenarioSettings:
        """Obcina `h` do granicy Biota i dociąga źródło do płytki."""
        plate, source = settings.plate, settings.source
        if plate is None:
            return settings
        heat_transfer_max = max_heat_transfer(self._config.materials[plate.material_key], plate.thickness_m)
        return replace(
            settings,
            plate=replace(plate, heat_transfer_w_m2k=min(plate.heat_transfer_w_m2k, heat_transfer_max)),
            source=None if source is None else fit_source_to_plate(source, plate),
        )

    def _current_coefficients(self) -> PlateCoefficients:
        plate = self.settings.plate
        if plate is None:
            return ACADEMIC_COEFFICIENTS
        return plate_coefficients(self._config.materials[plate.material_key], plate)

    def _rebuild_solver(self) -> None:
        self._coefficients = self._current_coefficients()
        self._solver_time_step = self.settings.time_step
        self._solver = CrankNicolsonSolver(self._grid, self._coefficients, self._solver_time_step)

    def _heater_power(self, heater: HeaterInput) -> np.ndarray:
        if not (self._heater_mode and heater.active):
            return self._zero_power
        return heater_power_w(self._grid, heater, self._heater_settings)

    def _source_powers(self, source: SourceSettings | None, time_step: float) -> tuple[float, float]:
        if source is None:
            return 0.0, 0.0
        return source_power_w(source, self._time), source_power_w(source, self._time + time_step)

    def _step_powers(
        self, heater_power: np.ndarray, source_start: float, source_end: float
    ) -> tuple[np.ndarray, np.ndarray]:
        if self._source_distribution is None:
            return heater_power, heater_power
        return (
            self._source_distribution * source_start + heater_power,
            self._source_distribution * source_end + heater_power,
        )

    def _heat_loss(self) -> tuple[float, float]:
        if self.settings.plate is None:
            return 0.0, 0.0
        return surface_and_edge_loss_w(self._field, self._grid, self._coefficients)

    def _energy(self) -> float:
        if self.settings.plate is None:
            return 0.0
        return plate_energy_j(self._field, self._grid, self._coefficients)

    def _frame(
        self, steps: int, energy_start: float, source: float, heater: float, surface: float, edges: float
    ) -> FrameResult:
        """`source`, `heater`, `surface` i `edges` to ciepło z kroków tej klatki w J."""
        field = self._field
        max_temperature = float(np.max(field))
        plate, material = self.settings.plate, self.material
        if plate is None or material is None:
            error = error_norms(field, exact_academic_field(self._grid, self._time))
            over_limit = False
            color_range = ACADEMIC_COLOR_RANGE
        else:
            error = None
            over_limit = is_over_limit(max_temperature, material)
            color_range = fixed_color_range(
                self._fixed_range, field, plate.ambient_temperature_c, plate.initial_temperature_c
            )
            self._fixed_range = color_range
        return FrameResult(
            generation=self._generation,
            time=self._time,
            steps=steps,
            duration_s=steps * self.settings.time_step,
            field=field,
            max_temperature=max_temperature,
            probe_values=tuple(float(field[probe.index_x, probe.index_y]) for probe in self._probes),
            error=error,
            over_limit=over_limit,
            fixed_color_range=color_range,
            energy_j=self._energy(),
            energy_start_j=energy_start,
            heat_source_j=source,
            heat_heater_j=heater,
            heat_surface_j=surface,
            heat_edges_j=edges,
        )
