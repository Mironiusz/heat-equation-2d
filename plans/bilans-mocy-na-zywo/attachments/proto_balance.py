"""Prototyp bilansu mocy na klatkę, liczony na obecnej sesji bez zmian w kodzie pakietu.

Uruchomienie z korzenia repozytorium: `venv/bin/python plans/bilans-mocy-na-zywo/attachments/proto_balance.py`.
Energię na początku klatki i podział strat liczy z prywatnych pól sesji, bo `FrameResult` ich jeszcze nie niesie.
"""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np

from heat2d.heat2d_config import DEFAULT_CONFIG_PATH
from heat2d.heat2d_helpers.heat2d_helpers_config_file import fetch_simulation_config
from heat2d.heat2d_helpers.heat2d_helpers_domain import resolve_plate_energy_j
from heat2d.heat2d_logic import SimulationSession
from heat2d.heat2d_records import HeaterInput, ScenarioKind, SettingKey, SourceProfile

_IDLE = HeaterInput(False, 0.0, 0.0)


@dataclass(frozen=True)
class Point:
    """Moce jednej klatki w W."""

    time: float
    supplied: float
    lost: float
    surface: float
    edges: float
    energy_rate: float


def _split_loss(session: SimulationSession) -> tuple[float, float]:
    """Ujście przez powierzchnie i przez krawędzie na końcu klatki."""
    coefficients = session._coefficients
    excess = session._field - coefficients.ambient_c
    surface = coefficients.surface_loss * float(np.vdot(session.grid.area_weights, excess))
    edges = coefficients.edge_loss * float(np.vdot(session.grid.edge_lengths, excess))
    return surface, edges


def run(
    kind: ScenarioKind, frames: int, heater: HeaterInput = _IDLE, extra: Mapping[SettingKey, float | str] | None = None, live_change: tuple[int, Mapping[SettingKey, float | str]] | None = None
) -> tuple[float, list[Point]]:
    """Liczy `frames` klatek i zwraca najgorszą resztę `|dE/dt - (P_d - P_o)| / max(|P_d|, |P_o|)` oraz moce klatek."""
    session = SimulationSession(fetch_simulation_config(DEFAULT_CONFIG_PATH))
    session.apply_changes({SettingKey.SCENARIO: kind.value, **(extra or {})})
    worst = 0.0
    points: list[Point] = []
    for index in range(frames):
        if live_change is not None and index == live_change[0]:
            session.apply_changes(live_change[1])
        energy_start = resolve_plate_energy_j(session._field, session.grid, session._coefficients)
        frame = session.advance_frame(heater)
        if frame.steps == 0:
            continue
        duration = frame.steps * session.settings.time_step
        supplied = frame.energy_supplied_j / duration
        lost = frame.energy_lost_j / duration
        energy_rate = (frame.energy_j - energy_start) / duration
        worst = max(worst, abs(energy_rate - (supplied - lost)) / max(abs(supplied), abs(lost)))
        points.append(Point(frame.time, supplied, lost, *_split_loss(session), energy_rate))
    return worst, points


def main() -> None:
    """Wypisuje wyniki prototypu dla scenariuszy z kryteriów 2, 3, 5, 6 i 7 PRD."""
    plate = fetch_simulation_config(DEFAULT_CONFIG_PATH).scenarios[ScenarioKind.HEATING_PLATE].plate
    assert plate is not None
    center = HeaterInput(True, plate.width_m / 2, plate.height_m / 2)
    near_edge = HeaterInput(True, 0.003, plate.height_m / 2)
    constant = {SettingKey.SOURCE_PROFILE: SourceProfile.CONSTANT.value}

    worst, points = run(ScenarioKind.COOLING, 400)
    first = points[0]
    print(f"stygnięcie, 400 klatek: reszta {worst:.2e}, pierwsza klatka oddana {first.lost:.3f} W, powierzchnie {first.surface:.3f} W, krawędzie {first.edges:.3f} W, dE/dt {first.energy_rate:.3f} W")
    worst, points = run(ScenarioKind.HEATING_PLATE, 400, center)
    print(f"płytka do grzania, nagrzewnica w środku, 400 klatek: reszta {worst:.2e}, dostarczona {points[-1].supplied:.4f} W")
    worst, points = run(ScenarioKind.HEATING_PLATE, 100, near_edge)
    print(f"płytka do grzania, nagrzewnica 3 mm od krawędzi, 100 klatek: reszta {worst:.2e}, dostarczona {points[-1].supplied:.4f} W")
    worst, points = run(ScenarioKind.HEATED_ELEMENT, 1900, extra=constant)
    at_900 = min(points, key=lambda point: abs(point.time - 900.0))
    gap = (at_900.supplied - at_900.lost) / at_900.supplied * 100
    print(f"element, profil stały, 1900 klatek: reszta {worst:.2e}, pierwsza klatka dE/dt {points[0].energy_rate:.4f} W")
    print(f"  t = {at_900.time:.1f} s: dostarczona {at_900.supplied:.4f} W, oddana {at_900.lost:.4f} W, różnica {gap:.3f}%, dE/dt {at_900.energy_rate:.4f} W")
    worst, points = run(ScenarioKind.HEATED_ELEMENT, 600)
    print(f"element, cykl 60 s / 60 s, 600 klatek: reszta {worst:.2e}")
    change = (20, {SettingKey.MATERIAL: "aluminum", SettingKey.THICKNESS: 0.003})
    worst, points = run(ScenarioKind.COOLING, 40, live_change=change)
    rates = ", ".join(f"{point.energy_rate:.2f}" for point in points[18:23])
    print(f"stygnięcie, stal -> aluminium i 3 mm w klatce 20: reszta {worst:.2e}, dE/dt w klatkach 18-22: {rates} W")


if __name__ == "__main__":
    main()
