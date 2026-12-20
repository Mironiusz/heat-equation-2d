"""Krok czasu metodą Cranka-Nicolsona rozwiązywany szybką diagonalizacją.

Równanie węzłowe cienkiej płytki:
`C * w_i * du_i/dt = -k d * (K u)_i - 2h * w_i * (u_i - T_ot) - h d * l_i * (u_i - T_ot) + p_i`,
gdzie `K = K_x (x) W_y + W_x (x) K_y` to operator samego przewodzenia. Solver dokleja do niego człon
krawędziowy `h d * l_i * u_i` jako warunek Robina (`h / k` na końcach przekątnych `K_x` i `K_y`), a część
`h d * l_i * T_ot` przenosi na prawą stronę. Operator jest separowalny, więc układ Cranka-Nicolsona rozkłada się
na dwa uogólnione problemy własne 1D `K_x V_x = W_x V_x Lambda_x` (i to samo w y),
a rozwiązanie w każdym kroku to cztery mnożenia macierzy gęstych.
"""

import numpy as np
import scipy.linalg
import scipy.sparse

from heat2d.grid import Grid, trapezoid_weights
from heat2d.physics import PlateCoefficients


def operator_1d(coordinates: np.ndarray, robin_ratio: float, dirichlet: bool) -> tuple[np.ndarray, np.ndarray]:
    """Wagi trapezowe i macierz sztywności 1D. Przy warunku Dirichleta tylko dla węzłów wnętrza,
    a bez niego z warunkiem Robina `robin_ratio = h / k` na obu końcach."""
    inverse_gaps = 1.0 / np.diff(coordinates)
    main = np.zeros(coordinates.size)
    main[:-1] += inverse_gaps
    main[1:] += inverse_gaps
    stiffness = np.diag(main) - np.diag(inverse_gaps, 1) - np.diag(inverse_gaps, -1)
    weights = trapezoid_weights(coordinates)
    if dirichlet:
        return weights[1:-1], stiffness[1:-1, 1:-1]
    stiffness[0, 0] += robin_ratio
    stiffness[-1, -1] += robin_ratio
    return weights, stiffness


class CrankNicolsonSolver:
    """Kroki dla jednej siatki, jednych współczynników i jednego kroku czasu. Po ich zmianie trzeba nowego solvera."""

    def __init__(self, grid: Grid, coefficients: PlateCoefficients, time_step: float) -> None:
        """Liczy z góry wszystko, co nie zmienia się między krokami."""
        self._dirichlet = grid.dirichlet
        self._shape = grid.shape
        self._half_step = time_step / 2

        robin_ratio = coefficients.edge_loss / coefficients.conductance
        weights_x, stiffness_x = operator_1d(grid.x_m, robin_ratio, grid.dirichlet)
        weights_y, stiffness_y = operator_1d(grid.y_m, robin_ratio, grid.dirichlet)
        values_x, self._vectors_x = scipy.linalg.eigh(stiffness_x, np.diag(weights_x))
        values_y, self._vectors_y = scipy.linalg.eigh(stiffness_y, np.diag(weights_y))

        # układ w bazie wektorów własnych jest przekątną D = (C + dt/2 * 2h) + dt/2 * k d * (lambda_x[i] + lambda_y[j])
        implicit_mass = coefficients.heat_capacity + self._half_step * coefficients.surface_loss
        half_conductance = self._half_step * coefficients.conductance
        self._diagonal = implicit_mass + half_conductance * (values_x[:, None] + values_y[None, :])

        # części prawej strony (M - dt/2 * K) u + dt * (2h * w + h d * l) * T_ot
        self._sparse_stiffness_x = scipy.sparse.csr_array(stiffness_x)
        self._stiffness_y = stiffness_y
        self._conduction_y = -half_conductance * weights_y[None, :]
        self._conduction_x = -half_conductance * weights_x[:, None]
        explicit_mass = coefficients.heat_capacity - self._half_step * coefficients.surface_loss
        self._explicit_mass = explicit_mass * np.outer(weights_x, weights_y)
        loss = coefficients.surface_loss * grid.area_weights + coefficients.edge_loss * grid.edge_lengths
        self._ambient_forcing = time_step * (loss * coefficients.ambient_c)

    def advance(self, field: np.ndarray, power_start: np.ndarray, power_end: np.ndarray) -> np.ndarray:
        """Zwraca nowe pole. Moce są w W na węzeł, na początku i na końcu kroku."""
        forcing = np.add(power_start, power_end)
        forcing *= self._half_step
        forcing += self._ambient_forcing
        if self._dirichlet:
            interior = self._solve(field[1:-1, 1:-1], forcing[1:-1, 1:-1])
            result = np.zeros(self._shape)
            result[1:-1, 1:-1] = interior
            return result
        return self._solve(field, forcing)

    def _solve(self, field: np.ndarray, forcing: np.ndarray) -> np.ndarray:
        """Mnożenie przez `K_x` jest szybsze na macierzy rzadkiej, a przez `K_y` z prawej strony na gęstej.
        Działania w miejscu oszczędzają kopie pola."""
        right = self._sparse_stiffness_x @ field
        right *= self._conduction_y
        work = field @ self._stiffness_y
        work *= self._conduction_x
        right += work
        np.multiply(self._explicit_mass, field, out=work)
        right += work
        right += forcing
        modal = self._vectors_x.T @ right @ self._vectors_y
        modal /= self._diagonal
        return self._vectors_x @ modal @ self._vectors_y.T
