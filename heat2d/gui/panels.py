"""Panele wizualizacji: mapa ciepła z nagrzewnicą, powierzchnia 3D, wykres w czasie i bilans mocy."""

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
    """Jednostka długości na osiach paneli: mnożnik z metrów (albo jednostek bezwymiarowych) i opis."""

    scale: float
    label: str


CENTIMETERS = LengthUnit(100.0, "cm")
"""Osie scenariuszy SI w centymetrach."""

DIMENSIONLESS = LengthUnit(1.0, "-")
"""Osie scenariusza akademickiego bez jednostek."""


def _join_readout(parts: Iterable[str]) -> str:
    """Łączy wartości etykiety nad wykresem tak, żeby zawijanie łamało wiersz tylko między wartościami.

    Etykieta zawija się, żeby nie rozpychać panelu w dolnym pasie. Twarde spacje nie pozwalają oddzielić nazwy, liczby
    i jednostki, a łącznik bez szerokości po ukośniku nie pozwala złamać nazwy `dE/dt`.
    """
    return _READOUT_SEPARATOR.join(
        part.replace(" ", _NO_BREAK_SPACE).replace("/", "/" + _WORD_JOINER) for part in parts
    )


def _colormap() -> pg.ColorMap:
    """Zwraca kolormapę wspólną dla mapy ciepła i powierzchni 3D."""
    return pg.colormap.get(COLORMAP_NAME)


def _apply_scene_changes(plot: pg.PlotWidget) -> None:
    """Przelicza od razu autoskalowanie osi i odłożone zmiany sceny wykresu, które pyqtgraph i Qt robią dopiero później.

    pyqtgraph przelicza autoskalowanie dopiero tuż przed malowaniem sceny (`prepareForPaint`), co zmienia scenę jeszcze
    raz, a scena Qt przetwarza zmiany w zdarzeniu odłożonym do kolejki (`MetaCall`). Na Waylandzie każde takie zdarzenie
    kończy się osobnym malowaniem i składaniem całego okna, więc bez tego okno malowało się kilka razy na klatkę.
    """
    scene = plot.scene()
    scene.prepareForPaint()
    QCoreApplication.sendPostedEvents(scene, QEvent.Type.MetaCall)


class HeatMapPanel(QWidget):
    """Mapa ciepła płytki z paskiem kolorów i podświetleniem nagrzewnicy pod kursorem.

    W trybie nagrzewnicy filtr zdarzeń na viewporcie wykresu śledzi kursor: ruch przesuwa koło, wciśnięcie lewego
    przycisku w prostokącie płytki włącza grzanie, puszczenie wyłącza. Przesuwanie i zoom widoku myszą są wtedy wyłączone.
    """

    def __init__(self) -> None:
        """Buduje wykres z obrazem pola, paskiem kolorów i kołem nagrzewnicy."""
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
        """Ustawia jednostkę osi, np. centymetry w scenariuszach SI i jednostki bezwymiarowe w akademickim.

        Prostokąt obrazu zależy od jednostki, więc przy następnym `update_field` jest liczony od nowa.
        """
        self._unit = unit
        self._plate_size = (0.0, 0.0)
        self._plot_item.setLabel("bottom", f"x [{unit.label}]")
        self._plot_item.setLabel("left", f"y [{unit.label}]")

    def update_field(self, field: np.ndarray, color_range: ColorRange, grid: Grid) -> None:
        """Rysuje pole temperatury w prostokącie płytki ze skalą kolorów `color_range`."""
        plate_size = (float(grid.x_m[-1]), float(grid.y_m[-1]))
        self._color_bar.setLevels((color_range.low, color_range.high))
        self._image.setImage(field, autoLevels=False)
        if plate_size != self._plate_size:
            self._plate_size = plate_size
            self._image.setRect(QRectF(0.0, 0.0, plate_size[0] * self._unit.scale, plate_size[1] * self._unit.scale))
            self._plot_item.autoRange()

    def apply_scene_changes(self) -> None:
        """Przelicza zmiany sceny wykresu od razu, żeby mapa malowała się w tej samej rundzie co reszta okna."""
        _apply_scene_changes(self._plot)

    def set_heater_mode(self, enabled: bool, radius_m: float) -> None:
        """Włącza albo wyłącza tryb nagrzewnicy i ustawia promień podświetlanego koła."""
        self._heater_mode = enabled
        self._radius_m = radius_m
        self._plot_item.setMouseEnabled(x=not enabled, y=not enabled)
        if not enabled:
            self._pressed = False
        self._refresh_circle()

    def heater_input(self) -> HeaterInput:
        """Zwraca stan nagrzewnicy: grzeje tylko w trybie nagrzewnicy, z wciśniętym przyciskiem i kursorem na płytce."""
        if self._cursor is None:
            return HeaterInput(False, 0.0, 0.0)
        x_m = self._cursor.x() / self._unit.scale
        y_m = self._cursor.y() / self._unit.scale
        on_plate = 0.0 <= x_m <= self._plate_size[0] and 0.0 <= y_m <= self._plate_size[1]
        return HeaterInput(self._heater_mode and self._pressed and on_plate, x_m, y_m)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        """Obsługuje mysz na viewporcie mapy w trybie nagrzewnicy, a poza nim oddaje zdarzenia wykresowi."""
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
        """Ustawia koło nagrzewnicy pod kursorem, widoczne tylko w trybie nagrzewnicy, wypełnione w trakcie grzania."""
        visible = self._heater_mode and self._cursor is not None
        self._circle.setVisible(visible)
        if not visible or self._cursor is None:
            return
        radius = self._radius_m * self._unit.scale
        self._circle.setRect(QRectF(self._cursor.x() - radius, self._cursor.y() - radius, 2 * radius, 2 * radius))
        self._circle.setBrush(_HEATER_ACTIVE_BRUSH if self.heater_input().active else _HEATER_IDLE_BRUSH)


