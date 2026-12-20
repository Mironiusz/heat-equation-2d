import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import override

import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from pyqtgraph.GraphicsScene.mouseEvents import MouseClickEvent
from PySide6.QtCore import QCoreApplication, QEvent, QObject, QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QMouseEvent, QPen
from PySide6.QtWidgets import QGraphicsEllipseItem, QLabel, QStackedWidget, QVBoxLayout, QWidget

from heat2d.grid import Grid
from heat2d.model import ColorRange, FrameResult, HeaterInput, PowerBalance
from heat2d.physics import power_balance
from heat2d.settings import (
    BALANCE_CURVE_LABELS,
    BALANCE_CURVES_AT_START,
    COLORMAP_NAME,
    SURFACE_HEIGHT_RATIO,
    SURFACE_MAX_NODES,
    BalanceCurve,
)

_HEATER_PEN = QPen(QColor(0, 220, 255), 0)
_HEATER_ACTIVE_BRUSH = QBrush(QColor(0, 220, 255, 70))
_HEATER_IDLE_BRUSH = QBrush(Qt.BrushStyle.NoBrush)
_INITIAL_CAPACITY = 1024
_READOUT_SEPARATOR = "    "
_NO_BREAK_SPACE = "\u00a0"
_WORD_JOINER = "\u2060"
_SUPPLIED_COLOR = "#d62728"
_LOST_COLOR = "#1f77b4"
_ENERGY_RATE_COLOR = "#2ca02c"
_BALANCE_PENS: Mapping[BalanceCurve, QPen] = {
    BalanceCurve.SUPPLIED: pg.mkPen(_SUPPLIED_COLOR, width=3),
    BalanceCurve.SOURCE: pg.mkPen(_SUPPLIED_COLOR, width=2, style=Qt.PenStyle.DashLine),
    BalanceCurve.HEATER: pg.mkPen(_SUPPLIED_COLOR, width=2, style=Qt.PenStyle.DotLine),
    BalanceCurve.LOST: pg.mkPen(_LOST_COLOR, width=3),
    BalanceCurve.SURFACE: pg.mkPen(_LOST_COLOR, width=2, style=Qt.PenStyle.DashLine),
    BalanceCurve.EDGES: pg.mkPen(_LOST_COLOR, width=2, style=Qt.PenStyle.DotLine),
    BalanceCurve.ENERGY_RATE: pg.mkPen(_ENERGY_RATE_COLOR, width=1),
}
_ZERO_LINE_PEN = pg.mkPen("#808080", width=1, style=Qt.PenStyle.DashLine)
_BALANCE_SERIES = {curve: index for index, curve in enumerate(BalanceCurve)}
_SI_ONLY_TEXT = "Bilans mocy dotyczy scenariuszy SI: stygnięcia, elementu z grzaniem i płytki do grzania."


@dataclass(frozen=True)
class LengthUnit:
    """Jednostka osi, `scale` to mnożnik współrzędnych siatki."""

    scale: float
    label: str


CENTIMETERS = LengthUnit(100.0, "cm")

DIMENSIONLESS = LengthUnit(1.0, "-")


def _join_readout(parts: Iterable[str]) -> str:
    """Wiersz zawija się tylko między wartościami. Twarde spacje trzymają razem liczbę i jednostkę,
    a łącznik po ukośniku nazwę `dE/dt`."""
    return _READOUT_SEPARATOR.join(
        part.replace(" ", _NO_BREAK_SPACE).replace("/", "/" + _WORD_JOINER) for part in parts
    )


def _colormap() -> pg.ColorMap:
    return pg.colormap.get(COLORMAP_NAME)


def _apply_scene_changes(plot: pg.PlotWidget) -> None:
    """pyqtgraph przelicza osie dopiero przed malowaniem, a Qt odkłada zmiany sceny do kolejki. Na Waylandzie każda
    taka zmiana malowała całe okno osobno. Dlatego obie rzeczy dzieją się tu od razu i okno maluje się raz na klatkę."""
    scene = plot.scene()
    scene.prepareForPaint()
    QCoreApplication.sendPostedEvents(scene, QEvent.Type.MetaCall)


