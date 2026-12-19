"""Testy sesji symulacji: skutki zmian ustawień, nagrzewnica, składowe bilansu klatki, liczba kroków i skale kolorów."""

import numpy as np
import pytest

from heat2d.model import ColorRange, HeaterInput, SimulationConfig
from heat2d.settings import Range, ScenarioKind, SettingKey, SourceProfile
from heat2d.simulation import SimulationSession, auto_color_range, fixed_color_range, next_heater_mode, steps_for_frame

_IDLE_HEATER = HeaterInput(False, 0.0, 0.0)


def test_startup_state_is_paused_heating_plate_at_ambient(simulation_config: SimulationConfig) -> None:
    """Start to płytka do grzania z aluminium, 20 C wszędzie, czas 0 i włączona nagrzewnica (kryterium 1 bez okna)."""
    session = SimulationSession(simulation_config)
    frame = session.current_frame()
    assert session.scenario == ScenarioKind.HEATING_PLATE
    assert session.material is not None
    assert session.material.key == "aluminum"
    assert session.heater_mode
    assert session.time == 0.0
    assert np.all(frame.field == 20.0)
    assert frame.steps == 0
    assert frame.fixed_color_range == ColorRange(20.0, 30.0)
    assert len(session.probe_points) == 3
    assert set(session.materials) == set(simulation_config.materials)


def test_restart_changes_reset_time_and_bump_generation(simulation_config: SimulationConfig) -> None:
    """Zmiana siatki, wymiaru płytki albo scenariusza startuje symulację od nowa."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value})
    start_generation = session.current_frame().generation
    session.advance_frame(_IDLE_HEATER)
    assert session.time > 0.0
    assert session.apply_changes({SettingKey.GRID_NODES: 40.0})
    assert session.time == 0.0
    assert session.grid.shape == (40, 21)
    assert session.current_frame().generation == start_generation + 1
    session.advance_frame(_IDLE_HEATER)
    assert session.apply_changes({SettingKey.PLATE_WIDTH: 0.1, SettingKey.PLATE_HEIGHT: 0.05})
    assert session.time == 0.0
    assert session.current_frame().generation == start_generation + 2


def test_live_changes_keep_field_and_time(simulation_config: SimulationConfig) -> None:
    """Zmiana materiału, h, otoczenia, kroku czasu i tempa działa na bieżącym polu bez zerowania czasu."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value, SettingKey.GRID_NODES: 30.0})
    session.advance_frame(_IDLE_HEATER)
    time_before = session.time
    field_before = session.current_frame().field.copy()
    changes: dict[SettingKey, float | str] = {
        SettingKey.MATERIAL: "copper",
        SettingKey.HEAT_TRANSFER: 20.0,
        SettingKey.AMBIENT_TEMPERATURE: 10.0,
        SettingKey.TIME_STEP: 0.2,
        SettingKey.TEMPO: 1.0,
        SettingKey.THICKNESS: 0.003,
    }
    assert not session.apply_changes(changes)
    assert session.time == time_before
    assert np.array_equal(session.current_frame().field, field_before)
    assert session.settings.time_step == 0.2
    assert session.advance_frame(_IDLE_HEATER).steps == 5


def test_initial_temperature_applies_from_next_start(simulation_config: SimulationConfig) -> None:
    """Temperatura początkowa nie zmienia bieżącego pola, działa dopiero po restarcie."""
    session = SimulationSession(simulation_config)
    assert not session.apply_changes({SettingKey.INITIAL_TEMPERATURE: 80.0})
    assert np.all(session.current_frame().field == 20.0)
    session.restart()
    assert np.all(session.current_frame().field == 80.0)


def test_heat_transfer_is_clipped_after_switch_to_fr4(simulation_config: SimulationConfig) -> None:
    """Po zmianie materiału na FR4 `h` powyżej granicy Biota jest obcinane, tak samo po zmianie grubości."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value, SettingKey.HEAT_TRANSFER: 60.0})
    session.apply_changes({SettingKey.MATERIAL: "fr4"})
    plate = session.settings.plate
    assert plate is not None
    assert plate.heat_transfer_w_m2k == pytest.approx(14.5)
    session.apply_changes({SettingKey.THICKNESS: 0.005})
    plate = session.settings.plate
    assert plate is not None
    assert plate.heat_transfer_w_m2k == pytest.approx(5.8)


def test_source_is_pulled_inside_smaller_plate(simulation_config: SimulationConfig) -> None:
    """Po zmniejszeniu płytki źródło elementu zostaje dociągnięte tak, żeby leżało na płytce."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.HEATED_ELEMENT.value})
    session.apply_changes({SettingKey.PLATE_WIDTH: 0.04})
    source = session.settings.source
    assert source is not None
    assert source.center_x_m == pytest.approx(0.03)
    session.apply_changes(
        {
            SettingKey.SOURCE_PROFILE: SourceProfile.CONSTANT.value,
            SettingKey.CYCLE_ON: 30.0,
            SettingKey.SOURCE_POWER: 2.0,
        }
    )
    source = session.settings.source
    assert source is not None
    assert (source.profile, source.cycle_on_s, source.power_w) == (SourceProfile.CONSTANT, 30.0, 2.0)


