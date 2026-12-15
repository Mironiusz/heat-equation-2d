"""Liczby, które padają w prezentacji, policzone sesją aplikacji heat2d z ustawieniami dostępnymi na jej suwakach.

Użycie z katalogu głównego repozytorium: `venv/Scripts/python.exe plans/prezentacja-tresc/attachments/liczby_do_slajdow.py`.
Wyniki z opisem są w `POMIARY.md` obok.
"""

import math
from collections.abc import Callable

from heat2d.heat2d_config import DEFAULT_CONFIG_PATH, HEATER_SCENARIOS
from heat2d.heat2d_helpers.heat2d_helpers_config_file import fetch_simulation_config
from heat2d.heat2d_logic import SimulationSession
from heat2d.heat2d_records import FrameResult, HeaterInput, ScenarioKind, SettingKey, SourceProfile

IDLE_HEATER = HeaterInput(False, 0.0, 0.0)


def build_session(scenario: ScenarioKind, changes: dict[SettingKey, float | str]) -> SimulationSession:
    """Zwraca sesję w wybranym scenariuszu z wartościami startowymi aplikacji i zmianami `changes`."""
    session = SimulationSession(fetch_simulation_config(DEFAULT_CONFIG_PATH))
    session.apply_changes({SettingKey.SCENARIO: str(scenario), **changes})
    session.restart()
    session.set_heater_mode(session.scenario in HEATER_SCENARIOS)
    return session


def run_until(session: SimulationSession, heater: Callable[[float], HeaterInput], end_time: float) -> FrameResult:
    """Liczy kolejne klatki do chwili `end_time`. Stan palnika w każdej klatce podaje funkcja czasu `heater`."""
    frame = session.current_frame()
    while frame.time < end_time - 1e-9:
        frame = session.advance_frame(heater(frame.time))
    return frame


def print_materials() -> None:
    """Slajd `materialy`: ten sam palnik jeździ 8 s po kółku po trzech płytkach."""

    def circle(time_s: float) -> HeaterInput:
        angle = 2 * math.pi * time_s / 4.0
        return HeaterInput(True, 0.05 + 0.026 * math.cos(angle), 0.05 + 0.026 * math.sin(angle))

    for key in ("copper", "stainless_304", "fr4"):
        changes: dict[SettingKey, float | str] = {
            SettingKey.MATERIAL: key,
            SettingKey.PLATE_WIDTH: 0.10,
            SettingKey.PLATE_HEIGHT: 0.10,
            SettingKey.HEATER_POWER: 80.0,
            SettingKey.TIME_STEP: 1 / 60,
            SettingKey.TEMPO: 1 / 30,
        }
        session = build_session(ScenarioKind.HEATING_PLATE, changes)
        material = session.materials[key]
        diffusivity = material.conductivity.value / (material.density.value * material.specific_heat.value)
        print(f"materialy, {key}: {run_until(session, circle, 8.0).max_temperature:.1f} C, dyfuzyjność {diffusivity * 1e6:.2f} mm^2/s")


def print_distance() -> None:
    """Slajd `odleglosc`: kiedy najcieplej jest w środku płytki i na prawej krawędzi po krótkim grzaniu lewej krawędzi."""
    changes: dict[SettingKey, float | str] = {
        SettingKey.MATERIAL: "carbon_steel",
        SettingKey.PLATE_WIDTH: 0.10,
        SettingKey.PLATE_HEIGHT: 0.10,
        SettingKey.HEATER_POWER: 200.0,
        SettingKey.TIME_STEP: 0.05,
        SettingKey.TEMPO: 0.1,
    }
    session = build_session(ScenarioKind.HEATING_PLATE, changes)
    frames = [session.advance_frame(HeaterInput(k < 30, 0.0, 0.05)) for k in range(4000)]
    for name, probe in (("środek, 5 cm", 0), ("prawa krawędź, 10 cm", 1)):
        hottest = max(frames, key=lambda frame: frame.probe_values[probe])
        print(f"odleglosc, {name}: najcieplej po {hottest.time:.0f} s, {hottest.probe_values[probe]:.1f} C")


