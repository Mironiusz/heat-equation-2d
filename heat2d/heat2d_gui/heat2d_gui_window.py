"""Okno główne aplikacji i publiczny entrypoint `run_app`."""

import sys
import time
from collections import deque
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QMessageBox, QScrollArea, QSplitter, QWidget

from heat2d.heat2d_config import DEFAULT_CONFIG_PATH, FRAME_INTERVAL_MS, OUTPUT_DIR
from heat2d.heat2d_gui.heat2d_gui_controls import ControlPanel, PanelName
from heat2d.heat2d_gui.heat2d_gui_export import ExportError, apply_png_export
from heat2d.heat2d_gui.heat2d_gui_panels import CENTIMETERS, DIMENSIONLESS, HeatMapPanel, PowerBalancePanel, SurfacePanel, TimePlotMode, TimePlotPanel
from heat2d.heat2d_helpers.heat2d_helpers_config_file import SimulationConfigError, fetch_simulation_config
from heat2d.heat2d_helpers.heat2d_helpers_domain import resolve_auto_color_range
from heat2d.heat2d_logic import SimulationSession
from heat2d.heat2d_records import ColorScaleMode, FrameResult, SettingKey, SimulationConfig

_ERROR_LABELS = ("błąd max", "błąd RMS")
_FPS_WINDOW_S = 1.0
_EXPORT_MESSAGE_MS = 5000
_MIN_FRAME_GAP_MS = 1
_WINDOW_SIZE = (1600, 950)
_SPLIT_CONTROLS_VIEW = (430, 1170)
_SPLIT_MAP_SURFACE = (585, 585)
_SPLIT_PANELS_PLOT = (560, 390)
_SPLIT_PLOT_BALANCE = (585, 585)


def run_app(config_path: Path = DEFAULT_CONFIG_PATH) -> int:
    """Uruchamia aplikację i zwraca kod wyjścia.

    Przy błędnym albo brakującym pliku konfiguracyjnym pokazuje komunikat z polem i wartością, pisze go na stderr
    i zwraca 1, nie otwierając okna symulacji.
    """
    app = QApplication(sys.argv)
    try:
        config = fetch_simulation_config(config_path)
    except SimulationConfigError as error:
        print(f"Błąd konfiguracji: {error}", file=sys.stderr)
        QMessageBox.critical(None, "Błąd konfiguracji", f"Plik konfiguracyjny jest błędny:\n\n{error}")
        return 1
    window = MainWindow(config)
    window.show()
    return app.exec()