def test_slider_ranges_follow_plate_and_source(simulation_config: SimulationConfig) -> None:
    """Górę `h` ogranicza materiał z grubością, a bok i środek źródła wymiary płytki."""
    session = SimulationSession(simulation_config)
    assert session.slider_range(SettingKey.SOURCE_SIZE) == Range(0.005, 0.10)
    assert session.slider_value(SettingKey.SOURCE_SIZE) is None
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.HEATED_ELEMENT.value, SettingKey.MATERIAL: "fr4"})
    session.apply_changes({SettingKey.THICKNESS: 0.002, SettingKey.PLATE_WIDTH: 0.08, SettingKey.PLATE_HEIGHT: 0.06})
    assert session.slider_value(SettingKey.SOURCE_SIZE) == pytest.approx(0.02)
    heat_transfer = session.slider_range(SettingKey.HEAT_TRANSFER)
    assert (heat_transfer.low, heat_transfer.high) == (2.0, pytest.approx(14.5))
    assert session.slider_range(SettingKey.SOURCE_SIZE) == Range(0.005, 0.06)
    center_x, center_y = (
        session.slider_range(SettingKey.SOURCE_CENTER_X),
        session.slider_range(SettingKey.SOURCE_CENTER_Y),
    )
    assert (center_x.low, center_x.high) == (pytest.approx(0.01), pytest.approx(0.07))
    assert (center_y.low, center_y.high) == (pytest.approx(0.01), pytest.approx(0.05))
    assert session.slider_range(SettingKey.THICKNESS) == Range(0.0002, 0.005)
    assert session.slider_range(SettingKey.GRID_NODES, full_grid=True).high == 750


def test_settings_of_each_scenario_are_remembered(simulation_config: SimulationConfig) -> None:
    """Powrót do scenariusza zastaje jego ostatnie ustawienia, a nagrzewnica ma wspólne ustawienia."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value, SettingKey.MATERIAL: "copper"})
    session.apply_changes({SettingKey.HEATER_POWER: 50.0, SettingKey.HEATER_RADIUS: 0.02})
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.HEATED_ELEMENT.value})
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value})
    assert session.material is not None
    assert session.material.key == "copper"
    assert (session.heater_settings.power_w, session.heater_settings.radius_m) == (50.0, 0.02)


def test_heater_mode_rules(simulation_config: SimulationConfig) -> None:
    """Nagrzewnicy nie da się włączyć w akademickim, a w pozostałych scenariuszach przełącza się ręcznie."""
    session = SimulationSession(simulation_config)
    session.set_heater_mode(False)
    assert not session.heater_mode
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.ACADEMIC.value})
    assert not session.heater_mode
    with pytest.raises(ValueError, match="Nagrzewnica"):
        session.set_heater_mode(True)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value})
    session.set_heater_mode(True)
    assert session.heater_mode


def test_plate_and_source_settings_are_rejected_where_they_do_not_apply(simulation_config: SimulationConfig) -> None:
    """Ustawienie płytki w akademickim, źródła bez źródła i nieznany materiał są błędem."""
    session = SimulationSession(simulation_config)
    with pytest.raises(ValueError, match="source_power"):
        session.apply_changes({SettingKey.SOURCE_POWER: 3.0})
    with pytest.raises(ValueError, match="Nieznany"):
        session.apply_changes({SettingKey.MATERIAL: "wood"})
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.ACADEMIC.value})
    with pytest.raises(ValueError, match="material"):
        session.apply_changes({SettingKey.MATERIAL: "copper"})


def test_inactive_heater_does_not_change_field(simulation_config: SimulationConfig) -> None:
    """Włączony tryb nagrzewnicy bez wciśniętego przycisku nie grzeje płytki w temperaturze otoczenia."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.GRID_NODES: 30.0})
    frame = session.advance_frame(HeaterInput(False, 0.1, 0.1))
    assert frame.steps > 0
    assert np.allclose(frame.field, 20.0, rtol=0.0, atol=1e-9)
    assert frame.energy_supplied_j == 0.0


def test_active_heater_heats_only_in_heater_mode(simulation_config: SimulationConfig) -> None:
    """Aktywna nagrzewnica podnosi temperaturę pod kołem, a po wyłączeniu trybu już nie grzeje."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.GRID_NODES: 41.0})
    heated = session.advance_frame(HeaterInput(True, 0.1, 0.1))
    assert heated.field[20, 20] > 20.0
    assert heated.energy_supplied_j == pytest.approx(20.0 * heated.steps * session.settings.time_step)
    session.restart()
    session.set_heater_mode(False)
    assert np.allclose(session.advance_frame(HeaterInput(True, 0.1, 0.1)).field, 20.0, rtol=0.0, atol=1e-9)


def test_academic_frame_reports_error_and_fixed_unit_scale(simulation_config: SimulationConfig) -> None:
    """Klatka akademicka ma błąd względem rozwiązania dokładnego, skalę [0, 1] i zerowe energie."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.ACADEMIC.value, SettingKey.GRID_NODES: 21.0})
    frame = session.advance_frame(_IDLE_HEATER)
    assert frame.error is not None
    assert frame.error.max_abs < 1e-3
    assert frame.probe_values == ()
    assert frame.fixed_color_range == ColorRange(0.0, 1.0)
    assert (frame.energy_j, frame.energy_supplied_j, frame.energy_lost_j) == (0.0, 0.0, 0.0)
    assert not frame.over_limit


