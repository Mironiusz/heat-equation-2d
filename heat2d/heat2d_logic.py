"""Sesja symulacji: jedyne miejsce stanu, które spina ustawienia, buildery, solver i reguły domenowe w przebieg klatki."""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any

import numpy as np

from heat2d.heat2d_config import ACADEMIC_COLOR_RANGE, ACADEMIC_SIDE, CHANGE_EFFECTS, HEATER_SCENARIOS, STARTUP_SCENARIO
from heat2d.heat2d_helpers.heat2d_helpers_builders import (
    build_academic_coefficients,
    build_grid,
    build_heater_power,
    build_initial_field,
    build_plate_coefficients,
    build_probe_points,
    build_source_distribution,
)
from heat2d.heat2d_helpers.heat2d_helpers_domain import (
    resolve_error_norms,
    resolve_exact_academic,
    resolve_fixed_color_range,
    resolve_heat_loss_split_w,
    resolve_heat_transfer_max,
    resolve_heater_mode,
    resolve_over_limit,
    resolve_plate_energy_j,
    resolve_source_in_plate,
    resolve_source_power_w,
    resolve_steps_for_frame,
)
from heat2d.heat2d_helpers.heat2d_helpers_solver import CrankNicolsonSolver, build_crank_nicolson_solver
from heat2d.heat2d_records import (
    ChangeEffect,
    ColorRange,
    FrameResult,
    Grid,
    HeaterInput,
    HeaterSettings,
    Material,
    PlateCoefficients,
    PlateSettings,
    ProbePoint,
    ScenarioKind,
    ScenarioSettings,
    SettingKey,
    SimulationConfig,
    SourceProfile,
    SourceSettings,
)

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
_SOLVER_KEYS = frozenset({SettingKey.MATERIAL, SettingKey.HEAT_TRANSFER, SettingKey.THICKNESS, SettingKey.AMBIENT_TEMPERATURE, SettingKey.TIME_STEP})


