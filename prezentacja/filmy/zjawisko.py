"""Filmy do części prezentacji o zjawisku. Część z nich ma obok plik JSON z liczbami dla slajdu."""

from dataclasses import replace
from pathlib import Path

import numpy as np
from PySide6.QtCore import QRect, QSize
from PySide6.QtGui import QImage

from encoder import FRAMES_PER_SECOND, FilmWriter
from heat2d.gui.panels import CENTIMETERS, HeatMapPanel, PowerBalancePanel, SurfacePanel, TimePlotMode, TimePlotPanel
from heat2d.model import ColorRange, HeaterInput
from heat2d.settings import ScenarioKind, SettingKey, SourceProfile
from heat2d.simulation import SimulationSession
from palnik import circle, heater_path, symbol_strokes
from panele import PanelPlace, compose_panels, create_panel
from sesja import (
    IDLE_HEATER,
    film_second,
    heat_image,
    heat_row,
    iterate_frames,
    require_rounded,
    start_session,
    write_film_data,
)

_FRAME_TIME = 1 / FRAMES_PER_SECOND

# filmy `odleglosc` i `bilans` mają mapę ciepła po lewej, a wykres po prawej
_MAP_AND_PLOT_SIZE = (1480, 480)
_MAP_PLACE = QRect(0, 0, 640, 480)
_PLOT_PLACE = QRect(660, 0, 820, 480)


def render_title(output: Path) -> None:
    """Palnik pisze laplasjan u na stali nierdzewnej, a napis się rozpływa coraz szybciej. Ostatnie klatki ciemnieją
    do czerni, więc film zapętla się bez szwu."""
    melt_frames, fade_frames = 210, 45
    session = start_session(
        {
            SettingKey.SCENARIO: str(ScenarioKind.HEATING_PLATE),
            SettingKey.MATERIAL: "stainless_304",
            SettingKey.PLATE_WIDTH: 0.32,
            SettingKey.PLATE_HEIGHT: 0.18,
            SettingKey.THICKNESS: 0.001,
            SettingKey.HEATER_POWER: 150.0,
            SettingKey.HEATER_RADIUS: 0.006,
            SettingKey.GRID_NODES: 640.0,
            SettingKey.TIME_STEP: _FRAME_TIME / 2,
            SettingKey.TEMPO: _FRAME_TIME,
        }
    )
    color_range = ColorRange(20.0, 62.0)
    with FilmWriter(output / "tytul.webm", "5M") as writer:
        for heater in heater_path(symbol_strokes(), speed=0.13, jump_frames=6):
            writer.add(heat_image(session.advance_frame(heater).field, color_range, 1280, 720))
        for k in range(melt_frames):
            session.apply_changes({SettingKey.TEMPO: _FRAME_TIME * (1 + 11 * k / melt_frames)})
            brightness = min(1.0, (melt_frames - k) / fade_frames)
            writer.add(heat_image(session.advance_frame(IDLE_HEATER).field, color_range, 1280, 720, brightness))


def render_spots(output: Path) -> None:
    """Trzy gorące plamy rozpływają się po zgaszeniu palnika. Każda jest grzana innym promieniem, mocą i czasem,
    tak żeby na początku filmu były podobnie gorące."""
    spots = (
        (0.030, 200.0, (0.060, 0.075), 3.0),
        (0.012, 120.0, (0.145, 0.070), 0.75),
        (0.005, 60.0, (0.105, 0.135), 0.3),
    )
    seconds, checked_s = 10, 2
    session = start_session(
        {
            SettingKey.SCENARIO: str(ScenarioKind.HEATING_PLATE),
            SettingKey.MATERIAL: "stainless_304",
            SettingKey.THICKNESS: 0.001,
            SettingKey.TIME_STEP: _FRAME_TIME / 2,
            SettingKey.TEMPO: _FRAME_TIME,
        }
    )
    for radius_m, power_w, center, heating_s in spots:
        session.apply_changes({SettingKey.HEATER_RADIUS: radius_m, SettingKey.HEATER_POWER: power_w})
        for _ in range(round(heating_s * FRAMES_PER_SECOND)):
            session.advance_frame(HeaterInput(True, *center))

    color_range = ColorRange(20.0, 140.0)
    heat_map, surface = create_panel(HeatMapPanel, QSize(860, 640)), create_panel(SurfacePanel, QSize(2160, 1920))
    heat_map.set_length_unit(CENTIMETERS)
    places = [
        PanelPlace(heat_map, QRect(0, 0, 860, 640)),
        PanelPlace(surface, QRect(860, 0, 580, 640), (0.29, 0.26, 0.333, 0.414)),
    ]
    excess = []
    with FilmWriter(output / "pytanie.webm", "4M") as writer:
        for k in range(seconds * FRAMES_PER_SECOND):
            frame = session.advance_frame(IDLE_HEATER) if k else session.current_frame()
            for panel in (heat_map, surface):
                panel.update_field(frame.field, color_range, session.grid)
            heat_map.apply_scene_changes()
            excess.append([_temperature(session, frame.field, center) - color_range.low for _, _, center, _ in spots])
            writer.add(compose_panels(places, 1440, 640))
    # slajd mówi, że wąskie plamy znikają dużo szybciej niż szerokie
    wide, _, narrow = (
        1 - after / before for before, after in zip(excess[0], excess[checked_s * FRAMES_PER_SECOND], strict=True)
    )
    if wide >= 0.1 or narrow <= 0.5:
        raise ValueError(f"pytanie: po {checked_s} s szeroka plama straciła {wide:.0%} nadwyżki, a wąska {narrow:.0%}")


