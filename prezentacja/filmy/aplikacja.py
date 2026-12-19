from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QImage, QMouseEvent
from PySide6.QtWidgets import QApplication

from heat2d.config_file import load_config
from heat2d.gui.panels import CENTIMETERS
from heat2d.gui.window import MainWindow
from heat2d.model import FrameResult
from heat2d.settings import DEFAULT_CONFIG_PATH, SettingKey

FILM_SIZE = (1600, 900)


class ApplicationRecorder:
    """Prawdziwe okno aplikacji, którego nie widać na ekranie. Każdą klatkę woła `advance`, a timer okna stoi,
    bo inaczej symulacja biegłaby dalej podczas zapisu klatki i na filmie brakowałoby jej kawałków."""

    def __init__(self, changes: dict[SettingKey, float | str]) -> None:
        self.window = MainWindow(load_config(DEFAULT_CONFIG_PATH))
        self.window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        self.window.resize(*FILM_SIZE)
        # zrzuty spowalniają okno, więc licznik pokazywałby prędkość nagrywania
        self.window._fps_label.hide()
        self.window.show()
        self.change(changes)
        self.advance()
        self.set_playing(True)

    @property
    def frame(self) -> FrameResult:
        return self.window.session.current_frame()

    def change(self, changes: dict[SettingKey, float | str]) -> None:
        """Okno zastosuje zmiany w następnej klatce, tak jak po ruszeniu suwaka."""
        self.window.queue_changes(changes)

    def set_playing(self, playing: bool) -> None:
        """Na pauzie okno dalej stosuje zmiany ustawień, ale czas symulacji stoi."""
        self.window.controls.set_playing(playing)

    def advance(self) -> None:
        """Liczy i maluje jedną klatkę. Na jej końcu okno ustawia timer na następną, więc trzeba go zatrzymać."""
        self.window._on_frame()
        self.window._timer.stop()
        QApplication.processEvents()

    def grab(self) -> QImage:
        return (
            self.window.grab()
            .toImage()
            .scaled(*FILM_SIZE, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        )

    def move_mouse(self, x_m: float, y_m: float) -> None:
        self._send_mouse(QEvent.Type.MouseMove, Qt.MouseButton.NoButton, x_m, y_m)

    def press_mouse(self, x_m: float, y_m: float) -> None:
        self._send_mouse(QEvent.Type.MouseButtonPress, Qt.MouseButton.LeftButton, x_m, y_m)

    def release_mouse(self, x_m: float, y_m: float) -> None:
        self._send_mouse(QEvent.Type.MouseButtonRelease, Qt.MouseButton.LeftButton, x_m, y_m)

    def close(self) -> None:
        self.window.close()

    def _send_mouse(self, kind: QEvent.Type, button: Qt.MouseButton, x_m: float, y_m: float) -> None:
        """Wysyła do mapy ciepła prawdziwe zdarzenie Qt, więc działa ten sam kod co przy ręce użytkownika."""
        plot = self.window._heat_map._plot
        scene = plot.getPlotItem().vb.mapViewToScene(QPointF(x_m * CENTIMETERS.scale, y_m * CENTIMETERS.scale))
        position = QPointF(plot.mapFromScene(scene))
        viewport = plot.viewport()
        QApplication.sendEvent(
            viewport,
            QMouseEvent(
                kind,
                position,
                QPointF(viewport.mapToGlobal(position)),
                button,
                Qt.MouseButton.LeftButton,
                Qt.KeyboardModifier.NoModifier,
            ),
        )
