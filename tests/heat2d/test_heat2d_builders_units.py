"""Testy builderów: siatka, operatory 1D, współczynniki, rozkład źródła, nagrzewnica, pole startowe i punkty kontrolne."""

import math

import numpy as np
import pytest

from heat2d.heat2d_helpers.heat2d_helpers_builders import (
    build_academic_coefficients,
    build_grid,
    build_heater_power,
    build_initial_field,
    build_operator_1d,
    build_plate_coefficients,
    build_probe_points,
    build_source_distribution,
)
from heat2d.heat2d_records import HeaterInput, HeaterSettings, ScenarioKind, SimulationConfig, SourceProfile, SourceSettings


def _source(size_m: float, center_x_m: float, center_y_m: float) -> SourceSettings:
    """Źródło o stałej mocy z podanym bokiem i środkiem."""
    return SourceSettings(power_w=5.0, profile=SourceProfile.CONSTANT, size_m=size_m, center_x_m=center_x_m, center_y_m=center_y_m, cycle_on_s=60.0, cycle_off_s=60.0)


def test_grid_gives_long_side_the_requested_nodes_and_nearly_square_cells() -> None:
    """Dłuższy bok ma N węzłów, a krok w obu kierunkach różni się o mniej niż 1%."""
    wide = build_grid(0.20, 0.10, 200, False)
    assert wide.shape == (200, 101)
    assert wide.spacing_x == pytest.approx(wide.spacing_y, rel=0.01)
    tall = build_grid(0.10, 0.30, 91, False)
    assert tall.shape == (31, 91)
    assert tall.spacing_x == pytest.approx(tall.spacing_y, rel=0.01)


def test_grid_keeps_minimum_nodes_on_short_side() -> None:
    """Bardzo wąska płytka ma co najmniej 2 węzły na krótszym boku, a przy Dirichlecie 3."""
    assert build_grid(0.50, 0.02, 20, False).shape == (20, 2)
    assert build_grid(1.0, 0.01, 20, True).shape == (20, 3)


def test_grid_weights_cover_area_and_perimeter() -> None:
    """Wagi węzłów sumują się do pola płytki, a długości brzegu do obwodu."""
    grid = build_grid(0.20, 0.10, 57, False)
    assert grid.area_weights.sum() == pytest.approx(0.02)
    assert grid.edge_lengths.sum() == pytest.approx(0.60)
    assert grid.edge_lengths[0, 0] == pytest.approx((grid.spacing_x + grid.spacing_y) / 2)
    assert grid.edge_lengths[5, 5] == 0.0


def test_operator_1d_with_robin_is_symmetric_and_conserves_without_robin() -> None:
    """Macierz sztywności jest symetryczna, wiersze sumują się do 0, a Robin dokłada `h / k` na końcach."""
    coordinates = np.linspace(0.0, 0.1, 11)
    weights, stiffness = build_operator_1d(coordinates, 0.5, False)
    assert weights.sum() == pytest.approx(0.1)
    assert np.allclose(stiffness, stiffness.T)
    row_sums = stiffness.sum(axis=1)
    assert row_sums[0] == pytest.approx(0.5)
    assert row_sums[-1] == pytest.approx(0.5)
    assert np.allclose(row_sums[1:-1], 0.0)
    assert stiffness[3, 4] == pytest.approx(-100.0)


def test_operator_1d_with_dirichlet_keeps_only_interior_nodes() -> None:
    """Przy Dirichlecie zostają węzły wewnętrzne z pełnymi wagami oczka."""
    weights, stiffness = build_operator_1d(np.linspace(0.0, 1.0, 6), 3.0, True)
    assert weights.shape == (4,)
    assert np.allclose(weights, 0.2)
    assert stiffness.shape == (4, 4)
    assert stiffness[0, 0] == pytest.approx(10.0)


def test_plate_and_academic_coefficients(simulation_config: SimulationConfig) -> None:
    """Współczynniki płytki to `rho c d`, `k d`, `2 h`, `h d` i temperatura otoczenia, a akademickie (1, 1, 0, 0, 0)."""
    plate = simulation_config.scenarios[ScenarioKind.COOLING].plate
    assert plate is not None
    coefficients = build_plate_coefficients(simulation_config.materials["carbon_steel"], plate)
    assert coefficients.heat_capacity == pytest.approx(7854.0 * 434.0 * 0.002)
    assert coefficients.conductance == pytest.approx(60.5 * 0.002)
    assert coefficients.surface_loss == pytest.approx(20.0)
    assert coefficients.edge_loss == pytest.approx(10.0 * 0.002)
    assert coefficients.ambient_c == 20.0
    academic = build_academic_coefficients()
    assert (academic.heat_capacity, academic.conductance, academic.surface_loss, academic.edge_loss, academic.ambient_c) == (1.0, 1.0, 0.0, 0.0, 0.0)


