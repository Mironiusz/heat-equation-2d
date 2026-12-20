"""Filmy do części prezentacji o aplikacji. Część z nich ma obok plik JSON z liczbami dla slajdu."""

import math
from pathlib import Path

import numpy as np
from PySide6.QtCore import QRect, QSize

from aplikacja import ApplicationRecorder
from encoder import FRAMES_PER_SECOND, FilmWriter
from heat2d.gui.panels import PowerBalancePanel
from heat2d.model import ColorRange, HeaterInput
from heat2d.settings import ScenarioKind, SettingKey, SourceProfile
from palnik import LETTER_GAP, heater_path, word_strokes
from panele import PanelPlace, compose_panels, create_panel
from sesja import (
    IDLE_HEATER,
    film_second,
    heat_row,
    iterate_frames,
    require_rounded,
    start_session,
    write_film_data,
)

_FRAME_TIME = 1 / FRAMES_PER_SECOND


def render_application(output: Path) -> None:
    """Mysz grzeje płytkę po ósemce, a w połowie filmu aluminium zmienia się w stal nierdzewną."""
    frames, change_at, release_at = (round(seconds * FRAMES_PER_SECOND) for seconds in (20.0, 10.0, 18.0))
    recorder = ApplicationRecorder(
        {SettingKey.HEATER_POWER: 120.0, SettingKey.TEMPO: 0.08, SettingKey.THICKNESS: 0.001}
    )
    with FilmWriter(output / "aplikacja.webm", "3M") as writer:
        for k in range(frames):
            angle = 2 * math.pi * k / (6.0 * FRAMES_PER_SECOND)
            spot = (0.10 + 0.060 * math.sin(2 * angle), 0.10 + 0.060 * math.sin(angle))
            recorder.move_mouse(*spot)
            # Palnik rusza od drugiej klatki. Na zimnej płytce wykres rozciągnąłby błędy zaokrągleń na całą wysokość
            # i wyglądałoby to na rosnącą temperaturę.
            if k == 1:
                recorder.press_mouse(*spot)
            if k == release_at:
                recorder.release_mouse(*spot)
            if k == change_at:
                recorder.change({SettingKey.MATERIAL: "stainless_304"})
            if k:
                recorder.advance()
            writer.add(recorder.grab())
    recorder.close()


def render_fan(output: Path) -> None:
    """Procesor rozgrzany do 176 stopni, któremu ktoś włącza wentylator. Drugi film to powiększony bilans mocy
    z osobnej sesji, która dostaje te same ustawienia i liczy te same klatki."""
    warm_up_s, heat_transfer = 900.0, 60.0
    settings: dict[SettingKey, float | str] = {
        SettingKey.SCENARIO: str(ScenarioKind.HEATED_ELEMENT),
        SettingKey.SOURCE_PROFILE: str(SourceProfile.CONSTANT),
        SettingKey.SOURCE_POWER: 30.0,
        SettingKey.SOURCE_SIZE: 0.03,
        SettingKey.TIME_STEP: 0.5,
        SettingKey.TEMPO: 2.0,
    }
    # suwak h jedzie w czasie tak krótkim, że płytka nie zdąży ostygnąć
    switching: list[dict[SettingKey, float | str]] = [
        {SettingKey.HEAT_TRANSFER: float(value), SettingKey.TIME_STEP: 0.001, SettingKey.TEMPO: 0.001}
        for value in np.linspace(10.0, heat_transfer, FRAMES_PER_SECOND)
    ]
    # potem jedna klatka to sekunda symulacji
    cooling: list[dict[SettingKey, float | str]] = [{SettingKey.TIME_STEP: 0.5, SettingKey.TEMPO: 1.0}] * 300

    recorder = ApplicationRecorder(settings)
    session = start_session(settings)
    balance = create_panel(PowerBalancePanel, QSize(1120, 630))
    for _ in range(round(warm_up_s / 2.0)):
        recorder.advance()
        balance.append(session.advance_frame(IDLE_HEATER))

    times, transfers, hottest = [], [], []
    place = PanelPlace(balance, QRect(0, 0, 1120, 630))
    with (
        FilmWriter(output / "wentylator.webm", "3M") as window_film,
        FilmWriter(output / "wentylator-bilans.webm", "1500k") as balance_film,
    ):
        for changes in (*switching, *cooling):
            recorder.change(changes)
            recorder.advance()
            window_film.add(recorder.grab())
            session.apply_changes(changes)
            balance.append(session.advance_frame(IDLE_HEATER))
            balance_film.add(compose_panels([place], 1120, 630))
            frame = recorder.frame
            times.append(round(frame.time - warm_up_s, 1))
            transfers.append(round(float(changes.get(SettingKey.HEAT_TRANSFER, heat_transfer))))
            hottest.append(round(frame.max_temperature, 1))
    recorder.close()

    marks = [film_second(times, after_s) for after_s in (0.0, 60.0, 300.0)]
    for mark_s, shown_c in zip(marks, (176, 74, 56), strict=True):
        require_rounded(f"wentylator, {mark_s} s filmu", hottest[round(mark_s * FRAMES_PER_SECOND)], shown_c, 0)
    write_film_data(
        output / "wentylator.json",
        {
            "fps": FRAMES_PER_SECOND,
            "marks_s": marks,
            "time_s": times,
            "heat_transfer": transfers,
            "max_temperature_c": hottest,
        },
    )


