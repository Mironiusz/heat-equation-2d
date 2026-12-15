"""Klatki filmu prosto z solvera heat2d, bez okna aplikacji: sesja z wybranymi ustawieniami i pole temperatury jako obraz."""

import json
from collections.abc import Mapping
from pathlib import Path

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage

from heat2d.heat2d_config import COLORMAP_NAME, DEFAULT_CONFIG_PATH, HEATER_SCENARIOS
from heat2d.heat2d_helpers.heat2d_helpers_config_file import fetch_simulation_config
from heat2d.heat2d_logic import SimulationSession
from heat2d.heat2d_records import ColorRange, HeaterInput, SettingKey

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


def build_heat_image(field: np.ndarray, color_range: ColorRange, width: int, height: int, brightness: float = 1.0) -> QImage:
    """Maluje pole temperatury kolormapą aplikacji w obrazie `width x height`. `brightness` poniżej 1 przyciemnia klatkę."""
    level = (field.T[::-1] - color_range.low) / (color_range.high - color_range.low)
    colors = _LOOKUP[(np.clip(level, 0.0, 1.0) * brightness * (_COLOR_LEVELS - 1)).astype(int)].astype(np.uint8)
    rows, columns, _ = colors.shape
    image = QImage(colors.tobytes(), columns, rows, 3 * columns, QImage.Format.Format_RGB888)
    return image.scaled(width, height, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)


def write_film_data(path: Path, data: Mapping[str, object]) -> None:
    """Zapisuje dane do filmu jako JSON, jeden klucz w linii. Slajd czyta je według bieżącej sekundy filmu."""
    rows = ",\n".join(f"  {json.dumps(key)}: {json.dumps(value)}" for key, value in data.items())
    path.write_text(f"{{\n{rows}\n}}\n", encoding="utf-8", newline="\n")