class SurfacePanel(QWidget):
    """Powierzchnia 3D pola temperatury: wysokość i kolor z tej samej skali co mapa ciepła.

    Pole gęstsze niż `SURFACE_MAX_NODES` na bok jest przerzedzane, żeby rysowanie nie zjadało klatek.
    Powierzchnia nie ma cieniowania, więc `smooth=True` rysuje ją tak samo jak `smooth=False`, ale nie rozwija siatki
    na osobne wierzchołki każdego trójkąta przy każdej klatce. Za to nie umie narysować siatki bez trójkątów, więc
    powierzchnia jest ukryta do pierwszego `update_field`. Mysz obraca i przybliża widok, nie grzeje.
    """

    def __init__(self) -> None:
        """Buduje widok OpenGL z pustą, ukrytą powierzchnią."""
        super().__init__()
        self._view = gl.GLViewWidget()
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
        """Ustawia jednostkę długości osi poziomych powierzchni."""
        self._unit = unit
        self._geometry = None

    def update_field(self, field: np.ndarray, color_range: ColorRange, grid: Grid) -> None:
        """Rysuje przerzedzone pole jako powierzchnię, a przy nowej geometrii ustawia kamerę na płytkę."""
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
    """Tryb wykresu w czasie: temperatura w punktach kontrolnych albo błąd scenariusza akademickiego."""

    PROBES = "probes"
    ERROR = "error"


class _SeriesBuffer:
    """Bufor historii wykresu, który rośnie przez podwajanie pojemności zamiast kopiowania listy w każdej klatce."""

    def __init__(self, series_count: int) -> None:
        """Tworzy pusty bufor na czas i `series_count` serii wartości."""
        self._times = np.empty(_INITIAL_CAPACITY)
        self._values = np.empty((_INITIAL_CAPACITY, series_count))
        self.size = 0

    def append(self, time: float, values: tuple[float, ...]) -> None:
        """Dopisuje punkt, powiększając bufor dwukrotnie, gdy brakuje miejsca."""
        if self.size == self._times.size:
            self._times = np.concatenate([self._times, np.empty(self._times.size)])
            self._values = np.concatenate([self._values, np.empty(self._values.shape)])
        self._times[self.size] = time
        self._values[self.size] = values
        self.size += 1

    def times(self) -> np.ndarray:
        """Czasy zapisanych punktów."""
        return self._times[: self.size]

    def series(self, index: int) -> np.ndarray:
        """Wartości jednej serii w zapisanych punktach."""
        return self._values[: self.size, index]