def render_distance(output: Path) -> None:
    """Stalowa płytka grzana 3 s przy lewej krawędzi i temperatura 5 i 10 cm dalej. W czasie grzania klatka filmu
    to 0,1 s symulacji, a potem 0,5 s."""
    heating = [HeaterInput(True, 0.0, 0.05)] * 30
    waiting = [IDLE_HEATER] * 334
    session = start_session(
        {
            SettingKey.SCENARIO: str(ScenarioKind.HEATING_PLATE),
            SettingKey.MATERIAL: "carbon_steel",
            SettingKey.PLATE_WIDTH: 0.10,
            SettingKey.PLATE_HEIGHT: 0.10,
            SettingKey.HEATER_POWER: 200.0,
            SettingKey.TIME_STEP: 0.05,
            SettingKey.TEMPO: 0.1,
        }
    )
    color_range = ColorRange(20.0, 27.5)
    heat_map, plot = _create_map(), create_panel(TimePlotPanel, _PLOT_PLACE.size())
    plot.reset(TimePlotMode.PROBES, ("5 cm", "10 cm"), "s")
    _fix_axes(plot, seconds=(-5.0, 175.0), values=(18.0, 24.5))
    times, probes = [], []
    with FilmWriter(output / "odleglosc.webm", "1500k") as writer:
        for k, frame in enumerate(iterate_frames(session, heating + waiting)):
            heat_map.update_field(frame.field, color_range, session.grid)
            # bez trzeciego punktu, w rogu płytki, bo slajd o nim nie mówi
            plot.append(replace(frame, probe_values=frame.probe_values[:2]))
            writer.add(_compose_map_and_plot(heat_map, plot))
            times.append(round(frame.time, 1))
            probes.append(frame.probe_values[:2])
            if k == len(heating):
                session.apply_changes({SettingKey.TEMPO: 0.5})

    peaks = [int(np.argmax(values)) for values in zip(*probes, strict=True)]
    for label, peak, shown_s in zip(("5 cm", "10 cm"), peaks, (38, 149), strict=True):
        require_rounded(f"odleglosc, {label}", times[peak], shown_s, 0)
    write_film_data(
        output / "odleglosc.json",
        {"fps": FRAMES_PER_SECOND, "marks_s": [film_second(times, times[peak]) for peak in peaks], "time_s": times},
    )