def test_frame_splits_supplied_and_lost_heat(simulation_config: SimulationConfig) -> None:
    """Klatka niesie czas kroków, energię na początku i ciepło osobno ze źródła, nagrzewnicy, powierzchni i krawędzi."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.GRID_NODES: 41.0})
    heater = HeaterInput(True, 0.1, 0.1)
    previous = session.advance_frame(heater)
    frame = session.advance_frame(heater)
    time_step = session.settings.time_step
    assert frame.steps > 0
    assert frame.duration_s == pytest.approx(frame.steps * time_step)
    assert frame.heat_heater_j == pytest.approx(20.0 * frame.duration_s)
    assert frame.heat_source_j == 0.0
    assert frame.energy_start_j == previous.energy_j
    assert frame.heat_surface_j > 0.0
    assert frame.heat_edges_j > 0.0
    assert frame.heat_surface_j + frame.heat_edges_j == frame.energy_lost_j
    assert frame.heat_source_j + frame.heat_heater_j == frame.energy_supplied_j


def test_current_frame_has_no_heat_and_starts_at_its_energy(simulation_config: SimulationConfig) -> None:
    """Klatka bez kroku ma zerowy czas kroków, zerowe ciepła i energię na początku równą energii płytki."""
    session = SimulationSession(simulation_config)
    session.apply_changes({SettingKey.SCENARIO: ScenarioKind.COOLING.value, SettingKey.GRID_NODES: 30.0})
    session.advance_frame(_IDLE_HEATER)
    frame = session.current_frame()
    assert (frame.steps, frame.duration_s) == (0, 0.0)
    assert (frame.heat_source_j, frame.heat_heater_j, frame.heat_surface_j, frame.heat_edges_j) == (0.0, 0.0, 0.0, 0.0)
    assert frame.energy_j > 0.0
    assert frame.energy_start_j == frame.energy_j


def test_steps_for_frame_carry_fraction_of_step() -> None:
    """Gdy tempo nie jest wielokrotnością kroku, reszta przechodzi na kolejne klatki i suma kroków się zgadza."""
    debt = 0.0
    counts = []
    for _ in range(100):
        steps, debt = steps_for_frame(debt, 0.05, 0.02)
        counts.append(steps)
    assert counts[:4] == [2, 3, 2, 3]
    assert sum(counts) == round(0.05 * 100 / 0.02)
    assert abs(debt) < 1e-12


def test_steps_for_frame_tolerates_rounding() -> None:
    """Tempo równe trzem krokom daje trzy kroki mimo błędu zaokrąglenia `0.3 / 0.1`."""
    steps, debt = steps_for_frame(0.0, 0.3, 0.1)
    assert steps == 3
    assert abs(debt) < 1e-12


def test_fixed_color_range_starts_between_ambient_and_initial() -> None:
    """Start obejmuje otoczenie i temperaturę początkową, a przy równych dostaje 10 K w górę."""
    assert fixed_color_range(None, np.full((3, 3), 200.0), 20.0, 200.0) == ColorRange(20.0, 200.0)
    assert fixed_color_range(None, np.full((3, 3), 20.0), 20.0, 20.0) == ColorRange(20.0, 30.0)


def test_fixed_color_range_only_expands() -> None:
    """Skala rozszerza się w górę i w dół, także przy chłodniejszym otoczeniu, ale nigdy się nie zawęża."""
    start = ColorRange(20.0, 30.0)
    hotter = fixed_color_range(start, np.array([[20.0, 45.0]]), 20.0, 20.0)
    assert hotter == ColorRange(20.0, 45.0)
    colder_ambient = fixed_color_range(hotter, np.array([[20.0, 25.0]]), 5.0, 20.0)
    assert colder_ambient == ColorRange(5.0, 45.0)
    colder_plate = fixed_color_range(colder_ambient, np.array([[-3.0, 21.0]]), 5.0, 20.0)
    assert colder_plate == ColorRange(-3.0, 45.0)


def test_auto_color_range_follows_frame_and_widens_uniform_field() -> None:
    """Skala automatyczna to min i max klatki, a pole jednorodne dostaje symetrycznie 0.01."""
    assert auto_color_range(np.array([[1.0, 4.0]])) == ColorRange(1.0, 4.0)
    uniform = auto_color_range(np.full((4, 4), 20.0))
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
def test_heater_mode_transitions(
    previous: bool, old_kind: ScenarioKind | None, new_kind: ScenarioKind, expected: bool
) -> None:
    """Wejście do płytki do grzania włącza nagrzewnicę, wyjście wyłącza, akademicki zawsze wyłącza, reszta zachowuje stan."""
    assert next_heater_mode(previous, old_kind, new_kind) is expected