class HeatMapPanel(QWidget):
    """W trybie nagrzewnicy mysz grzeje płytkę, zamiast przesuwać i przybliżać wykres."""

    def __init__(self) -> None:
        super().__init__()
        self._plot = pg.PlotWidget()
        self._plot_item = self._plot.getPlotItem()
        self._plot_item.setAspectLocked(True)
        self._image = pg.ImageItem()
        self._plot_item.addItem(self._image)
        self._color_bar = pg.ColorBarItem(colorMap=_colormap(), interactive=False, width=15)
        self._color_bar.setImageItem(self._image, insert_in=self._plot_item)
        self._circle = QGraphicsEllipseItem()
        self._circle.setPen(_HEATER_PEN)
        self._circle.setZValue(10)
        self._circle.setVisible(False)
        self._plot_item.addItem(self._circle)
        self._unit = CENTIMETERS
        self._plate_size = (0.0, 0.0)
        self._heater_mode = False
        self._radius_m = 0.0
        self._pressed = False
        self._cursor: QPointF | None = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._plot)
        self._plot.viewport().setMouseTracking(True)
        self._plot.viewport().installEventFilter(self)

    def set_length_unit(self, unit: LengthUnit) -> None:
        self._unit = unit
        # wymusza nowy prostokąt obrazu przy następnym polu
        self._plate_size = (0.0, 0.0)
        self._plot_item.setLabel("bottom", f"x [{unit.label}]")
        self._plot_item.setLabel("left", f"y [{unit.label}]")

    def update_field(self, field: np.ndarray, color_range: ColorRange, grid: Grid) -> None:
        plate_size = (float(grid.x_m[-1]), float(grid.y_m[-1]))
        self._color_bar.setLevels((color_range.low, color_range.high))
        self._image.setImage(field, autoLevels=False)
        if plate_size != self._plate_size:
            self._plate_size = plate_size
            self._image.setRect(QRectF(0.0, 0.0, plate_size[0] * self._unit.scale, plate_size[1] * self._unit.scale))
            self._plot_item.autoRange()

    def apply_scene_changes(self) -> None:
        _apply_scene_changes(self._plot)

    def set_heater_mode(self, enabled: bool, radius_m: float) -> None:
        self._heater_mode = enabled
        self._radius_m = radius_m
        self._plot_item.setMouseEnabled(x=not enabled, y=not enabled)
        if not enabled:
            self._pressed = False
        self._refresh_circle()

    def heater_input(self) -> HeaterInput:
        if self._cursor is None:
            return HeaterInput(False, 0.0, 0.0)
        x_m = self._cursor.x() / self._unit.scale
        y_m = self._cursor.y() / self._unit.scale
        on_plate = 0.0 <= x_m <= self._plate_size[0] and 0.0 <= y_m <= self._plate_size[1]
        return HeaterInput(self._heater_mode and self._pressed and on_plate, x_m, y_m)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        """`True` oznacza, że wykres nie dostanie już tego zdarzenia."""
        if not self._heater_mode:
            return False
        event_type = event.type()
        if event_type == QEvent.Type.Leave:
            self._cursor = None
            self._pressed = False
            self._refresh_circle()
            return False
        if not isinstance(event, QMouseEvent):
            return False
        self._cursor = self._plot_item.vb.mapSceneToView(self._plot.mapToScene(event.position().toPoint()))
        if event.button() == Qt.MouseButton.LeftButton and event_type == QEvent.Type.MouseButtonPress:
            self._pressed = True
        elif event.button() == Qt.MouseButton.LeftButton and event_type == QEvent.Type.MouseButtonRelease:
            self._pressed = False
        self._refresh_circle()
        return event_type in (
            QEvent.Type.MouseButtonPress,
            QEvent.Type.MouseButtonRelease,
            QEvent.Type.MouseButtonDblClick,
        )

    def _refresh_circle(self) -> None:
        visible = self._heater_mode and self._cursor is not None
        self._circle.setVisible(visible)
        if not visible or self._cursor is None:
            return
        radius = self._radius_m * self._unit.scale
        self._circle.setRect(QRectF(self._cursor.x() - radius, self._cursor.y() - radius, 2 * radius, 2 * radius))
        self._circle.setBrush(_HEATER_ACTIVE_BRUSH if self.heater_input().active else _HEATER_IDLE_BRUSH)


class SurfacePanel(QWidget):
    """Wysokość i kolor pochodzą z tej samej skali co na mapie ciepła."""

    def __init__(self) -> None:
        super().__init__()
        self._view = gl.GLViewWidget()
        # Bez cieniowania smooth=True wygląda tak samo jak False, a nie rozwija siatki na osobne wierzchołki trójkątów
        # przy każdej klatce. Nie umie narysować pustej siatki, więc powierzchnia jest ukryta do pierwszych danych.
        self._surface = gl.GLSurfacePlotItem(computeNormals=False, smooth=True)
        self._surface.setVisible(False)
        self._view.addItem(self._surface)
        self._colormap = _colormap()
        self._unit = CENTIMETERS
        self._geometry: tuple[int, int, float, float] | None = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._view)

    def set_length_unit(self, unit: LengthUnit) -> None:
        self._unit = unit
        # wymusza ustawienie kamery przy następnym polu
        self._geometry = None

    def update_field(self, field: np.ndarray, color_range: ColorRange, grid: Grid) -> None:
        stride = max(1, math.ceil(max(field.shape) / SURFACE_MAX_NODES))
        sampled = field[::stride, ::stride]
        x = grid.x_m[::stride] * self._unit.scale
        y = grid.y_m[::stride] * self._unit.scale
        span = color_range.high - color_range.low
        normalized = np.clip((sampled - color_range.low) / span, 0.0, 1.0)
        longer_side = max(float(grid.x_m[-1]), float(grid.y_m[-1])) * self._unit.scale
        heights = normalized * SURFACE_HEIGHT_RATIO * longer_side
        colors = self._colormap.map(normalized.reshape(-1), mode="float")
        geometry = (x.size, y.size, float(x[-1]), float(y[-1]))
        if geometry != self._geometry:
            self._geometry = geometry
            self._surface.setData(x=x, y=y, z=heights, colors=colors)
            self._surface.setVisible(True)
            self._view.opts["center"] = pg.Vector(geometry[2] / 2, geometry[3] / 2, 0.0)
            self._view.setCameraPosition(distance=2.0 * longer_side, elevation=30, azimuth=-60)
        else:
            self._surface.setData(z=heights, colors=colors)