def render_materials(output: Path) -> None:
    """Miedź, stal nierdzewna i laminat pod takim samym palnikiem, który jeździ po kółku w czasie rzeczywistym."""
    # materiał, temperatura i dyfuzyjność ze slajdu, liczba miejsc po przecinku
    plates = (("copper", 41, 117, 0), ("stainless_304", 58, 4.0, 1), ("fr4", 110, 0.44, 2))
    sessions = [
        start_session(
            {
                SettingKey.SCENARIO: str(ScenarioKind.HEATING_PLATE),
                SettingKey.MATERIAL: key,
                SettingKey.PLATE_WIDTH: 0.10,
                SettingKey.PLATE_HEIGHT: 0.10,
                SettingKey.HEATER_POWER: 80.0,
                SettingKey.GRID_NODES: 240.0,
                SettingKey.TIME_STEP: _FRAME_TIME / 2,
                SettingKey.TEMPO: _FRAME_TIME,
            }
        )
        for key, *_ in plates
    ]
    heaters = circle((0.05, 0.05), radius_m=0.026, period_s=4.0, seconds=8.0)
    color_range = ColorRange(20.0, 80.0)
    hottest = []
    with FilmWriter(output / "materialy.webm", "5M") as writer:
        for frames in zip(*(iterate_frames(session, heaters) for session in sessions), strict=True):
            writer.add(heat_row([frame.field for frame in frames], color_range, (440, 440), gap=60))
            hottest.append([round(frame.max_temperature, 2) for frame in frames])

    for session, temperature_c, (key, shown_c, shown_diffusivity, digits) in zip(
        sessions, hottest[-1], plates, strict=True
    ):
        require_rounded(f"materialy, {key}, temperatura", temperature_c, shown_c, 0)
        require_rounded(f"materialy, {key}, dyfuzyjność", _diffusivity_mm2_s(session), shown_diffusivity, digits)
    write_film_data(output / "materialy.json", {"fps": FRAMES_PER_SECOND, "max_temperature_c": hottest})


def render_balance(output: Path) -> None:
    """Procesor, czyli aluminiowa płytka, która na środku stale dostaje 30 W, od zimnego startu do 900 s symulacji.
    Od tego stanu zaczyna się film `wentylator`."""
    session = start_session(
        {
            SettingKey.SCENARIO: str(ScenarioKind.HEATED_ELEMENT),
            SettingKey.SOURCE_PROFILE: str(SourceProfile.CONSTANT),
            SettingKey.SOURCE_POWER: 30.0,
            SettingKey.SOURCE_SIZE: 0.03,
            SettingKey.TIME_STEP: 0.5,
            SettingKey.TEMPO: 2.0,
        }
    )
    color_range = ColorRange(20.0, 180.0)
    heat_map, plot = _create_map(), create_panel(PowerBalancePanel, _PLOT_PLACE.size())
    _fix_axes(plot, seconds=(-25.0, 925.0), values=(-2.0, 33.0))
    times = []
    with FilmWriter(output / "bilans.webm", "1500k") as writer:
        for frame in iterate_frames(session, [IDLE_HEATER] * 450):
            heat_map.update_field(frame.field, color_range, session.grid)
            plot.append(frame)
            writer.add(_compose_map_and_plot(heat_map, plot))
            times.append(round(frame.time, 1))

    require_rounded("bilans, temperatura", frame.max_temperature, 176, 0)
    require_rounded("bilans, oddawana moc", frame.energy_lost_j / frame.duration_s, 29.7, 1)
    write_film_data(output / "bilans.json", {"fps": FRAMES_PER_SECOND, "time_s": times})


def _create_map() -> HeatMapPanel:
    heat_map = create_panel(HeatMapPanel, _MAP_PLACE.size())
    heat_map.set_length_unit(CENTIMETERS)
    return heat_map


def _fix_axes(
    plot: TimePlotPanel | PowerBalancePanel, seconds: tuple[float, float], values: tuple[float, float]
) -> None:
    """Wykres aplikacji sam dopasowuje osie do danych, więc skala jechałaby na filmie razem z krzywą.
    Legenda idzie w prawy dolny róg, bo w lewym górnym zasłaniałaby krzywe."""
    plot._plot_item.setRange(xRange=seconds, yRange=values, padding=0.0)
    plot._plot_item.legend.anchor(itemPos=(1, 1), parentPos=(1, 1), offset=(-8, -8))


def _compose_map_and_plot(heat_map: HeatMapPanel, plot: TimePlotPanel | PowerBalancePanel) -> QImage:
    heat_map.apply_scene_changes()
    plot.apply_scene_changes()
    return compose_panels([PanelPlace(heat_map, _MAP_PLACE), PanelPlace(plot, _PLOT_PLACE)], *_MAP_AND_PLOT_SIZE)


def _diffusivity_mm2_s(session: SimulationSession) -> float:
    material = session.material
    if material is None:
        raise ValueError("Scenariusz akademicki nie ma materiału, więc nie ma też dyfuzyjności")
    return material.conductivity / (material.density * material.specific_heat) * 1e6


def _temperature(session: SimulationSession, field: np.ndarray, point: tuple[float, float]) -> float:
    """Temperatura w węźle najbliższym punktowi płytki."""
    grid = session.grid
    return float(field[np.abs(grid.x_m - point[0]).argmin(), np.abs(grid.y_m - point[1]).argmin()])