class TimePlotPanel(QWidget):
    """Wykres w czasie od ostatniego restartu: punkty kontrolne w scenariuszach SI albo błąd w akademickim.

    W trybie błędu oś Y jest logarytmiczna, a nad wykresem stoi bieżący błąd maksymalny i średniokwadratowy jako liczby.
    """

    def __init__(self) -> None:
        """Buduje wykres z legendą i etykietą bieżących wartości."""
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
        """Czyści historię i zakłada po jednej krzywej na każdą etykietę.

        Widok wraca do zakresu [0, 1] z włączonym autoskalowaniem. Automatyczne przerzedzanie liczy współczynnik
        z bieżącego zakresu widoku, więc stary zakres (np. setki sekund przed przejściem do scenariusza akademickiego
        z krokiem 1e-4) zostawiałby pustą krzywą, a pusta krzywa nie daje autoskalowaniu żadnych granic danych.
        """
        self._mode = mode
        self._plot_item.clear()
        self._plot_item.setLogMode(x=False, y=mode == TimePlotMode.ERROR)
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
        """Dopisuje klatkę do historii, gdy czas się przesunął, i odświeża krzywe oraz etykietę wartości.

        W trybie błędu punkty z zerowym błędem są pomijane, bo nie da się ich narysować na osi logarytmicznej.
        """
        values = self._plotted_values(frame)
        self._readout.setText(self._format_readout(values))
        if frame.time == self._last_time or (self._mode == TimePlotMode.ERROR and min(values) <= 0.0):
            return
        self._last_time = frame.time
        self._buffer.append(frame.time, values)
        times = self._buffer.times()
        for index, curve in enumerate(self._curves):
            curve.setData(times, self._buffer.series(index))

    def apply_scene_changes(self) -> None:
        """Przelicza zmiany sceny wykresu od razu, żeby wykres malował się w tej samej rundzie co reszta okna."""
        _apply_scene_changes(self._plot)

    def _plotted_values(self, frame: FrameResult) -> tuple[float, ...]:
        """Wartości klatki dla bieżącego trybu: błąd max i RMS albo temperatury w punktach kontrolnych.

        Klatka bez błędu w trybie błędu oznacza złamany kontrakt (wykres nie został przestawiony po zmianie scenariusza).
        """
        if self._mode == TimePlotMode.PROBES:
            return frame.probe_values
        if frame.error is None:
            raise ValueError("Klatka bez błędu w trybie wykresu błędu")
        return (frame.error.max_abs, frame.error.rms)

    def _format_readout(self, values: tuple[float, ...]) -> str:
        """Tekst nad wykresem z bieżącymi wartościami krzywych."""
        if self._mode == TimePlotMode.ERROR:
            return _join_readout((f"błąd max = {values[0]:.3e}", f"błąd RMS = {values[1]:.3e}"))
        return _join_readout(
            f"{curve.name()}: {value:.2f} C" for curve, value in zip(self._curves, values, strict=True)
        )


class _StaticLegendSample(pg.ItemSample):
    """Próbka legendy, której kliknięcie nic nie przełącza, bo widoczność krzywych bilansu należy do checkboxów."""

    @override
    def mouseClickEvent(self, event: MouseClickEvent) -> None:
        """Przyjmuje kliknięcie bez zmiany widoczności krzywej."""
        event.accept()


class PowerBalancePanel(QWidget):
    """Wykres bilansu mocy płytki w czasie od ostatniego restartu, z bieżącymi mocami widocznych krzywych nad wykresem.

    Każda klatka z krokami dopisuje do historii moce wszystkich siedmiu krzywych, także ukrytych, ale dane wykresu
    dostają tylko krzywe widoczne. Pokazana krzywa dostaje od razu całą historię. Legenda zawiera tylko widoczne krzywe,
    a jej kliknięcie nic nie robi. W scenariuszu akademickim zamiast wykresu stoi napis o scenariuszach SI.
    """

    def __init__(self) -> None:
        """Buduje etykietę wartości, wykres z siatką i legendą oraz napis dla scenariusza akademickiego."""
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
        """Czyści historię i zakłada od nowa siedem krzywych, linię 0 W i kreski w etykiecie wartości.

        Widok wraca do zakresu [0, 1] z autoskalowaniem, z tego samego powodu co w `TimePlotPanel.reset`.
        Poza scenariuszem SI panel pokazuje napis o scenariuszach SI i pustą etykietę.
        """
        self._si_scenario = si_scenario
        self._buffer = _SeriesBuffer(len(BalanceCurve))
        self._last = None
        self._plot_item.clear()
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
        """Dopisuje moce klatki z krokami do historii i odświeża widoczne krzywe oraz etykietę wartości.

        Klatka bez kroków i klatka scenariusza akademickiego nic nie zmieniają, więc w pauzie zostają liczby ostatniej klatki z krokami.
        """
        if not self._si_scenario:
            return
        balance = power_balance(frame)
        if balance is None:
            return
        self._buffer.append(balance.time, balance.values())
        self._last = balance
        times = self._buffer.times()
        for curve in self._visible:
            self._curves[curve].setData(times, self._buffer.series(_BALANCE_SERIES[curve]))
        self._refresh_readout()

    def set_curve_visible(self, curve: BalanceCurve, visible: bool) -> None:
        """Pokazuje albo chowa krzywą, pokazanej wgrywa całą historię od ostatniego restartu."""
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
        """Przelicza zmiany sceny wykresu od razu, żeby wykres malował się w tej samej rundzie co reszta okna."""
        _apply_scene_changes(self._plot)

    def _refresh_legend(self) -> None:
        """Składa legendę z widocznych krzywych w kolejności `BalanceCurve`."""
        self._legend.clear()
        for curve in BalanceCurve:
            if curve in self._visible:
                self._legend.addItem(self._curves[curve], BALANCE_CURVE_LABELS[curve])

    def _refresh_readout(self) -> None:
        """Pisze nad wykresem moc każdej widocznej krzywej z ostatniej klatki z krokami, przed pierwszą klatką kreskę."""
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