class TimePlotMode(StrEnum):
    PROBES = "probes"
    ERROR = "error"


class _SeriesBuffer:
    """Historia wykresu w tablicach, które się podwajają, żeby nie kopiować całości w każdej klatce."""

    def __init__(self, series_count: int) -> None:
        self._times = np.empty(_INITIAL_CAPACITY)
        self._values = np.empty((_INITIAL_CAPACITY, series_count))
        self.size = 0

    def append(self, time: float, values: tuple[float, ...]) -> None:
        if self.size == self._times.size:
            self._times = np.concatenate([self._times, np.empty(self._times.size)])
            self._values = np.concatenate([self._values, np.empty(self._values.shape)])
        self._times[self.size] = time
        self._values[self.size] = values
        self.size += 1

    def times(self) -> np.ndarray:
        return self._times[: self.size]

    def series(self, index: int) -> np.ndarray:
        return self._values[: self.size, index]


class TimePlotPanel(QWidget):
    """Temperatury w punktach kontrolnych albo błąd w scenariuszu akademickim."""

    def __init__(self) -> None:
        super().__init__()
        self._plot = pg.PlotWidget()
        self._plot_item = self._plot.getPlotItem()
        self._plot_item.addLegend()
        self._plot_item.showGrid(x=True, y=True, alpha=0.3)
        self._plot_item.setClipToView(True)
        self._plot_item.setDownsampling(auto=True, mode="peak")
        self._readout = QLabel()
        self._readout.setWordWrap(True)
        self._mode = TimePlotMode.PROBES
        self._curves: list[pg.PlotDataItem] = []
        self._buffer = _SeriesBuffer(0)
        self._last_time: float | None = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._readout)
        layout.addWidget(self._plot)

    def reset(self, mode: TimePlotMode, labels: tuple[str, ...], time_unit: str) -> None:
        self._mode = mode
        self._plot_item.clear()
        self._plot_item.setLogMode(x=False, y=mode == TimePlotMode.ERROR)
        # Przerzedzanie punktów zależy od zakresu widoku. Po przejściu z setek sekund na krok 1e-4 stary zakres
        # zostawiłby pustą krzywą, a z pustej krzywej autoskalowanie nie odczyta nowego zakresu.
        self._plot_item.setRange(xRange=(0.0, 1.0), yRange=(0.0, 1.0), padding=0.0, disableAutoRange=False)
        self._plot_item.setLabel("bottom", f"t [{time_unit}]")
        self._plot_item.setLabel("left", "błąd [-]" if mode == TimePlotMode.ERROR else "T [C]")
        self._curves = [
            self._plot_item.plot(pen=pg.mkPen(pg.intColor(index, hues=max(len(labels), 3)), width=2), name=label)
            for index, label in enumerate(labels)
        ]
        self._buffer = _SeriesBuffer(len(labels))
        self._last_time = None
        self._readout.setText("")

    def append(self, frame: FrameResult) -> None:
        values = self._plotted_values(frame)
        self._readout.setText(self._format_readout(values))
        # zerowego błędu nie da się narysować na osi logarytmicznej
        if frame.time == self._last_time or (self._mode == TimePlotMode.ERROR and min(values) <= 0.0):
            return
        self._last_time = frame.time
        self._buffer.append(frame.time, values)
        times = self._buffer.times()
        for index, curve in enumerate(self._curves):
            curve.setData(times, self._buffer.series(index))

    def apply_scene_changes(self) -> None:
        _apply_scene_changes(self._plot)

    def _plotted_values(self, frame: FrameResult) -> tuple[float, ...]:
        if self._mode == TimePlotMode.PROBES:
            return frame.probe_values
        if frame.error is None:
            raise ValueError("Klatka bez błędu w trybie wykresu błędu")
        return (frame.error.max_abs, frame.error.rms)

    def _format_readout(self, values: tuple[float, ...]) -> str:
        if self._mode == TimePlotMode.ERROR:
            return _join_readout((f"błąd max = {values[0]:.3e}", f"błąd RMS = {values[1]:.3e}"))
        return _join_readout(
            f"{curve.name()}: {value:.2f} C" for curve, value in zip(self._curves, values, strict=True)
        )


