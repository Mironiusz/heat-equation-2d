"""Testy fizyki płytki: współczynniki, granice parametrów, cykl źródła, błąd, energia, straty i bilans mocy."""

import math
from dataclasses import replace

import numpy as np
import pytest

from heat2d.grid import build_grid
from heat2d.model import ColorRange, FrameResult, PlateSettings, SimulationConfig, SourceSettings
from heat2d.physics import (
    academic_coefficients,
    error_norms,
    exact_academic_field,
    fit_source_to_plate,
    heat_loss_w,
    is_over_limit,
    max_heat_transfer,
    plate_coefficients,
    plate_energy_j,
    power_balance,
    source_power_w,
    surface_and_edge_loss_w,
)
from heat2d.settings import BalanceCurve, ScenarioKind, SourceProfile

_CYCLE_SOURCE = SourceSettings(
    power_w=5.0,
    profile=SourceProfile.CYCLE,
    size_m=0.02,
    center_x_m=0.05,
    center_y_m=0.05,
    cycle_on_s=60.0,
    cycle_off_s=40.0,
)
_PLATE = PlateSettings("aluminum", 0.10, 0.08, 0.002, 20.0, 20.0, 10.0)
_FRAME = FrameResult(
    generation=1,
    time=12.4,
    steps=4,
    duration_s=0.4,
    field=np.zeros((2, 2)),
    max_temperature=0.0,
    probe_values=(),
    error=None,
    over_limit=False,
    fixed_color_range=ColorRange(20.0, 30.0),
    energy_j=1000.6,
    energy_start_j=1000.0,
    heat_source_j=2.0,
    heat_heater_j=0.8,
    heat_surface_j=1.2,
    heat_edges_j=0.04,
)


def test_plate_and_academic_coefficients(simulation_config: SimulationConfig) -> None:
    """Współczynniki płytki to `rho c d`, `k d`, `2 h`, `h d` i temperatura otoczenia, a akademickie (1, 1, 0, 0, 0)."""
    plate = simulation_config.scenarios[ScenarioKind.COOLING].plate
    assert plate is not None
    coefficients = plate_coefficients(simulation_config.materials["carbon_steel"], plate)
    assert coefficients.heat_capacity == pytest.approx(7854.0 * 434.0 * 0.002)
    assert coefficients.conductance == pytest.approx(60.5 * 0.002)
    assert coefficients.surface_loss == pytest.approx(20.0)
    assert coefficients.edge_loss == pytest.approx(10.0 * 0.002)
    assert coefficients.ambient_c == 20.0
    academic = academic_coefficients()
    assert (
        academic.heat_capacity,
        academic.conductance,
        academic.surface_loss,
        academic.edge_loss,
        academic.ambient_c,
    ) == (1.0, 1.0, 0.0, 0.0, 0.0)


def test_heat_transfer_max_is_fixed_for_metals_and_biot_for_fr4(simulation_config: SimulationConfig) -> None:
    """Dla metali obowiązuje stały limit 100, a dla FR4 granica Biota `0.1 * k_poprzek / d`."""
    assert max_heat_transfer(simulation_config.materials["carbon_steel"], 0.005) == 100.0
    assert max_heat_transfer(simulation_config.materials["fr4"], 0.002) == pytest.approx(14.5)
    assert max_heat_transfer(simulation_config.materials["fr4"], 0.0002) == 100.0


def test_source_in_plate_is_unchanged_or_pulled_inside() -> None:
    """Źródło na płytce zostaje bez zmian, a wystające jest dociągane bokiem i środkiem."""
    assert fit_source_to_plate(_CYCLE_SOURCE, _PLATE) == _CYCLE_SOURCE
    shifted = fit_source_to_plate(replace(_CYCLE_SOURCE, center_x_m=0.099, center_y_m=0.001), _PLATE)
    assert shifted.center_x_m == pytest.approx(0.09)
    assert shifted.center_y_m == pytest.approx(0.01)
    small_plate = replace(_PLATE, width_m=0.03, height_m=0.02)
    clipped = fit_source_to_plate(replace(_CYCLE_SOURCE, size_m=0.08), small_plate)
    assert clipped.size_m == pytest.approx(0.02)
    assert clipped.center_x_m == pytest.approx(0.02)
    assert clipped.center_y_m == pytest.approx(0.01)