def print_processor() -> None:
    """Slajdy `bilans` i `wentylator`: 30 W przy chłodzeniu h = 10, a po 900 s zmiana na żywo na h = 60."""
    changes: dict[SettingKey, float | str] = {
        SettingKey.SOURCE_PROFILE: str(SourceProfile.CONSTANT),
        SettingKey.SOURCE_POWER: 30.0,
        SettingKey.SOURCE_SIZE: 0.03,
        SettingKey.TIME_STEP: 0.5,
        SettingKey.TEMPO: 1.0,
    }
    session = build_session(ScenarioKind.HEATED_ELEMENT, changes)
    frame = run_until(session, lambda _: IDLE_HEATER, 900.0)
    print(f"bilans, 900 s bez wentylatora: {frame.max_temperature:.0f} C, oddana {frame.energy_lost_j / frame.duration_s:.2f} W")
    session.apply_changes({SettingKey.HEAT_TRANSFER: 60.0})
    for wait_s in (1.0, 60.0, 120.0, 300.0):
        frame = run_until(session, lambda _: IDLE_HEATER, 900.0 + wait_s)
        print(f"wentylator, {wait_s:.0f} s po zmianie: {frame.max_temperature:.0f} C, oddana {frame.energy_lost_j / frame.duration_s:.1f} W")


def print_writing() -> None:
    """Slajd `pisanie`: jak długo zostaje ślad po palniku, który przejechał 12 cm po płytce."""
    for key in ("stainless_304", "copper"):
        changes: dict[SettingKey, float | str] = {
            SettingKey.MATERIAL: key,
            SettingKey.THICKNESS: 0.001,
            SettingKey.HEATER_POWER: 120.0,
            SettingKey.HEATER_RADIUS: 0.006,
            SettingKey.TIME_STEP: 1 / 60,
            SettingKey.TEMPO: 1 / 30,
        }
        session = build_session(ScenarioKind.HEATING_PLATE, changes)
        start = run_until(session, lambda time_s: HeaterInput(True, 0.04 + 0.13 * time_s, 0.10), 0.12 / 0.13).time
        trace = [f"po {wait_s} s {run_until(session, lambda _: IDLE_HEATER, start + wait_s).max_temperature:.0f} C" for wait_s in (1, 3, 10)]
        print(f"pisanie, {key}: {', '.join(trace)}")


def print_laminate() -> None:
    """Slajd `laminat`: płytka startowa z innym materiałem, a potem najcieńszy laminat, najmniejszy palnik i pełna moc."""
    steady = HeaterInput(True, 0.10, 0.10)
    quick: dict[SettingKey, float | str] = {SettingKey.TIME_STEP: 0.01, SettingKey.TEMPO: 0.01}
    for key in ("fr4", "copper"):
        session = build_session(ScenarioKind.HEATING_PLATE, {SettingKey.MATERIAL: key, **quick})
        frame = run_until(session, lambda _: steady, 3.0)
        print(f"laminat, {key} po 3 s: {frame.max_temperature:.0f} C, ostrzeżenie: {frame.over_limit}")
    record: dict[SettingKey, float | str] = {
        SettingKey.MATERIAL: "fr4",
        SettingKey.THICKNESS: 0.0002,
        SettingKey.HEATER_POWER: 200.0,
        SettingKey.HEATER_RADIUS: 0.002,
        **quick,
    }
    frame = run_until(build_session(ScenarioKind.HEATING_PLATE, record), lambda _: steady, 1.0)
    print(f"laminat, rekord po 1 s: {frame.max_temperature:.0f} C")


def print_simple_loop_limit() -> None:
    """Slajd `pod-spodem`: największy stabilny krok prostej pętli na miedzi, 20 cm i 750 węzłów."""
    material = build_session(ScenarioKind.HEATING_PLATE, {}).materials["copper"]
    diffusivity = material.conductivity.value / (material.density.value * material.specific_heat.value)
    limit_s = (0.20 / 749) ** 2 / (4 * diffusivity)
    print(f"pod-spodem: krok najwyżej {limit_s * 1e3:.3f} ms, czyli {1 / limit_s:.0f} kroków na sekundę symulacji")


if __name__ == "__main__":
    for section in (print_materials, print_distance, print_processor, print_writing, print_laminate, print_simple_loop_limit):
        section()