class MainWindow(QMainWindow):
    """Okno symulacji: panel sterowania, cztery panele wizualizacji i pasek stanu.

    Timer woła klatkę najczęściej co `FRAME_INTERVAL_MS`: najpierw stosuje zmiany zebrane od poprzedniej klatki, potem
    liczy klatkę (albo tylko odświeża stan w pauzie) i rysuje widoczne panele, wszystkie w jednej rundzie malowania.
    Obliczenia idą w wątku GUI, więc następna klatka jest umawiana dopiero na końcu poprzedniej.
    Stan odtwarzania należy do okna i nie zmienia się przy restarcie symulacji.
    """

    frame_rendered = Signal(float)

    def __init__(self, config: SimulationConfig) -> None:
        """Tworzy sesję, panele i timer klatek. Animacja startuje w pauzie."""
        super().__init__()
        self.setWindowTitle("Równanie ciepła 2D - Crank-Nicolson")
        self.resize(*_WINDOW_SIZE)
        self._session = SimulationSession(config)
        self._pending: dict[SettingKey, float | str] = {}
        self._restart_requested = False
        self._playing = False
        self._grid_limit_full = False
        self._color_mode = ColorScaleMode.FIXED
        self._generation: int | None = None
        self._frame_times: deque[float] = deque()
        self._last_frame_time = time.perf_counter()
        self._controls = ControlPanel({key: material.name for key, material in config.materials.items()})
        self._heat_map = HeatMapPanel()
        self._surface = SurfacePanel()
        self._time_plot = TimePlotPanel()
        self._balance = PowerBalancePanel()
        self._panels: dict[str, QWidget] = {
            PanelName.MAP: self._heat_map,
            PanelName.SURFACE: self._surface,
            PanelName.PLOT: self._time_plot,
            PanelName.BALANCE: self._balance,
        }
        self._build_layout()
        self._build_status_bar()
        self._connect_controls()
        self._sync_controls()
        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._on_frame)
        self._timer.start(FRAME_INTERVAL_MS)

    @property
    def session(self) -> SimulationSession:
        """Sesja symulacji okna."""
        return self._session

    @property
    def controls(self) -> ControlPanel:
        """Panel sterowania okna."""
        return self._controls

    def queue_changes(self, changes: dict[SettingKey, float | str]) -> None:
        """Dopisuje zmiany ustawień do zastosowania na początku następnej klatki, późniejsza wartość wygrywa."""
        self._pending.update(changes)

    def _build_layout(self) -> None:
        """Układa panel sterowania z przewijaniem po lewej, mapę i 3D u góry po prawej, wykres w czasie i bilans mocy pod nimi.

        Każda para paneli stoi w swoim splitterze, więc ukryty panel oddaje miejsce sąsiadowi bez dodatkowego kodu.
        """
        scroll = QScrollArea()
        scroll.setWidget(self._controls)
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(430)
        top = QSplitter(Qt.Orientation.Horizontal)
        top.addWidget(self._heat_map)
        top.addWidget(self._surface)
        top.setSizes(list(_SPLIT_MAP_SURFACE))
        bottom = QSplitter(Qt.Orientation.Horizontal)
        bottom.addWidget(self._time_plot)
        bottom.addWidget(self._balance)
        bottom.setSizes(list(_SPLIT_PLOT_BALANCE))
        self._view_area = QSplitter(Qt.Orientation.Vertical)
        self._view_area.addWidget(top)
        self._view_area.addWidget(bottom)
        self._view_area.setSizes(list(_SPLIT_PANELS_PLOT))
        main = QSplitter(Qt.Orientation.Horizontal)
        main.addWidget(scroll)
        main.addWidget(self._view_area)
        main.setSizes(list(_SPLIT_CONTROLS_VIEW))
        main.setStretchFactor(1, 1)
        self.setCentralWidget(main)

    def _build_status_bar(self) -> None:
        """Zakłada etykiety paska stanu: ostrzeżenie, czas, kroki na klatkę, FPS i najwyższą temperaturę."""
        self._warning_label = QLabel()
        self._warning_label.setStyleSheet("color: #ff5050; font-weight: bold;")
        self._time_label = QLabel()
        self._steps_label = QLabel()
        self._fps_label = QLabel()
        self._max_label = QLabel()
        for label in (self._warning_label, self._time_label, self._steps_label, self._fps_label, self._max_label):
            self.statusBar().addPermanentWidget(label)

    def _connect_controls(self) -> None:
        """Podłącza sygnały panelu sterowania do okna."""
        self._controls.setting_changed.connect(lambda key, value: self.queue_changes({key: value}))
        self._controls.play_toggled.connect(self._on_play_toggled)
        self._controls.reset_requested.connect(self._on_reset_requested)
        self._controls.export_requested.connect(self._on_export)
        self._controls.panel_visibility_changed.connect(lambda name, visible: self._panels[name].setVisible(visible))
        self._controls.color_mode_changed.connect(self._on_color_mode_changed)
        self._controls.grid_limit_changed.connect(self._on_grid_limit_changed)
        self._controls.heater_mode_changed.connect(self._on_heater_mode_changed)
        self._controls.balance_curve_toggled.connect(self._balance.set_curve_visible)

    def _sync_controls(self) -> None:
        """Pokazuje stan sesji w panelu sterowania i ustawia nagrzewnicę na mapie."""
        self._controls.sync_to_session(self._session, self._grid_limit_full)
        self._heat_map.set_heater_mode(self._session.heater_mode, self._session.heater_settings.radius_m)

    def _on_play_toggled(self, playing: bool) -> None:
        """Zapamiętuje stan odtwarzania."""
        self._playing = playing

    def _on_reset_requested(self) -> None:
        """Zleca restart symulacji na początku następnej klatki, stan odtwarzania zostaje bez zmian."""
        self._restart_requested = True

    def _on_color_mode_changed(self, mode: ColorScaleMode) -> None:
        """Zapamiętuje tryb skali kolorów."""
        self._color_mode = mode

    def _on_grid_limit_changed(self, full: bool) -> None:
        """Zapamiętuje limit siatki i przestawia zakres suwaka siatki."""
        self._grid_limit_full = full
        self._sync_controls()

    def _on_heater_mode_changed(self, enabled: bool) -> None:
        """Ręcznie przełącza tryb nagrzewnicy."""
        self._session.set_heater_mode(enabled)
        self._sync_controls()

    def _on_export(self) -> None:
        """Zapisuje zrzut całego okna do `output/`, wynik albo błąd pokazuje w pasku stanu. Symulacja się nie zatrzymuje."""
        try:
            path = apply_png_export(self, self._session.scenario, OUTPUT_DIR, datetime.now())
        except ExportError as error:
            self.statusBar().showMessage(str(error), _EXPORT_MESSAGE_MS)
            return
        self.statusBar().showMessage(f"Zapisano {path}", _EXPORT_MESSAGE_MS)

    def _on_frame(self) -> None:
        """Jedna klatka: zmiany, krok symulacji albo odświeżenie stanu, rysowanie i pasek stanu w jednej rundzie malowania.

        Na czas klatki obszar wizualizacji i pasek stanu nie odświeżają się, a wykresy przeliczają swoje sceny od razu.
        Włączenie odświeżania na końcu maluje wszystko razem. Bez tego na Waylandzie okno malowało się i składało
        osobno po każdym wykresie, kilka razy na klatkę.
        Następna klatka jest umawiana także po wyjątku, więc jedna zepsuta klatka nie zatrzymuje animacji.
        """
        started = time.perf_counter()
        frozen = (self._view_area, self.statusBar())
        for widget in frozen:
            widget.setUpdatesEnabled(False)
        try:
            self._render_frame()
        finally:
            for widget in frozen:
                widget.setUpdatesEnabled(True)
            self._schedule_next_frame(started)
        now = time.perf_counter()
        interval = now - self._last_frame_time
        self._last_frame_time = now
        self.frame_rendered.emit(interval)

    def _schedule_next_frame(self, started: float) -> None:
        """Umawia następną klatkę `FRAME_INTERVAL_MS` po początku bieżącej, a po dłuższej klatce zaraz po niej.

        Timer jest jednorazowy, bo cykliczny wołał o nową klatkę, zanim poprzednia się skończyła. Na Windowsie takie
        zaległe klatki mają pierwszeństwo przed myszą, klawiaturą i zwykłymi timerami, więc okno przestawało odpowiadać.
        """
        elapsed_ms = (time.perf_counter() - started) * 1000
        self._timer.start(max(_MIN_FRAME_GAP_MS, round(FRAME_INTERVAL_MS - elapsed_ms)))

    def _render_frame(self) -> None:
        """Stosuje zmiany, liczy klatkę albo odświeża stan w pauzie, rysuje widoczne panele i pasek stanu."""
        self._apply_pending()
        frame = self._session.advance_frame(self._heat_map.heater_input()) if self._playing else self._session.current_frame()
        if frame.generation != self._generation:
            self._reset_panels(frame)
        color_range = frame.fixed_color_range if self._color_mode == ColorScaleMode.FIXED else resolve_auto_color_range(frame.field)
        grid = self._session.grid
        if self._heat_map.isVisible():
            self._heat_map.update_field(frame.field, color_range, grid)
        if self._surface.isVisible():
            self._surface.update_field(frame.field, color_range, grid)
        self._time_plot.append(frame)
        self._balance.append(frame)
        self._update_status(frame)
        for panel in (self._heat_map, self._time_plot, self._balance):
            panel.apply_scene_changes()

    def _apply_pending(self) -> None:
        """Stosuje zmiany zebrane od poprzedniej klatki i zlecony restart, a potem synchronizuje panel sterowania."""
        if not self._pending and not self._restart_requested:
            return
        changes, self._pending = self._pending, {}
        restarted = self._session.apply_changes(changes)
        if self._restart_requested and not restarted:
            self._session.restart()
        self._restart_requested = False
        self._sync_controls()

    def _reset_panels(self, frame: FrameResult) -> None:
        """Po restarcie ustawia jednostki osi i zaczyna wykres w czasie i bilans mocy od nowa w trybie bieżącego scenariusza."""
        self._generation = frame.generation
        academic = self._session.settings.plate is None
        unit = DIMENSIONLESS if academic else CENTIMETERS
        self._heat_map.set_length_unit(unit)
        self._surface.set_length_unit(unit)
        self._balance.reset(not academic)
        if academic:
            self._time_plot.reset(TimePlotMode.ERROR, _ERROR_LABELS, "-")
        else:
            self._time_plot.reset(TimePlotMode.PROBES, tuple(probe.label for probe in self._session.probe_points), "s")

    def _update_status(self, frame: FrameResult) -> None:
        """Odświeża pasek stanu: czas z jednostką, kroki na klatkę, FPS z ostatniej sekundy, maksimum i ostrzeżenie."""
        now = time.perf_counter()
        self._frame_times.append(now)
        while self._frame_times[0] < now - _FPS_WINDOW_S:
            self._frame_times.popleft()
        material = self._session.material
        if material is None:
            self._time_label.setText(f"t = {frame.time:.5f} (bezwymiarowy)")
            self._max_label.setText(f"u max = {frame.max_temperature:.4f}")
        else:
            self._time_label.setText(f"t = {frame.time:.2f} s")
            self._max_label.setText(f"T max = {frame.max_temperature:.2f} C")
        self._steps_label.setText(f"kroki/klatkę: {frame.steps}")
        self._fps_label.setText(f"FPS: {len(self._frame_times) / _FPS_WINDOW_S:.0f}")
        self._warning_label.setVisible(frame.over_limit)
        if frame.over_limit and material is not None:
            limit = material.temperature_limit_c.value
            self._warning_label.setText(f"UWAGA: T max powyżej temperatury granicznej ({material.limit_kind.value} {limit:.0f} C, {material.name})")
