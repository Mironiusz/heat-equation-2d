"""Filmy do części o aplikacji: nagrania całego okna, powiększony panel z tego samego przebiegu i pisanie palnikiem."""

import math
from pathlib import Path

import numpy as np
from filmy_aplikacja import ApplicationRecorder
from filmy_encoder import FRAMES_PER_SECOND, FilmWriter
from filmy_palnik import LETTER_GAP, build_heater_path, build_word_strokes
from filmy_panele import PanelPlace, compose_panels, create_panel
from filmy_solver import (
    IDLE_HEATER,
    build_heat_row,
    build_session,
    iterate_frames,
    require_rounded,
    resolve_mark_s,
    write_film_data,
)
from PySide6.QtCore import QRect, QSize

from heat2d.gui.panels import PowerBalancePanel
from heat2d.model import ColorRange, HeaterInput
from heat2d.settings import ScenarioKind, SettingKey, SourceProfile

_FRAME_TIME = 1 / FRAMES_PER_SECOND


def render_application(output: Path) -> None:
    """Film `aplikacja`: całe okno, w którym mysz grzeje płytkę po ósemce, a w połowie ktoś zmienia materiał z aluminium na stal nierdzewną.

    Pierwsza klatka to okno na starcie symulacji, a mysz grzeje już od drugiej. Gdyby zimna płytka czekała na palnik,
    wykres rozciągnąłby na całą wysokość błędy zaokrągleń i wyglądałoby to na rosnącą temperaturę.
    """
    frames, change_at, release_at = (round(seconds * FRAMES_PER_SECOND) for seconds in (20.0, 10.0, 18.0))
    recorder = ApplicationRecorder(
        {SettingKey.HEATER_POWER: 120.0, SettingKey.TEMPO: 0.08, SettingKey.THICKNESS: 0.001}
    )
    with FilmWriter(output / "aplikacja.webm", "3M") as writer:
        for k in range(frames):
            angle = 2 * math.pi * k / (6.0 * FRAMES_PER_SECOND)
            spot = (0.10 + 0.060 * math.sin(2 * angle), 0.10 + 0.060 * math.sin(angle))
            recorder.move_mouse(*spot)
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
    """Filmy `wentylator` i `wentylator-bilans`: procesor rozgrzany do 176 stopni, któremu ktoś włącza wentylator.

    Pierwszy film to całe okno, a drugi powiększony bilans mocy z osobnej sesji, która dostaje te same ustawienia
    i liczy te same klatki. Dojście do 900 s jest liczone bez nagrywania. Potem suwak chłodzenia jedzie z 10 na 60
    w czasie tak krótkim, że płytka nie zdąży ostygnąć, a po nim każda klatka to sekunda symulacji.

    Dane do filmu to czas od włączenia wentylatora, h i najwyższa temperatura w każdej klatce oraz sekundy filmu,
    w których od włączenia mija 0, 60 i 300 s symulacji.
    """
    warm_up_s, heat_transfer = 900.0, 60.0
    settings: dict[SettingKey, float | str] = {
        SettingKey.SCENARIO: str(ScenarioKind.HEATED_ELEMENT),
        SettingKey.SOURCE_PROFILE: str(SourceProfile.CONSTANT),
        SettingKey.SOURCE_POWER: 30.0,
        SettingKey.SOURCE_SIZE: 0.03,
        SettingKey.TIME_STEP: 0.5,
        SettingKey.TEMPO: 2.0,
    }
    switching: list[dict[SettingKey, float | str]] = [
        {SettingKey.HEAT_TRANSFER: float(value), SettingKey.TIME_STEP: 0.001, SettingKey.TEMPO: 0.001}
        for value in np.linspace(10.0, heat_transfer, FRAMES_PER_SECOND)
    ]
    cooling: list[dict[SettingKey, float | str]] = [{SettingKey.TIME_STEP: 0.5, SettingKey.TEMPO: 1.0}] * 300

    recorder = ApplicationRecorder(settings)
    session = build_session(settings)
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

    marks = [resolve_mark_s(times, after_s) for after_s in (0.0, 60.0, 300.0)]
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
    """Film `pisanie`: ten sam palnik pisze HEAT na stali nierdzewnej i na miedzi, a potem obie płytki stygną, w czasie rzeczywistym.

    Gdy palnik kończy pisać, litera H na miedzi ma wystawać ponad średnią płytki najwyżej o jedną trzecią tego, co na stali,
    bo o tym mówi slajd. Inny wynik kończy się błędem `ValueError`.
    """
    plate_width, plate_height, margin, letter_height = 0.30, 0.15, 0.03, 0.085
    word = "HEAT"
    letter_width = (plate_width - 2 * margin) / (len(word) + LETTER_GAP * (len(word) - 1))
    strokes = build_word_strokes(word, (margin, (plate_height - letter_height) / 2), (letter_width, letter_height))
    writing = build_heater_path(strokes, speed=0.20, jump_frames=2)
    sessions = [
        build_session(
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
            writer.add(build_heat_row([frame.field for frame in frames], ColorRange(20.0, 45.0), (720, 360), gap=40))
            excess.append([float(frame.field[first_letter].max() - frame.field.mean()) for frame in frames])
    steel, copper = excess[len(writing)]
    if copper > steel / 3:
        raise ValueError(
            f"pisanie: na miedzi litera H wystaje ponad średnią o {copper:.1f} stopnia, a na stali o {steel:.1f}"
        )


def render_laminate(output: Path) -> None:
    """Filmy `laminat` i `laminat-rekord`: okno aplikacji, w którym palnik stoi w jednym miejscu na płytce z laminatu.

    W pierwszym zmieniony jest tylko materiał, a film to 3 s grzania. W drugim suwaki jadą na najcieńszą płytkę, pełną moc
    i najmniejszy promień, a potem palnik grzeje przez sekundę. Dane do filmów to najwyższa temperatura w każdej klatce
    i sekunda filmu, w której zapala się ostrzeżenie, a w drugim filmie płytka mija temperaturę powierzchni Słońca.
    """
    spot, sun_surface_c = (0.10, 0.10), 5500.0
    steady = HeaterInput(True, *spot)
    settings: dict[SettingKey, float | str] = {SettingKey.TIME_STEP: 0.01, SettingKey.TEMPO: 0.03}

    warnings, hottest = _record_steady_heating(
        output / "laminat.webm", {SettingKey.MATERIAL: "fr4", **settings}, spot, [], 100
    )
    *_, copper = iterate_frames(build_session({SettingKey.MATERIAL: "copper", **settings}), [steady] * 100)
    require_rounded("laminat, miedź po 3 s", copper.max_temperature, 27, 0)
    if hottest[-1] <= 130 or not warnings[-1]:
        raise ValueError(
            f"laminat: po 3 s jest {hottest[-1]} stopni, a na slajdzie stoi ponad 130 i zapalone ostrzeżenie"
        )
    write_film_data(
        output / "laminat.json",
        {"fps": FRAMES_PER_SECOND, "marks_s": [resolve_mark_s(warnings, 1)], "max_temperature_c": hottest},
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
        {"fps": FRAMES_PER_SECOND, "marks_s": [resolve_mark_s(hottest, sun_surface_c)], "max_temperature_c": hottest},
    )


def _record_steady_heating(
    path: Path,
    settings: dict[SettingKey, float | str],
    spot: tuple[float, float],
    sliders: list[dict[SettingKey, float | str]],
    heating_frames: int,
) -> tuple[list[bool], list[float]]:
    """Nagrywa okno, w którym najpierw jadą suwaki `sliders`, a potem palnik stoi w `spot` i grzeje przez `heating_frames` klatek.

    Suwaki jadą na pauzie, bo na wykresie zimnej płytki widać by było tylko rozciągnięte błędy zaokrągleń.
    Zwraca dwie listy z wartością na klatkę: czy świeci się ostrzeżenie i najwyższa temperatura.
    """
    recorder = ApplicationRecorder(settings)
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