def test_source_distribution_sums_to_one_inside_the_square() -> None:
    """Udziały źródła sumują się do 1 i leżą tylko w kwadracie źródła."""
    grid = build_grid(0.10, 0.10, 101, False)
    share = build_source_distribution(grid, _source(0.02, 0.05, 0.05))
    assert share.sum() == pytest.approx(1.0)
    covered_x = grid.x_m[np.any(share > 0, axis=1)]
    assert covered_x.min() >= 0.04 - 1e-12
    assert covered_x.max() <= 0.06 + 1e-12


def test_source_smaller_than_cell_goes_to_nearest_node() -> None:
    """Źródło mniejsze od oczka, bez węzła w środku, oddaje całą moc najbliższemu węzłowi."""
    grid = build_grid(0.10, 0.10, 11, False)
    share = build_source_distribution(grid, _source(0.001, 0.0349, 0.051))
    assert share.sum() == 1.0
    assert share[3, 5] == 1.0


def test_heater_fully_on_plate_delivers_set_power() -> None:
    """Koło nagrzewnicy w całości na płytce oddaje dokładnie ustawioną moc, najwięcej w środku."""
    grid = build_grid(0.20, 0.20, 201, False)
    power = build_heater_power(grid, HeaterInput(True, 0.1003, 0.0951), HeaterSettings(20.0, 0.01))
    assert power.sum() == pytest.approx(20.0, rel=1e-12)
    assert np.unravel_index(np.argmax(power), power.shape) == (100, 95)


def test_heater_at_edge_loses_part_of_power() -> None:
    """Koło wystające poza płytkę oddaje płytce mniej niż ustawioną moc, ale więcej niż zero."""
    grid = build_grid(0.20, 0.20, 201, False)
    power = build_heater_power(grid, HeaterInput(True, 0.0, 0.1), HeaterSettings(20.0, 0.01))
    assert 0.0 < power.sum() < 20.0
    assert power.sum() == pytest.approx(10.0, rel=0.05)


def test_heater_smaller_than_cell_puts_power_into_nearest_node() -> None:
    """Promień mniejszy od oczka, bez punktu siatki w kole, daje całą moc najbliższemu węzłowi wnętrza."""
    grid = build_grid(0.10, 0.10, 11, False)
    power = build_heater_power(grid, HeaterInput(True, 0.0451, 0.0549), HeaterSettings(7.0, 0.002))
    assert power.sum() == pytest.approx(7.0)
    assert power[5, 5] == pytest.approx(7.0)


def test_inactive_heater_gives_zero_power() -> None:
    """Nieaktywna nagrzewnica nie daje mocy."""
    grid = build_grid(0.10, 0.10, 21, False)
    power = build_heater_power(grid, HeaterInput(False, 0.05, 0.05), HeaterSettings(20.0, 0.01))
    assert power.shape == grid.shape
    assert not power.any()


def test_initial_field_academic_and_uniform(simulation_config: SimulationConfig) -> None:
    """Akademicki startuje od sinusów z zerowym brzegiem, a scenariusze SI od jednorodnej temperatury."""
    academic = simulation_config.scenarios[ScenarioKind.ACADEMIC]
    grid = build_grid(1.0, 1.0, 11, True)
    field = build_initial_field(grid, academic)
    assert field[5, 5] == pytest.approx(1.0)
    assert field[2, 7] == pytest.approx(math.sin(0.2 * math.pi) * math.sin(0.7 * math.pi))
    assert not field[[0, -1], :].any()
    assert not field[:, [0, -1]].any()
    cooling = simulation_config.scenarios[ScenarioKind.COOLING]
    uniform = build_initial_field(build_grid(0.2, 0.1, 21, False), cooling)
    assert np.all(uniform == 200.0)


def test_probe_points_follow_layout(simulation_config: SimulationConfig) -> None:
    """Punkty kontrolne to środek, środek prawej krawędzi i prawy górny róg, a w elemencie także środek źródła."""
    cooling = simulation_config.scenarios[ScenarioKind.COOLING]
    probes = build_probe_points(build_grid(0.20, 0.10, 21, False), cooling)
    assert [(probe.index_x, probe.index_y) for probe in probes] == [(10, 5), (20, 5), (20, 10)]
    element = simulation_config.scenarios[ScenarioKind.HEATED_ELEMENT]
    element_probes = build_probe_points(build_grid(0.10, 0.10, 21, False), element)
    assert len(element_probes) == 4
    assert (element_probes[-1].index_x, element_probes[-1].index_y) == (10, 10)
    academic = simulation_config.scenarios[ScenarioKind.ACADEMIC]
    assert build_probe_points(build_grid(1.0, 1.0, 11, True), academic) == ()