@dataclass(frozen=True)
class _FrameHeat:
    """Składowe bilansu jednej klatki dla `_build_frame`: czas kroków, energia płytki na początku klatki i ciepła kroków w J."""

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
    return replace(record, **changes)  # type: ignore[type-var]  # R to zawsze rekord dataclass z heat2d_records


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
        self._heater_mode = resolve_heater_mode(False, None, STARTUP_SCENARIO)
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
        self._source_distribution = None if settings.source is None else build_source_distribution(self._grid, settings.source)
        self._probes = build_probe_points(self._grid, settings)
        self._zero_power = np.zeros(self._grid.shape)
        self._field = build_initial_field(self._grid, settings)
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
        steps, self._time_debt = resolve_steps_for_frame(self._time_debt, settings.tempo, settings.time_step)
        heater_power = self._build_heater_power(heater)
        heater_total = float(heater_power.sum())
        energy_start = self._resolve_energy(self._field)
        heat_source = heat_heater = heat_surface = heat_edges = 0.0
        surface_start, edges_start = self._resolve_loss(self._field)
        for _ in range(steps):
            source_start, source_end = self._resolve_source_powers(settings.source, settings.time_step)
            power_start, power_end = self._build_step_powers(heater_power, source_start, source_end)
            self._field = self._solver.advance(self._field, power_start, power_end)
            self._time += settings.time_step
            surface_end, edges_end = self._resolve_loss(self._field)
            heat_source += settings.time_step * (source_start + source_end) / 2
            heat_heater += settings.time_step * heater_total
            heat_surface += settings.time_step * (surface_start + surface_end) / 2
            heat_edges += settings.time_step * (edges_start + edges_end) / 2
            surface_start, edges_start = surface_end, edges_end
        return self._build_frame(steps, _FrameHeat(steps * settings.time_step, energy_start, heat_source, heat_heater, heat_surface, heat_edges))

    def current_frame(self) -> FrameResult:
        """Zwraca wynik bieżącego stanu bez kroku czasu, do odświeżenia widoku w pauzie i po restarcie."""
        return self._build_frame(0, _FrameHeat(0.0, self._resolve_energy(self._field), 0.0, 0.0, 0.0, 0.0))

    def _write_setting(self, key: SettingKey, value: float | str) -> None:
        """Wpisuje jedną wartość do ustawień bieżącego scenariusza albo nagrzewnicy i pilnuje ograniczeń płytki."""
        settings = self.settings
        if key == SettingKey.SCENARIO:
            new_kind = ScenarioKind(str(value))
            self._heater_mode = resolve_heater_mode(self._heater_mode, self._scenario, new_kind)
            self._scenario = new_kind
        elif key in _SCENARIO_FIELDS:
            converted = round(float(value)) if key == SettingKey.GRID_NODES else float(value)
            self._settings[self._scenario] = _replace_field(settings, _SCENARIO_FIELDS[key], converted)
        elif key in _HEATER_FIELDS:
            self._heater_settings = _replace_field(self._heater_settings, _HEATER_FIELDS[key], float(value))
        elif key in _PLATE_FIELDS:
            plate = _replace_field(self._require_plate(key), _PLATE_FIELDS[key], self._convert_plate_value(key, value))
            self._settings[self._scenario] = self._build_constrained(settings, plate, settings.source)
        else:
            converted_source = SourceProfile(str(value)) if key == SettingKey.SOURCE_PROFILE else float(value)
            source = _replace_field(self._require_source(key), _SOURCE_FIELDS[key], converted_source)
            self._settings[self._scenario] = self._build_constrained(settings, self._require_plate(key), source)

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

    def _build_constrained(self, settings: ScenarioSettings, plate: PlateSettings, source: SourceSettings | None) -> ScenarioSettings:
        """Wpisuje płytkę i źródło do ustawień scenariusza, obcinając `h` do granicy Biota i dociągając źródło do płytki."""
        heat_transfer_max = resolve_heat_transfer_max(self._config.materials[plate.material_key], plate.thickness_m)
        plate = replace(plate, heat_transfer_w_m2k=min(plate.heat_transfer_w_m2k, heat_transfer_max))
        fitted_source = None if source is None else resolve_source_in_plate(source, plate)
        return replace(settings, plate=plate, source=fitted_source)

    def _build_coefficients(self) -> PlateCoefficients:
        """Składa współczynniki równania dla bieżącego scenariusza."""
        plate = self.settings.plate
        if plate is None:
            return build_academic_coefficients()
        return build_plate_coefficients(self._config.materials[plate.material_key], plate)

    def _rebuild_solver(self) -> None:
        """Przebudowuje współczynniki i solver dla bieżącej siatki, bez ruszania pola i czasu."""
        self._coefficients = self._build_coefficients()
        self._solver: CrankNicolsonSolver = build_crank_nicolson_solver(self._grid, self._coefficients, self.settings.time_step)

    def _build_heater_power(self, heater: HeaterInput) -> np.ndarray:
        """Zwraca moc nagrzewnicy na węzłach w tej klatce, zero poza trybem nagrzewnicy albo bez wciśniętego przycisku."""
        if not (self._heater_mode and heater.active):
            return self._zero_power
        return build_heater_power(self._grid, heater, self._heater_settings)

    def _resolve_source_powers(self, source: SourceSettings | None, time_step: float) -> tuple[float, float]:
        """Zwraca moc źródła elementu na początku i na końcu bieżącego kroku, zero w scenariuszach bez źródła."""
        if source is None:
            return 0.0, 0.0
        return resolve_source_power_w(source, self._time), resolve_source_power_w(source, self._time + time_step)

    def _build_step_powers(self, heater_power: np.ndarray, source_start: float, source_end: float) -> tuple[np.ndarray, np.ndarray]:
        """Składa moc na węzłach na początku i na końcu kroku: rozkład źródła razy moc plus nagrzewnica."""
        if self._source_distribution is None:
            return heater_power, heater_power
        return self._source_distribution * source_start + heater_power, self._source_distribution * source_end + heater_power

    def _resolve_loss(self, field: np.ndarray) -> tuple[float, float]:
        """Moc oddawana do otoczenia przez powierzchnie i przez krawędzie płytki, zera w scenariuszu akademickim."""
        if self.settings.plate is None:
            return 0.0, 0.0
        return resolve_heat_loss_split_w(field, self._grid, self._coefficients)

    def _resolve_energy(self, field: np.ndarray) -> float:
        """Energia cieplna płytki bieżącymi współczynnikami, zero w scenariuszu akademickim."""
        if self.settings.plate is None:
            return 0.0
        return resolve_plate_energy_j(field, self._grid, self._coefficients)

    def _build_frame(self, steps: int, heat: _FrameHeat) -> FrameResult:
        """Składa wynik klatki: maksimum, punkty kontrolne, błąd albo ostrzeżenie, skalę stałą, energie i ciepła."""
        field = self._field
        max_temperature = float(np.max(field))
        probe_values = tuple(float(field[probe.index_x, probe.index_y]) for probe in self._probes)
        plate = self.settings.plate
        material = self.material
        if plate is None or material is None:
            error = resolve_error_norms(field, resolve_exact_academic(self._grid, self._time))
            return FrameResult(self._generation, self._time, steps, heat.duration_s, field, max_temperature, probe_values, error, False, ACADEMIC_COLOR_RANGE, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        self._fixed_range = resolve_fixed_color_range(self._fixed_range, field, plate.ambient_temperature_c, plate.initial_temperature_c)
        return FrameResult(
            generation=self._generation,
            time=self._time,
            steps=steps,
            duration_s=heat.duration_s,
            field=field,
            max_temperature=max_temperature,
            probe_values=probe_values,
            error=None,
            over_limit=resolve_over_limit(max_temperature, material),
            fixed_color_range=self._fixed_range,
            energy_j=resolve_plate_energy_j(field, self._grid, self._coefficients),
            energy_start_j=heat.energy_start_j,
            heat_source_j=heat.source_j,
            heat_heater_j=heat.heater_j,
            heat_surface_j=heat.surface_j,
            heat_edges_j=heat.edges_j,
        )