def render_writing(output: Path) -> None:
    """Ten sam palnik pisze HEAT na stali nierdzewnej i na miedzi, a potem obie płytki stygną w czasie rzeczywistym."""
    plate_width, plate_height, margin, letter_height = 0.30, 0.15, 0.03, 0.085
    word = "HEAT"
    letter_width = (plate_width - 2 * margin) / (len(word) + LETTER_GAP * (len(word) - 1))
    strokes = word_strokes(word, (margin, (plate_height - letter_height) / 2), (letter_width, letter_height))
    writing = heater_path(strokes, speed=0.20, jump_frames=2)
    sessions = [
        start_session(
            {
                SettingKey.SCENARIO: str(ScenarioKind.HEATING_PLATE),
                SettingKey.MATERIAL: key,
                SettingKey.PLATE_WIDTH: plate_width,
                SettingKey.PLATE_HEIGHT: plate_height,
                SettingKey.THICKNESS: 0.001,
                SettingKey.HEATER_POWER: 120.0,
                SettingKey.HEATER_RADIUS: 0.006,
                SettingKey.GRID_NODES: 400.0,
                SettingKey.TIME_STEP: _FRAME_TIME / 2,
                SettingKey.TEMPO: _FRAME_TIME,
            }
        )
        for key in ("stainless_304", "copper")
    ]
    first_letter = sessions[0].grid.x_m < margin + letter_width * (1 + LETTER_GAP / 2)
    excess = []
    with FilmWriter(output / "pisanie.webm", "4M") as writer:
        for frames in zip(
            *(iterate_frames(session, [*writing, *[IDLE_HEATER] * 270]) for session in sessions), strict=True
        ):
            writer.add(heat_row([frame.field for frame in frames], ColorRange(20.0, 45.0), (720, 360), gap=40))
            excess.append([float(frame.field[first_letter].max() - frame.field.mean()) for frame in frames])
    # slajd mówi, że na miedzi pierwszej litery prawie nie widać, zanim palnik skończy ostatnią
    steel, copper = excess[len(writing)]
    if copper > steel / 3:
        raise ValueError(
            f"pisanie: na miedzi litera H wystaje ponad średnią o {copper:.1f} stopnia, a na stali o {steel:.1f}"
        )


def render_laminate(output: Path) -> None:
    """Palnik stoi w jednym miejscu na laminacie. W filmie `laminat` zmieniony jest tylko materiał, a w `laminat-rekord`
    suwaki jadą na najcieńszą płytkę, pełną moc i najmniejszy promień."""
    spot, sun_surface_c = (0.10, 0.10), 5500.0
    steady = HeaterInput(True, *spot)
    settings: dict[SettingKey, float | str] = {SettingKey.TIME_STEP: 0.01, SettingKey.TEMPO: 0.03}

    warnings, hottest = _record_steady_heating(
        output / "laminat.webm", {SettingKey.MATERIAL: "fr4", **settings}, spot, [], 100
    )
    *_, copper = iterate_frames(start_session({SettingKey.MATERIAL: "copper", **settings}), [steady] * 100)
    require_rounded("laminat, miedź po 3 s", copper.max_temperature, 27, 0)
    if hottest[-1] <= 130 or not warnings[-1]:
        raise ValueError(
            f"laminat: po 3 s jest {hottest[-1]} stopni, a na slajdzie stoi ponad 130 i zapalone ostrzeżenie"
        )
    write_film_data(
        output / "laminat.json",
        {"fps": FRAMES_PER_SECOND, "marks_s": [film_second(warnings, 1)], "max_temperature_c": hottest},
    )

    sliders: list[dict[SettingKey, float | str]] = [
        {
            SettingKey.THICKNESS: float(thickness_m),
            SettingKey.HEATER_POWER: float(power_w),
            SettingKey.HEATER_RADIUS: float(radius_m),
        }
        for thickness_m, power_w, radius_m in np.linspace((0.002, 20.0, 0.010), (0.0002, 200.0, 0.002), 45)
    ]
    _, hottest = _record_steady_heating(
        output / "laminat-rekord.webm",
        {SettingKey.MATERIAL: "fr4", **settings, SettingKey.TEMPO: 0.01},
        spot,
        sliders,
        100,
    )
    if not 60_000 < hottest[-1] < 65_000:
        raise ValueError(f"laminat-rekord: po 1 s jest {hottest[-1]} stopni, a na slajdzie stoi ponad 60 tysięcy")
    write_film_data(
        output / "laminat-rekord.json",
        {"fps": FRAMES_PER_SECOND, "marks_s": [film_second(hottest, sun_surface_c)], "max_temperature_c": hottest},
    )


def _record_steady_heating(
    path: Path,
    settings: dict[SettingKey, float | str],
    spot: tuple[float, float],
    sliders: list[dict[SettingKey, float | str]],
    heating_frames: int,
) -> tuple[list[bool], list[float]]:
    """Najpierw jadą suwaki, a potem palnik grzeje w `spot`. Zwraca dla każdej klatki, czy świeci się ostrzeżenie,
    i najwyższą temperaturę."""
    recorder = ApplicationRecorder(settings)
    # suwaki jadą na pauzie, bo wykres zimnej płytki pokazałby tylko rozciągnięte błędy zaokrągleń
    if sliders:
        recorder.set_playing(False)
        recorder.advance()
    recorder.move_mouse(*spot)
    warnings, hottest = [], []
    with FilmWriter(path, "3M") as writer:
        for k in range(len(sliders) + heating_frames + 1):
            if 0 < k <= len(sliders):
                recorder.change(sliders[k - 1])
            if k == len(sliders) + 1:
                recorder.set_playing(True)
                recorder.press_mouse(*spot)
            if k:
                recorder.advance()
            writer.add(recorder.grab())
            warnings.append(recorder.frame.over_limit)
            hottest.append(round(recorder.frame.max_temperature, 1))
    recorder.close()
    return warnings, hottest
