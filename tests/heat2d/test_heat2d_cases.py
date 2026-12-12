"""Testy scenariuszowe: zachowanie symulacji opisane kryteriami akceptacji PRD (4-8 i 11)."""

import itertools
import math

import numpy as np
import pytest

from heat2d.heat2d_helpers.heat2d_helpers_builders import build_academic_coefficients, build_grid, build_plate_coefficients
from heat2d.heat2d_helpers.heat2d_helpers_domain import resolve_error_norms, resolve_exact_academic, resolve_heat_loss_w
from heat2d.heat2d_helpers.heat2d_helpers_solver import build_crank_nicolson_solver
from heat2d.heat2d_logic import SimulationSession
from heat2d.heat2d_records import ErrorNorms, FrameResult, HeaterInput, ScenarioKind, SettingKey, SimulationConfig, SourceProfile

_IDLE_HEATER = HeaterInput(False, 0.0, 0.0)
_CONVERGENCE_GRIDS = (17, 33, 65, 129)
_CONVERGENCE_TIME = 0.125
_ORDER_RANGE = (1.9, 2.1)
_ENERGY_TOLERANCE = 1e-9
_EQUILIBRIUM_RATE = 1e-9
_EQUILIBRIUM_TOLERANCE = 1e-6


def _academic_error(grid_nodes: int) -> ErrorNorms:
    """Liczy scenariusz akademicki do `t = 0.125` przy `dt = dx / 4` i zwraca błąd po węzłach wnętrza."""
    grid = build_grid(1.0, 1.0, grid_nodes, True)
    time_step = grid.spacing_x / 4
    steps = round(_CONVERGENCE_TIME / time_step)
    solver = build_crank_nicolson_solver(grid, build_academic_coefficients(), time_step)
    field = np.outer(np.sin(math.pi * grid.x_m), np.sin(math.pi * grid.y_m))
    zero = np.zeros(grid.shape)
    for _ in range(steps):
        field = solver.advance(field, zero, zero)
    return resolve_error_norms(field, resolve_exact_academic(grid, steps * time_step))


def _run_until(session: SimulationSession, time_s: float) -> FrameResult:
    """Przesuwa sesję klatkami do zadanego czasu i zwraca ostatnią klatkę."""
    frame = session.current_frame()
    while session.time < time_s - 1e-9:
        frame = session.advance_frame(_IDLE_HEATER)
    return frame


def _spread(frame: FrameResult) -> float:
    """Rozrzut temperatury na płytce: różnica między najcieplejszym a najzimniejszym węzłem."""
    return float(np.max(frame.field) - np.min(frame.field))


def test_academic_error_decreases_with_second_order() -> None:
    """Przy zagęszczaniu siatki i kroku czasu błąd max i RMS maleje w drugim rzędzie (kryterium 5, tolerancja [1.9, 2.1])."""
    errors = [_academic_error(nodes) for nodes in _CONVERGENCE_GRIDS]
    for coarse, fine in itertools.pairwise(errors):
        assert _ORDER_RANGE[0] <= math.log2(coarse.max_abs / fine.max_abs) <= _ORDER_RANGE[1]
        assert _ORDER_RANGE[0] <= math.log2(coarse.rms / fine.rms) <= _ORDER_RANGE[1]