def test_source_power_follows_cycle_boundaries() -> None:
    """Cykl włącza moc na początku okresu i wyłącza po czasie włączenia, a stały profil daje zawsze pełną moc."""
    assert source_power_w(_CYCLE_SOURCE, 0.0) == 5.0
    assert source_power_w(_CYCLE_SOURCE, 59.999) == 5.0
    assert source_power_w(_CYCLE_SOURCE, 60.0) == 0.0
    assert source_power_w(_CYCLE_SOURCE, 99.999) == 0.0
    assert source_power_w(_CYCLE_SOURCE, 100.0) == 5.0
    constant = replace(_CYCLE_SOURCE, profile=SourceProfile.CONSTANT)
    assert source_power_w(constant, 75.0) == 5.0


def test_error_norms_use_interior_nodes_only() -> None:
    """Rozwiązanie dokładne zanika jak `exp(-2 pi^2 t)`, a błąd liczony jest tylko po wnętrzu."""
    grid = build_grid(1.0, 1.0, 5, True)
    exact = exact_academic_field(grid, 0.1)
    assert exact[2, 2] == pytest.approx(math.exp(-2 * math.pi**2 * 0.1))
    field = exact.copy()
    field[0, :] += 100.0
    field[2, 2] += 0.3
    norms = error_norms(field, exact)
    assert norms.max_abs == pytest.approx(0.3)
    assert norms.rms == pytest.approx(0.1)


def test_energy_and_heat_loss(simulation_config: SimulationConfig) -> None:
    """Energia to `C * suma(w u)`, a moc oddana to ujście przez powierzchnie i krawędzie przy nadwyżce nad otoczeniem."""
    coefficients = plate_coefficients(simulation_config.materials["aluminum"], _PLATE)
    grid = build_grid(_PLATE.width_m, _PLATE.height_m, 21, False)
    field = np.full(grid.shape, 30.0)
    assert plate_energy_j(field, grid, coefficients) == pytest.approx(coefficients.heat_capacity * 0.008 * 30.0)
    expected_loss = 2 * 10.0 * 0.008 * 10.0 + 10.0 * 0.002 * 0.36 * 10.0
    assert heat_loss_w(field, grid, coefficients) == pytest.approx(expected_loss)
    assert heat_loss_w(np.full(grid.shape, 20.0), grid, coefficients) == pytest.approx(0.0)


def test_heat_loss_split_separates_surfaces_and_edges(simulation_config: SimulationConfig) -> None:
    """Pole jednorodne 10 K nad otoczeniem oddaje `2h * A * 10` przez powierzchnie i `h d * L * 10` przez krawędzie, razem tyle co suma."""
    coefficients = plate_coefficients(simulation_config.materials["aluminum"], _PLATE)
    grid = build_grid(_PLATE.width_m, _PLATE.height_m, 21, False)
    field = np.full(grid.shape, 30.0)
    surface, edges = surface_and_edge_loss_w(field, grid, coefficients)
    assert surface == pytest.approx(2 * 10.0 * 0.008 * 10.0)
    assert edges == pytest.approx(10.0 * 0.002 * 0.36 * 10.0)
    assert surface + edges == pytest.approx(heat_loss_w(field, grid, coefficients), rel=1e-15)


def test_power_balance_divides_frame_heat_by_duration() -> None:
    """Moce klatki to jej ciepła przez czas kroków, `dE/dt` to różnica energii przez ten czas, a `values()` idzie w kolejności krzywych."""
    balance = power_balance(_FRAME)
    assert balance is not None
    assert balance.time == 12.4
    assert (balance.supplied_w, balance.lost_w, balance.energy_rate_w) == pytest.approx((7.0, 3.1, 1.5))
    expected = {
        BalanceCurve.SUPPLIED: 7.0,
        BalanceCurve.SOURCE: 5.0,
        BalanceCurve.HEATER: 2.0,
        BalanceCurve.LOST: 3.1,
        BalanceCurve.SURFACE: 3.0,
        BalanceCurve.EDGES: 0.1,
        BalanceCurve.ENERGY_RATE: 1.5,
    }
    assert dict(zip(BalanceCurve, balance.values(), strict=True)) == pytest.approx(expected)


def test_power_balance_is_none_for_frame_without_steps() -> None:
    """Klatka bez kroków nie daje punktu bilansu."""
    assert (
        power_balance(
            replace(
                _FRAME,
                steps=0,
                duration_s=0.0,
                heat_source_j=0.0,
                heat_heater_j=0.0,
                heat_surface_j=0.0,
                heat_edges_j=0.0,
            )
        )
        is None
    )


def test_over_limit_compares_with_material_limit(simulation_config: SimulationConfig) -> None:
    """Ostrzeżenie dotyczy tylko temperatury powyżej granicznej."""
    fr4 = simulation_config.materials["fr4"]
    assert is_over_limit(130.5, fr4)
    assert not is_over_limit(130.0, fr4)
    assert not is_over_limit(200.0, simulation_config.materials["carbon_steel"])