class _StaticLegendSample(pg.ItemSample):
    """Kliknięcie w legendę nic nie robi, bo widocznością krzywych rządzą checkboxy."""

    @override
    def mouseClickEvent(self, event: MouseClickEvent) -> None:
        event.accept()


class PowerBalancePanel(QWidget):
    """Historia zbiera wszystkie krzywe, także ukryte, więc pokazana krzywa ma od razu cały przebieg."""

    def __init__(self) -> None:
        super().__init__()
        self._plot = pg.PlotWidget()
        self._plot_item = self._plot.getPlotItem()
        self._legend = self._plot_item.addLegend(sampleType=_StaticLegendSample)
        self._plot_item.showGrid(x=True, y=True, alpha=0.3)
        self._plot_item.setClipToView(True)
        self._plot_item.setDownsampling(auto=True, mode="peak")
        self._si_only = QLabel(_SI_ONLY_TEXT)
        self._si_only.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._si_only.setWordWrap(True)
        self._stack = QStackedWidget()
        self._stack.addWidget(self._plot)
        self._stack.addWidget(self._si_only)
        self._readout = QLabel()
        self._readout.setWordWrap(True)
        self._visible = set(BALANCE_CURVES_AT_START)
        self._curves: dict[BalanceCurve, pg.PlotDataItem] = {}
        self._buffer = _SeriesBuffer(len(BalanceCurve))
        self._last: PowerBalance | None = None
        self._si_scenario = True
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._readout)
        layout.addWidget(self._stack)
        self.reset(True)

    def reset(self, si_scenario: bool) -> None:
        self._si_scenario = si_scenario
        self._buffer = _SeriesBuffer(len(BalanceCurve))
        self._last = None
        self._plot_item.clear()
        # z tego samego powodu co w TimePlotPanel.reset
        self._plot_item.setRange(xRange=(0.0, 1.0), yRange=(0.0, 1.0), padding=0.0, disableAutoRange=False)
        self._plot_item.setLabel("bottom", "t [s]")
        self._plot_item.setLabel("left", "P [W]")
        self._plot_item.addItem(pg.InfiniteLine(pos=0.0, angle=0, pen=_ZERO_LINE_PEN), ignoreBounds=True)
        self._curves = {}
        for curve in BalanceCurve:
            plot_curve = pg.PlotDataItem(pen=_BALANCE_PENS[curve])
            plot_curve.setVisible(curve in self._visible)
            self._plot_item.addItem(plot_curve)
            self._curves[curve] = plot_curve
        self._stack.setCurrentWidget(self._plot if si_scenario else self._si_only)
        self._refresh_legend()
        self._refresh_readout()

    def append(self, frame: FrameResult) -> None:
        if not self._si_scenario:
            return
        balance = power_balance(frame)
        # w pauzie zostają liczby z ostatniej klatki z krokami
        if balance is None:
            return
        self._buffer.append(balance.time, balance.values())
        self._last = balance
        times = self._buffer.times()
        for curve in self._visible:
            self._curves[curve].setData(times, self._buffer.series(_BALANCE_SERIES[curve]))
        self._refresh_readout()

    def set_curve_visible(self, curve: BalanceCurve, visible: bool) -> None:
        plot_curve = self._curves[curve]
        if visible:
            self._visible.add(curve)
            plot_curve.setData(self._buffer.times(), self._buffer.series(_BALANCE_SERIES[curve]))
        else:
            self._visible.discard(curve)
        plot_curve.setVisible(visible)
        self._refresh_legend()
        self._refresh_readout()

    def apply_scene_changes(self) -> None:
        _apply_scene_changes(self._plot)

    def _refresh_legend(self) -> None:
        self._legend.clear()
        for curve in BalanceCurve:
            if curve in self._visible:
                self._legend.addItem(self._curves[curve], BALANCE_CURVE_LABELS[curve])

    def _refresh_readout(self) -> None:
        if not self._si_scenario:
            self._readout.setText("")
            return
        values = None if self._last is None else self._last.values()
        parts = []
        for curve in BalanceCurve:
            if curve in self._visible:
                shown = "-" if values is None else f"{values[_BALANCE_SERIES[curve]]:.2f} W"
                parts.append(f"{BALANCE_CURVE_LABELS[curve]}: {shown}")
        self._readout.setText(_join_readout(parts))
