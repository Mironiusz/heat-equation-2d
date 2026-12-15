"""Testy reguł domenowych: granice parametrów, cykl źródła, licznik kroków, błąd, energia, bilans mocy, skale kolorów i nagrzewnica."""

import math
from dataclasses import replace

import numpy as np
import pytest

from heat2d.heat2d_helpers.heat2d_helpers_builders import build_grid, build_plate_coefficients
from heat2d.heat2d_helpers.heat2d_helpers_domain import (
    resolve_auto_color_range,
    resolve_error_norms,
    resolve_exact_academic,
    resolve_fixed_color_range,
    resolve_heat_loss_split_w,
    resolve_heat_loss_w,
    resolve_heat_transfer_max,
    resolve_heater_mode,
    resolve_over_limit,
    resolve_plate_energy_j,
    resolve_power_balance,
    resolve_source_in_plate,
    resolve_source_power_w,
    resolve_steps_for_frame,
)
from heat2d.heat2d_records import BalanceCurve, ColorRange, FrameResult, PlateSettings, ScenarioKind, SimulationConfig, SourceProfile, SourceSettings

_CYCLE_SOURCE = SourceSettings(power_w=5.0, profile=SourceProfile.CYCLE, size_m=0.02, center_x_m=0.05, center_y_m=0.05, cycle_on_s=60.0, cycle_off_s=40.0)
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


def test_heat_transfer_max_is_fixed_for_metals_and_biot_for_fr4(simulation_config: SimulationConfig) -> None:
    """Dla metali obowiązuje stały limit 100, a dla FR4 granica Biota `0.1 * k_poprzek / d`."""
    assert resolve_heat_transfer_max(simulation_config.materials["carbon_steel"], 0.005) == 100.0
    assert resolve_heat_transfer_max(simulation_config.materials["fr4"], 0.002) == pytest.approx(14.5)
    assert resolve_heat_transfer_max(simulation_config.materials["fr4"], 0.0002) == 100.0


def test_source_in_plate_is_unchanged_or_pulled_inside() -> None:
    """Źródło na płytce zostaje bez zmian, a wystające jest dociągane bokiem i środkiem."""
    assert resolve_source_in_plate(_CYCLE_SOURCE, _PLATE) == _CYCLE_SOURCE
    shifted = resolve_source_in_plate(replace(_CYCLE_SOURCE, center_x_m=0.099, center_y_m=0.001), _PLATE)
    assert shifted.center_x_m == pytest.approx(0.09)
    assert shifted.center_y_m == pytest.approx(0.01)
    small_plate = replace(_PLATE, width_m=0.03, height_m=0.02)
    clipped = resolve_source_in_plate(replace(_CYCLE_SOURCE, size_m=0.08), small_plate)
    assert clipped.size_m == pytest.approx(0.02)
    assert clipped.center_x_m == pytest.approx(0.02)
    assert clipped.center_y_m == pytest.approx(0.01)


def test_source_power_follows_cycle_boundaries() -> None:
    """Cykl włącza moc na początku okresu i wyłącza po czasie włączenia, a stały profil daje zawsze pełną moc."""
    assert resolve_source_power_w(_CYCLE_SOURCE, 0.0) == 5.0
    assert resolve_source_power_w(_CYCLE_SOURCE, 59.999) == 5.0
    assert resolve_source_power_w(_CYCLE_SOURCE, 60.0) == 0.0
    assert resolve_source_power_w(_CYCLE_SOURCE, 99.999) == 0.0
    assert resolve_source_power_w(_CYCLE_SOURCE, 100.0) == 5.0
    constant = replace(_CYCLE_SOURCE, profile=SourceProfile.CONSTANT)
    assert resolve_source_power_w(constant, 75.0) == 5.0


def test_steps_for_frame_carry_fraction_of_step() -> None:
    """Gdy tempo nie jest wielokrotnością kroku, reszta przechodzi na kolejne klatki i suma kroków się zgadza."""
    debt = 0.0
    counts = []
    for _ in range(100):
        steps, debt = resolve_steps_for_frame(debt, 0.05, 0.02)
        counts.append(steps)
    assert counts[:4] == [2, 3, 2, 3]
    assert sum(counts) == round(0.05 * 100 / 0.02)
    assert abs(debt) < 1e-12


def test_steps_for_frame_tolerates_rounding() -> None:
    """Tempo równe trzem krokom daje trzy kroki mimo błędu zaokrąglenia `0.3 / 0.1`."""
    steps, debt = resolve_steps_for_frame(0.0, 0.3, 0.1)
    assert steps == 3
    assert abs(debt) < 1e-12


def test_error_norms_use_interior_nodes_only() -> None:
    """Rozwiązanie dokładne zanika jak `exp(-2 pi^2 t)`, a błąd liczony jest tylko po wnętrzu."""
    grid = build_grid(1.0, 1.0, 5, True)
    exact = resolve_exact_academic(grid, 0.1)
    assert exact[2, 2] == pytest.approx(math.exp(-2 * math.pi**2 * 0.1))
    field = exact.copy()
    field[0, :] += 100.0
    field[2, 2] += 0.3
    norms = resolve_error_norms(field, exact)
    assert norms.max_abs == pytest.approx(0.3)
    assert norms.rms == pytest.approx(0.1)


