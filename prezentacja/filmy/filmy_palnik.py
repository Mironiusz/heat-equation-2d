"""Ruch palnika na filmach: pociągnięcia, którymi pisze, rozłożenie ich na klatki i jazda po kole."""

import math

import numpy as np
from filmy_encoder import FRAMES_PER_SECOND
from filmy_solver import IDLE_HEATER

from heat2d.model import HeaterInput

LETTER_GAP = 0.75
"""Odstęp między literami napisu jako ułamek szerokości litery."""

_LETTERS: dict[str, list[list[tuple[float, float]]]] = {
    "H": [[(0, 1), (0, 0)], [(0, 0.5), (1, 0.5)], [(1, 1), (1, 0)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.52), (0.8, 0.52)]],
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.22, 0.4), (0.78, 0.4)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
}
"""Pociągnięcia liter w kwadracie od 0 do 1. Są tu tylko litery, których używają filmy."""


def build_arc(
    center: tuple[float, float], radii: tuple[float, float], start_deg: float, end_deg: float
) -> list[tuple[float, float]]:
    """Punkty łuku elipsy od kąta `start_deg` do `end_deg`."""
    angles = np.radians(np.linspace(start_deg, end_deg, 24))
    return [(center[0] + radii[0] * math.cos(a), center[1] + radii[1] * math.sin(a)) for a in angles]


def build_symbol_strokes() -> list[np.ndarray]:
    """Pociągnięcia palnika, które piszą laplasjan u (nabla, kwadrat, u) na płytce 32 x 18 cm, w metrach."""
    nabla = [(0.068, 0.152), (0.140, 0.152), (0.104, 0.080), (0.068, 0.152)]
    square = [*build_arc((0.165, 0.153), (0.011, 0.011), 160.0, -30.0), (0.153, 0.130), (0.178, 0.130)]
    letter = [
        (0.206, 0.128),
        *build_arc((0.224, 0.100), (0.018, 0.020), 180.0, 350.0),
        (0.244, 0.128),
        (0.244, 0.084),
        (0.252, 0.080),
    ]
    return [np.array(stroke) for stroke in (nabla, square, letter)]


def build_word_strokes(word: str, corner: tuple[float, float], letter_size: tuple[float, float]) -> list[np.ndarray]:
    """Pociągnięcia napisu drukowanymi literami. `corner` to lewy dolny róg napisu, a `letter_size` szerokość i wysokość litery, w metrach."""
    width, height = letter_size
    step = width * (1 + LETTER_GAP)
    return [
        np.array([(corner[0] + step * i + width * x, corner[1] + height * y) for x, y in stroke])
        for i, letter in enumerate(word)
        for stroke in _LETTERS[letter]
    ]


def build_circle(center: tuple[float, float], radius_m: float, period_s: float, seconds: float) -> list[HeaterInput]:
    """Zapalony palnik, który przez `seconds` jeździ po kole i robi jedno okrążenie na `period_s`, klatka po klatce."""
    angles = 2 * math.pi * np.arange(round(seconds * FRAMES_PER_SECOND)) / (period_s * FRAMES_PER_SECOND)
    return [HeaterInput(True, center[0] + radius_m * math.cos(a), center[1] + radius_m * math.sin(a)) for a in angles]


def build_heater_path(strokes: list[np.ndarray], speed: float, jump_frames: int) -> list[HeaterInput]:
    """Rozkłada pociągnięcia na klatki ze stałą prędkością w m/s. Między pociągnięciami palnik jest zgaszony."""
    path: list[HeaterInput] = []
    for stroke in strokes:
        lengths = np.concatenate(([0.0], np.cumsum(np.hypot(*np.diff(stroke, axis=0).T))))
        stops = np.arange(0.0, lengths[-1], speed / FRAMES_PER_SECOND)
        path += [
            HeaterInput(True, float(np.interp(s, lengths, stroke[:, 0])), float(np.interp(s, lengths, stroke[:, 1])))
            for s in stops
        ]
        path += [IDLE_HEATER] * jump_frames
    return path
