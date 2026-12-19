"""Testy solvera: operatory 1D i zgodność kroku z niezależnym splu na macierzy rzadkiej."""

import numpy as np
import pytest
import scipy.sparse
import scipy.sparse.linalg

from heat2d.grid import Grid, build_grid
from heat2d.model import PlateSettings, SimulationConfig
from heat2d.physics import PlateCoefficients, academic_coefficients, plate_coefficients
from heat2d.solver import build_crank_nicolson_solver, operator_1d

_TOLERANCE = 1e-10


def _reference_step(
    grid: Grid,
    coefficients: PlateCoefficients,
    time_step: float,
    field: np.ndarray,
    power_start: np.ndarray,
    power_end: np.ndarray,
) -> np.ndarray:
    """Składa układ Cranka-Nicolsona jako macierz rzadką z tych samych operatorów 1D i rozwiązuje go przez splu.

    Przy Dirichlecie liczy tylko wnętrze, a brzeg zostawia równy 0, tak jak solver aplikacji.
    """
    robin_ratio = coefficients.edge_loss / coefficients.conductance
    weights_x, stiffness_x = operator_1d(grid.x_m, robin_ratio, grid.dirichlet)
    weights_y, stiffness_y = operator_1d(grid.y_m, robin_ratio, grid.dirichlet)
    mass_x, mass_y = scipy.sparse.diags(weights_x), scipy.sparse.diags(weights_y)
    area = scipy.sparse.kron(mass_x, mass_y)
    operator = (
        coefficients.conductance * (scipy.sparse.kron(stiffness_x, mass_y) + scipy.sparse.kron(mass_x, stiffness_y))
        + coefficients.surface_loss * area
    )
    mass = coefficients.heat_capacity * area
    ambient = (
        coefficients.surface_loss * grid.area_weights + coefficients.edge_loss * grid.edge_lengths
    ) * coefficients.ambient_c
    forcing = (power_start + power_end) / 2 + ambient
    inner = (slice(1, -1), slice(1, -1)) if grid.dirichlet else (slice(None), slice(None))
    right = (mass - time_step / 2 * operator) @ field[inner].ravel() + time_step * forcing[inner].ravel()
    solution = scipy.sparse.linalg.splu((mass + time_step / 2 * operator).tocsc()).solve(right)
    result = np.zeros(grid.shape)
    result[inner] = solution.reshape(field[inner].shape)
    return result


def _relative_difference(actual: np.ndarray, expected: np.ndarray) -> float:
    """Największa różnica bezwzględna odniesiona do największej wartości wzorca."""
    return float(np.max(np.abs(actual - expected)) / np.max(np.abs(expected)))


def test_robin_step_matches_sparse_lu_on_rectangular_plate(simulation_config: SimulationConfig) -> None:
    """Krok na prostokątnej płytce z Robinem, ujściem przez powierzchnie i mocą zgadza się z splu do 1e-10."""
    plate = PlateSettings("aluminum", 0.12, 0.07, 0.0016, 20.0, 15.0, 10.0)
    coefficients = plate_coefficients(simulation_config.materials["aluminum"], plate)
    grid = build_grid(plate.width_m, plate.height_m, 41, False)
    generator = np.random.default_rng(7)
    field = 20.0 + 30.0 * generator.random(grid.shape)
    power_start = generator.random(grid.shape) * 1e-3
    power_end = generator.random(grid.shape) * 1e-3
    solver = build_crank_nicolson_solver(grid, coefficients, 0.5)
    actual = solver.advance(field, power_start, power_end)
    assert (
        _relative_difference(actual, _reference_step(grid, coefficients, 0.5, field, power_start, power_end))
        <= _TOLERANCE
    )


def test_dirichlet_step_matches_sparse_lu_and_keeps_boundary_zero() -> None:
    """Krok akademicki z Dirichletem zgadza się z splu do 1e-10, a brzeg zostaje równy 0."""
    grid = build_grid(1.0, 1.0, 33, True)
    coefficients = academic_coefficients()
    field = np.zeros(grid.shape)
    field[1:-1, 1:-1] = np.random.default_rng(3).random((31, 31))
    zero_power = np.zeros(grid.shape)
    solver = build_crank_nicolson_solver(grid, coefficients, 1e-3)
    actual = solver.advance(field, zero_power, zero_power)
    assert (
        _relative_difference(actual, _reference_step(grid, coefficients, 1e-3, field, zero_power, zero_power))
        <= _TOLERANCE
    )
    assert not actual[[0, -1], :].any()
    assert not actual[:, [0, -1]].any()


def test_advance_does_not_modify_inputs(simulation_config: SimulationConfig) -> None:
    """Krok zwraca nowe pole i nie zmienia tablic wejściowych."""
    plate = PlateSettings("copper", 0.05, 0.05, 0.002, 20.0, 20.0, 10.0)
    grid = build_grid(plate.width_m, plate.height_m, 11, False)
    solver = build_crank_nicolson_solver(grid, plate_coefficients(simulation_config.materials["copper"], plate), 0.1)
    field = np.full(grid.shape, 50.0)
    power = np.ones(grid.shape)
    solver.advance(field, power, power)
    assert np.all(field == 50.0)
    assert np.all(power == 1.0)


def test_operator_1d_with_robin_is_symmetric_and_conserves_without_robin() -> None:
    """Macierz sztywności jest symetryczna, wiersze sumują się do 0, a Robin dokłada `h / k` na końcach."""
    coordinates = np.linspace(0.0, 0.1, 11)
    weights, stiffness = operator_1d(coordinates, 0.5, False)
    assert weights.sum() == pytest.approx(0.1)
    assert np.allclose(stiffness, stiffness.T)
    row_sums = stiffness.sum(axis=1)
    assert row_sums[0] == pytest.approx(0.5)
    assert row_sums[-1] == pytest.approx(0.5)
    assert np.allclose(row_sums[1:-1], 0.0)
    assert stiffness[3, 4] == pytest.approx(-100.0)


def test_operator_1d_with_dirichlet_keeps_only_interior_nodes() -> None:
    """Przy Dirichlecie zostają węzły wewnętrzne z pełnymi wagami oczka."""
    weights, stiffness = operator_1d(np.linspace(0.0, 1.0, 6), 3.0, True)
    assert weights.shape == (4,)
    assert np.allclose(weights, 0.2)
    assert stiffness.shape == (4, 4)
    assert stiffness[0, 0] == pytest.approx(10.0)