@pytest.mark.parametrize("kind", [ScenarioKind.COOLING, ScenarioKind.HEATED_ELEMENT, ScenarioKind.HEATING_PLATE])
def test_energy_balance_holds_with_active_heater(simulation_config: SimulationConfig, kind: ScenarioKind) -> None:
    """Po 200 krokach z aktywną nagrzewnicą zmiana energii płytki równa się ciepłu dostarczonemu minus oddanemu (kryterium 6)."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: kind.value, SettingKey.GRID_NODES: 60.0, SettingKey.TIME_STEP: 0.5, SettingKey.TEMPO: 5.0})
    session.set_heater_mode(True)
    plate = session.settings.plate
    assert plate is not None
    heater = HeaterInput(True, plate.width_m * 0.4, plate.height_m * 0.6)
    start_energy = session.current_frame().energy_j
    net_heat = 0.0
    steps = 0
    frame = session.current_frame()
    while steps < 200:
        frame = session.advance_frame(heater)
        steps += frame.steps
        net_heat += frame.energy_supplied_j - frame.energy_lost_j
    energy_change = frame.energy_j - start_energy
    assert steps == 200
    assert abs(energy_change - net_heat) <= _ENERGY_TOLERANCE * abs(energy_change)


def test_element_reaches_power_balance_at_constant_power(simulation_config: SimulationConfig) -> None:
    """Przy stałej mocy element dochodzi do równowagi, w której moc oddana równa się mocy źródła (kryterium 7)."""
    session = SimulationSession(simulation_config)
    session.apply_changes(
        {
            SettingKey.SCENARIO: ScenarioKind.HEATED_ELEMENT.value,
            SettingKey.GRID_NODES: 40.0,
            SettingKey.SOURCE_PROFILE: SourceProfile.CONSTANT.value,
            SettingKey.TIME_STEP: 1.0,
            SettingKey.TEMPO: 100.0,
        },
    )
    source = session.settings.source
    plate = session.settings.plate
    assert source is not None
    assert plate is not None
    assert session.material is not None
    previous_energy = session.current_frame().energy_j
    rate = math.inf
    frame = session.current_frame()
    while rate >= _EQUILIBRIUM_RATE:
        frame = session.advance_frame(_IDLE_HEATER)
        rate = abs(frame.energy_j - previous_energy) / session.settings.tempo / source.power_w
        previous_energy = frame.energy_j
    power_lost = resolve_heat_loss_w(frame.field, session.grid, build_plate_coefficients(session.material, plate))
    assert abs(power_lost - source.power_w) / source.power_w <= _EQUILIBRIUM_TOLERANCE


def test_copper_evens_out_temperature_faster_than_steel_without_time_reset(simulation_config: SimulationConfig) -> None:
    """Przełączenie stali na miedź nie zeruje czasu, a rozrzut po 300 s jest co najmniej dwa razy mniejszy niż na stali (kryterium 4)."""
    steel = SimulationSession(simulation_config)
    steel.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value, SettingKey.GRID_NODES: 50.0, SettingKey.TEMPO: 10.0})
    steel_spread = _spread(_run_until(steel, 300.0))
    copper = SimulationSession(simulation_config)
    copper.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value, SettingKey.GRID_NODES: 50.0, SettingKey.TEMPO: 10.0})
    _run_until(copper, 30.0)
    assert not copper.apply_changes({SettingKey.MATERIAL: "copper"})
    assert copper.time == pytest.approx(30.0)
    copper_spread = _spread(_run_until(copper, 300.0))
    assert copper_spread * 2 <= steel_spread


def test_cycle_heats_and_cools_source_center_every_60_seconds(simulation_config: SimulationConfig) -> None:
    """W cyklu 60/60 s temperatura w środku źródła rośnie w [0, 60] i [120, 180] s, a spada w [60, 120] s (kryterium 8)."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.HEATED_ELEMENT.value, SettingKey.GRID_NODES: 60.0, SettingKey.TEMPO: 5.0})
    samples = [(0.0, session.current_frame().probe_values[-1])]
    while session.time < 180.0 - 1e-9:
        frame = session.advance_frame(_IDLE_HEATER)
        samples.append((frame.time, frame.probe_values[-1]))
    for (start_time, start_value), (end_time, end_value) in itertools.pairwise(samples):
        rising = math.floor((start_time + end_time) / 2 / 60.0) % 2 == 0
        assert (end_value > start_value) is rising, (start_time, end_time)


def test_fr4_warning_appears_at_once_and_clears_below_glass_transition(simulation_config: SimulationConfig) -> None:
    """FR4 w stygnięciu przy 200 C od razu ostrzega, ostrzeżenie gaśnie poniżej 130 C, a stal przy 200 C nie ostrzega (kryterium 11)."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value, SettingKey.GRID_NODES: 50.0, SettingKey.TEMPO: 1.0})
    assert not session.current_frame().over_limit
    session.apply_changes({SettingKey.MATERIAL: "fr4"})
    frame = session.current_frame()
    assert frame.over_limit
    while frame.over_limit:
        frame = session.advance_frame(_IDLE_HEATER)
    assert frame.max_temperature < 130.0
    assert frame.time > 0.0
