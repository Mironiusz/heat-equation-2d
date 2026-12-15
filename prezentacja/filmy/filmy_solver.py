"""Klatki filmu prosto z solvera heat2d, bez okna aplikacji: sesja z wybranymi ustawieniami i pole temperatury jako obraz."""

import json
from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path

import numpy as np
import pyqtgraph as pg
from filmy_encoder import FRAMES_PER_SECOND
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter

from heat2d.heat2d_config import COLORMAP_NAME, DEFAULT_CONFIG_PATH, HEATER_SCENARIOS
from heat2d.heat2d_helpers.heat2d_helpers_config_file import fetch_simulation_config
from heat2d.heat2d_logic import SimulationSession
from heat2d.heat2d_records import ColorRange, FrameResult, HeaterInput, SettingKey

IDLE_HEATER = HeaterInput(False, 0.0, 0.0)
"""Zgaszony palnik."""

_COLOR_LEVELS = 1024
_LOOKUP = pg.colormap.get(COLORMAP_NAME).getLookupTable(0.0, 1.0, _COLOR_LEVELS)


def build_session(changes: Mapping[SettingKey, float | str]) -> SimulationSession:
    """Zwraca sesję aplikacji z wpisanymi ustawieniami, gotową do `advance_frame`, z włączoną nagrzewnicą tam, gdzie działa.

    Zmiana scenariusza musi stać w `changes` pierwsza, bo kolejne ustawienia trafiają do bieżącego scenariusza.
    """
    session = SimulationSession(fetch_simulation_config(DEFAULT_CONFIG_PATH))
    session.apply_changes(changes)
    session.restart()
    session.set_heater_mode(session.scenario in HEATER_SCENARIOS)
    return session


def iterate_frames(session: SimulationSession, heaters: Iterable[HeaterInput]) -> Iterator[FrameResult]:
    """Kolejne klatki sesji: najpierw jej stan startowy, a potem po jednej klatce na każdy stan palnika z `heaters`."""
    yield session.current_frame()
    for heater in heaters:
        yield session.advance_frame(heater)


def build_heat_image(field: np.ndarray, color_range: ColorRange, width: int, height: int, brightness: float = 1.0) -> QImage:
    """Maluje pole temperatury kolormapą aplikacji w obrazie `width x height`. `brightness` poniżej 1 przyciemnia klatkę."""
    level = (field.T[::-1] - color_range.low) / (color_range.high - color_range.low)
    colors = _LOOKUP[(np.clip(level, 0.0, 1.0) * brightness * (_COLOR_LEVELS - 1)).astype(int)].astype(np.uint8)
    rows, columns, _ = colors.shape
    image = QImage(colors.tobytes(), columns, rows, 3 * columns, QImage.Format.Format_RGB888)
    return image.scaled(width, height, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)


def build_heat_row(fields: Sequence[np.ndarray], color_range: ColorRange, size: tuple[int, int], gap: int) -> QImage:
    """Maluje kilka pól obok siebie w tej samej skali kolorów. `size` to szerokość i wysokość jednego pola, a `gap` odstęp między polami."""
    width, height = size
    canvas = QImage(len(fields) * (width + gap) - gap, height, QImage.Format.Format_RGB888)
    canvas.fill(Qt.GlobalColor.black)
    painter = QPainter(canvas)
    for i, field in enumerate(fields):
        painter.drawImage(i * (width + gap), 0, build_heat_image(field, color_range, width, height))
    painter.end()
    return canvas


def require_rounded(label: str, actual: float, shown: float, digits: int) -> None:
    """Zgłasza `ValueError`, gdy `actual` po zaokrągleniu do `digits` miejsc jest inne niż liczba `shown` na slajdzie."""
    if round(actual, digits) != shown:
        raise ValueError(f"{label}: wyszło {actual:.{digits + 2}f}, a na slajdzie stoi {shown}")


def resolve_mark_s(values: Sequence[float], threshold: float) -> float:
    """Zwraca sekundę filmu, w której wartość klatki pierwszy raz sięga `threshold`. Gdy nie sięga nigdy, zgłasza `ValueError`."""
    reached = [k for k, value in enumerate(values) if value >= threshold]
    if not reached:
        raise ValueError(f"Żadna klatka filmu nie sięga {threshold}, najwyższa wartość to {max(values)}")
    return round(reached[0] / FRAMES_PER_SECOND, 3)


def write_film_data(path: Path, data: Mapping[str, object]) -> None:
    """Zapisuje dane do filmu jako JSON, jeden klucz w linii. Slajd czyta je według bieżącej sekundy filmu."""
    rows = ",\n".join(f"  {json.dumps(key)}: {json.dumps(value)}" for key, value in data.items())
    path.write_text(f"{{\n{rows}\n}}\n", encoding="utf-8", newline="\n")
