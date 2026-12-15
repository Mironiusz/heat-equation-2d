"""Filmy do slajdów przykładowych: jeden liczony samym solverem, drugi nagrany z okna aplikacji."""

import math
from pathlib import Path

import numpy as np
from filmy_aplikacja import ApplicationRecorder
from filmy_encoder import FRAMES_PER_SECOND, FilmWriter
from filmy_solver import IDLE_HEATER, build_heat_image, build_session, write_film_data

from heat2d.heat2d_records import ColorRange, HeaterInput, ScenarioKind, SettingKey


def _build_arc(center: tuple[float, float], radii: tuple[float, float], start_deg: float, end_deg: float) -> list[tuple[float, float]]:
    """Punkty łuku elipsy od kąta `start_deg` do `end_deg`."""
    angles = np.radians(np.linspace(start_deg, end_deg, 24))
    return [(center[0] + radii[0] * math.cos(a), center[1] + radii[1] * math.sin(a)) for a in angles]


def _build_symbol_strokes() -> list[np.ndarray]:
    """Pociągnięcia palnika, które piszą laplasjan u (nabla, kwadrat, u) na płytce 32 x 18 cm, w metrach."""
    nabla = [(0.068, 0.152), (0.140, 0.152), (0.104, 0.080), (0.068, 0.152)]
    square = [*_build_arc((0.165, 0.153), (0.011, 0.011), 160.0, -30.0), (0.153, 0.130), (0.178, 0.130)]
    letter = [(0.206, 0.128), *_build_arc((0.224, 0.100), (0.018, 0.020), 180.0, 350.0), (0.244, 0.128), (0.244, 0.084), (0.252, 0.080)]
    return [np.array(stroke) for stroke in (nabla, square, letter)]


def _build_heater_path(strokes: list[np.ndarray], speed: float, jump_frames: int) -> list[HeaterInput]:
    """Rozkłada pociągnięcia na klatki ze stałą prędkością w m/s. Między pociągnięciami palnik jest zgaszony."""
    path: list[HeaterInput] = []
    for stroke in strokes:
        lengths = np.concatenate(([0.0], np.cumsum(np.hypot(*np.diff(stroke, axis=0).T))))
        stops = np.arange(0.0, lengths[-1], speed / FRAMES_PER_SECOND)
        path += [HeaterInput(True, float(np.interp(s, lengths, stroke[:, 0])), float(np.interp(s, lengths, stroke[:, 1]))) for s in stops]
        path += [IDLE_HEATER] * jump_frames
    return path


def render_solver_example(output: Path) -> None:
    """Palnik pisze laplasjan u na blasze ze stali nierdzewnej, a napis się rozpływa i gaśnie.

    Rozpływanie jest przyspieszane coraz mocniej, a ostatnie klatki ciemnieją do czerni, więc film zapętla się bez szwu.
    """
    melt_frames, fade_frames, frame_time = 210, 45, 1 / FRAMES_PER_SECOND
    session = build_session(
        {
            SettingKey.SCENARIO: str(ScenarioKind.HEATING_PLATE),
            SettingKey.MATERIAL: "stainless_304",
            SettingKey.PLATE_WIDTH: 0.32,
            SettingKey.PLATE_HEIGHT: 0.18,
            SettingKey.THICKNESS: 0.001,
            SettingKey.HEATER_POWER: 150.0,
            SettingKey.HEATER_RADIUS: 0.006,
            SettingKey.GRID_NODES: 640.0,
            SettingKey.TIME_STEP: frame_time / 2,
            SettingKey.TEMPO: frame_time,
        }
    )
    color_range = ColorRange(20.0, 62.0)
    with FilmWriter(output / "przyklad-solver.webm", "5M") as writer:
        for heater in _build_heater_path(_build_symbol_strokes(), speed=0.13, jump_frames=6):
            writer.add(build_heat_image(session.advance_frame(heater).field, color_range, 1280, 720))
        for k in range(melt_frames):
            session.apply_changes({SettingKey.TEMPO: frame_time * (1 + 11 * k / melt_frames)})
            brightness = min(1.0, (melt_frames - k) / fade_frames)
            writer.add(build_heat_image(session.advance_frame(IDLE_HEATER).field, color_range, 1280, 720, brightness))


def render_application_example(output: Path) -> None:
    """Okno aplikacji, w którym mysz grzeje płytkę po krzywej, a pod koniec puszcza przycisk.

    Obok filmu zapisuje najwyższą temperaturę w każdej klatce, żeby slajd pokazywał ją na żywo obok filmu.
    """
    seconds, press_s, release_s = 8.0, 0.5, 6.0
    recorder = ApplicationRecorder({SettingKey.HEATER_POWER: 120.0, SettingKey.HEATER_RADIUS: 0.010, SettingKey.TEMPO: 0.08, SettingKey.THICKNESS: 0.001})
    hottest: list[float] = []
    with FilmWriter(output / "przyklad-aplikacja.webm", "3M") as writer:
        for k in range(round(seconds * FRAMES_PER_SECOND)):
            angle = 2 * math.pi * k / (6.0 * FRAMES_PER_SECOND)
            spot = (0.10 + 0.060 * math.sin(2 * angle), 0.10 + 0.060 * math.sin(angle))
            recorder.move_mouse(*spot)
            if k == round(press_s * FRAMES_PER_SECOND):
                recorder.press_mouse(*spot)
            if k == round(release_s * FRAMES_PER_SECOND):
                recorder.release_mouse(*spot)
            writer.add(recorder.next_frame())
            hottest.append(round(recorder.window.session.current_frame().max_temperature, 1))
    recorder.close()
    write_film_data(output / "przyklad-aplikacja.json", {"fps": FRAMES_PER_SECOND, "max_temperature_c": hottest})
