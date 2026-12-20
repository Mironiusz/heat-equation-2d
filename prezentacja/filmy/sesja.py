import json
from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter

from encoder import FRAMES_PER_SECOND
from heat2d.config_file import load_config
from heat2d.model import ColorRange, FrameResult, HeaterInput
from heat2d.settings import COLORMAP_NAME, DEFAULT_CONFIG_PATH, HEATER_SCENARIOS, SettingKey
from heat2d.simulation import SimulationSession

IDLE_HEATER = HeaterInput(False, 0.0, 0.0)

_COLOR_LEVELS = 1024
_LOOKUP = pg.colormap.get(COLORMAP_NAME).getLookupTable(0.0, 1.0, _COLOR_LEVELS)


def start_session(changes: Mapping[SettingKey, float | str]) -> SimulationSession:
    """Scenariusz musi być w `changes` pierwszy, bo kolejne ustawienia trafiają do bieżącego scenariusza."""
    session = SimulationSession(load_config(DEFAULT_CONFIG_PATH))
    session.apply_changes(changes)
    session.restart()
    session.set_heater_mode(session.scenario in HEATER_SCENARIOS)
    return session


def iterate_frames(session: SimulationSession, heaters: Iterable[HeaterInput]) -> Iterator[FrameResult]:
    """Stan startowy, a potem jedna klatka na każdy stan palnika."""
    yield session.current_frame()
    for heater in heaters:
        yield session.advance_frame(heater)


def heat_image(field: np.ndarray, color_range: ColorRange, width: int, height: int, brightness: float = 1.0) -> QImage:
    """Pole w kolorach aplikacji. `brightness` poniżej 1 przyciemnia klatkę."""
    level = (field.T[::-1] - color_range.low) / (color_range.high - color_range.low)
    colors = _LOOKUP[(np.clip(level, 0.0, 1.0) * brightness * (_COLOR_LEVELS - 1)).astype(int)].astype(np.uint8)
    rows, columns, _ = colors.shape
    image = QImage(colors.tobytes(), columns, rows, 3 * columns, QImage.Format.Format_RGB888)
    return image.scaled(width, height, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)


def heat_row(fields: Sequence[np.ndarray], color_range: ColorRange, size: tuple[int, int], gap: int) -> QImage:
    """Kilka pól obok siebie w jednej skali kolorów. `size` to szerokość i wysokość jednego pola."""
    width, height = size
    canvas = QImage(len(fields) * (width + gap) - gap, height, QImage.Format.Format_RGB888)
    canvas.fill(Qt.GlobalColor.black)
    painter = QPainter(canvas)
    for i, field in enumerate(fields):
        painter.drawImage(i * (width + gap), 0, heat_image(field, color_range, width, height))
    painter.end()
    return canvas


def require_rounded(label: str, actual: float, shown: float, digits: int) -> None:
    """Pilnuje, żeby liczba `shown` ze slajdu zgadzała się z filmem po zaokrągleniu do `digits` miejsc."""
    if round(actual, digits) != shown:
        raise ValueError(f"{label}: wyszło {actual:.{digits + 2}f}, a na slajdzie stoi {shown}")


def film_second(values: Sequence[float], threshold: float) -> float:
    """Sekunda filmu, w której wartość klatki pierwszy raz sięga `threshold`."""
    reached = [k for k, value in enumerate(values) if value >= threshold]
    if not reached:
        raise ValueError(f"Żadna klatka filmu nie sięga {threshold}, najwyższa wartość to {max(values)}")
    return round(reached[0] / FRAMES_PER_SECOND, 3)


def write_film_data(path: Path, data: Mapping[str, object]) -> None:
    """Jeden klucz w linii. Slajd czyta te dane według bieżącej sekundy filmu."""
    rows = ",\n".join(f"  {json.dumps(key)}: {json.dumps(value)}" for key, value in data.items())
    path.write_text(f"{{\n{rows}\n}}\n", encoding="utf-8", newline="\n")