def test_energy_and_heat_loss(simulation_config: SimulationConfig) -> None:
    """Energia to `C * suma(w u)`, a moc oddana to ujście przez powierzchnie i krawędzie przy nadwyżce nad otoczeniem."""
    coefficients = build_plate_coefficients(simulation_config.materials["aluminum"], _PLATE)
    grid = build_grid(_PLATE.width_m, _PLATE.height_m, 21, False)
    field = np.full(grid.shape, 30.0)
    assert resolve_plate_energy_j(field, grid, coefficients) == pytest.approx(coefficients.heat_capacity * 0.008 * 30.0)
    expected_loss = 2 * 10.0 * 0.008 * 10.0 + 10.0 * 0.002 * 0.36 * 10.0
    assert resolve_heat_loss_w(field, grid, coefficients) == pytest.approx(expected_loss)
    assert resolve_heat_loss_w(np.full(grid.shape, 20.0), grid, coefficients) == pytest.approx(0.0)


def test_heat_loss_split_separates_surfaces_and_edges(simulation_config: SimulationConfig) -> None:
    """Pole jednorodne 10 K nad otoczeniem oddaje `2h * A * 10` przez powierzchnie i `h d * L * 10` przez krawędzie, razem tyle co suma."""
    coefficients = build_plate_coefficients(simulation_config.materials["aluminum"], _PLATE)
    grid = build_grid(_PLATE.width_m, _PLATE.height_m, 21, False)
    field = np.full(grid.shape, 30.0)
    surface, edges = resolve_heat_loss_split_w(field, grid, coefficients)
    assert surface == pytest.approx(2 * 10.0 * 0.008 * 10.0)
    assert edges == pytest.approx(10.0 * 0.002 * 0.36 * 10.0)
    assert surface + edges == pytest.approx(resolve_heat_loss_w(field, grid, coefficients), rel=1e-15)


def test_power_balance_divides_frame_heat_by_duration() -> None:
    """Moce klatki to jej ciepła przez czas kroków, `dE/dt` to różnica energii przez ten czas, a `values()` idzie w kolejności krzywych."""
    balance = resolve_power_balance(_FRAME)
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
    assert resolve_power_balance(replace(_FRAME, steps=0, duration_s=0.0, heat_source_j=0.0, heat_heater_j=0.0, heat_surface_j=0.0, heat_edges_j=0.0)) is None


def test_over_limit_compares_with_material_limit(simulation_config: SimulationConfig) -> None:
    """Ostrzeżenie dotyczy tylko temperatury powyżej granicznej."""
    fr4 = simulation_config.materials["fr4"]
    assert resolve_over_limit(130.5, fr4)
    assert not resolve_over_limit(130.0, fr4)
    assert not resolve_over_limit(200.0, simulation_config.materials["carbon_steel"])


def test_fixed_color_range_starts_between_ambient_and_initial() -> None:
    """Start obejmuje otoczenie i temperaturę początkową, a przy równych dostaje 10 K w górę."""
    assert resolve_fixed_color_range(None, np.full((3, 3), 200.0), 20.0, 200.0) == ColorRange(20.0, 200.0)
    assert resolve_fixed_color_range(None, np.full((3, 3), 20.0), 20.0, 20.0) == ColorRange(20.0, 30.0)


def test_fixed_color_range_only_expands() -> None:
    """Skala rozszerza się w górę i w dół, także przy chłodniejszym otoczeniu, ale nigdy się nie zawęża."""
    start = ColorRange(20.0, 30.0)
    hotter = resolve_fixed_color_range(start, np.array([[20.0, 45.0]]), 20.0, 20.0)
    assert hotter == ColorRange(20.0, 45.0)
    colder_ambient = resolve_fixed_color_range(hotter, np.array([[20.0, 25.0]]), 5.0, 20.0)
    assert colder_ambient == ColorRange(5.0, 45.0)
    colder_plate = resolve_fixed_color_range(colder_ambient, np.array([[-3.0, 21.0]]), 5.0, 20.0)
    assert colder_plate == ColorRange(-3.0, 45.0)


def test_auto_color_range_follows_frame_and_widens_uniform_field() -> None:
    """Skala automatyczna to min i max klatki, a pole jednorodne dostaje symetrycznie 0.01."""
    assert resolve_auto_color_range(np.array([[1.0, 4.0]])) == ColorRange(1.0, 4.0)
    uniform = resolve_auto_color_range(np.full((4, 4), 20.0))
    assert uniform.low == pytest.approx(19.995)
    assert uniform.high == pytest.approx(20.005)


@pytest.mark.parametrize(
    ("previous", "old_kind", "new_kind", "expected"),
    [
        (False, None, ScenarioKind.HEATING_PLATE, True),
        (False, None, ScenarioKind.COOLING, False),
        (True, ScenarioKind.HEATING_PLATE, ScenarioKind.COOLING, False),
        (True, ScenarioKind.HEATING_PLATE, ScenarioKind.HEATED_ELEMENT, False),
        (True, ScenarioKind.HEATING_PLATE, ScenarioKind.ACADEMIC, False),
        (False, ScenarioKind.HEATING_PLATE, ScenarioKind.HEATING_PLATE, False),
        (True, ScenarioKind.COOLING, ScenarioKind.HEATED_ELEMENT, True),
        (False, ScenarioKind.COOLING, ScenarioKind.HEATED_ELEMENT, False),
        (True, ScenarioKind.COOLING, ScenarioKind.ACADEMIC, False),
        (False, ScenarioKind.ACADEMIC, ScenarioKind.COOLING, False),
        (False, ScenarioKind.ACADEMIC, ScenarioKind.HEATING_PLATE, True),
        (False, ScenarioKind.COOLING, ScenarioKind.HEATING_PLATE, True),
    ],
)
def test_heater_mode_transitions(previous: bool, old_kind: ScenarioKind | None, new_kind: ScenarioKind, expected: bool) -> None:
    """Wejście do płytki do grzania włącza nagrzewnicę, wyjście wyłącza, akademicki zawsze wyłącza, reszta zachowuje stan."""
    assert resolve_heater_mode(previous, old_kind, new_kind) is expected
