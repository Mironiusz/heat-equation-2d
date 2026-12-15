"""Nagrywanie prawdziwego okna aplikacji: skrypt jeździ myszą po mapie i zmienia ustawienia, a okno liczy i maluje samo."""

from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QImage, QMouseEvent
from PySide6.QtWidgets import QApplication

from heat2d.heat2d_config import DEFAULT_CONFIG_PATH
from heat2d.heat2d_gui.heat2d_gui_panels import CENTIMETERS
from heat2d.heat2d_gui.heat2d_gui_window import MainWindow
from heat2d.heat2d_helpers.heat2d_helpers_config_file import fetch_simulation_config
from heat2d.heat2d_records import SettingKey

FILM_SIZE = (1600, 900)
"""Rozmiar okna i klatki nagrania."""


class ApplicationRecorder:
    """Okno aplikacji, które liczy i maluje jak zwykle, ale nie pokazuje się na ekranie.

    Mysz wysyła do mapy ciepła prawdziwe zdarzenia Qt, więc działa ten sam kod co przy ręce użytkownika.
    """

    def __init__(self, changes: dict[SettingKey, float | str]) -> None:
        """Otwiera okno z ustawieniami `changes` i uruchamia animację.

        Licznik FPS jest ukryty, bo robienie zrzutów spowalnia okno i licznik pokazywałby prędkość nagrywania.
        """
        self.window = MainWindow(fetch_simulation_config(DEFAULT_CONFIG_PATH))
        self.window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        self.window.resize(*FILM_SIZE)
        self.window._fps_label.hide()
        self.window.show()
        self.window.queue_changes(changes)
        self.window.controls.set_playing(True)
        self.next_frame()

    def next_frame(self) -> QImage:
        """Czeka na następną klatkę okna i zwraca jej zrzut w rozmiarze `FILM_SIZE`."""
        rendered: list[float] = []
        connection = self.window.frame_rendered.connect(rendered.append)
        while not rendered:
            QApplication.processEvents()
        self.window.frame_rendered.disconnect(connection)
        return self.window.grab().toImage().scaled(*FILM_SIZE, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)

    def move_mouse(self, x_m: float, y_m: float) -> None:
        """Przesuwa kursor nad punkt płytki podany w metrach."""
        self._send_mouse(QEvent.Type.MouseMove, Qt.MouseButton.NoButton, x_m, y_m)

    def press_mouse(self, x_m: float, y_m: float) -> None:
        """Wciska lewy przycisk nad punktem płytki, czyli zapala nagrzewnicę."""
        self._send_mouse(QEvent.Type.MouseButtonPress, Qt.MouseButton.LeftButton, x_m, y_m)

    def release_mouse(self, x_m: float, y_m: float) -> None:
        """Puszcza lewy przycisk, czyli gasi nagrzewnicę."""
        self._send_mouse(QEvent.Type.MouseButtonRelease, Qt.MouseButton.LeftButton, x_m, y_m)

    def close(self) -> None:
        """Zamyka okno po nagraniu."""
        self.window.close()

    def _send_mouse(self, kind: QEvent.Type, button: Qt.MouseButton, x_m: float, y_m: float) -> None:
        """Wysyła zdarzenie myszy do wykresu mapy ciepła w scenariuszu z płytką w centymetrach."""
        plot = self.window._heat_map._plot
        scene = plot.getPlotItem().vb.mapViewToScene(QPointF(x_m * CENTIMETERS.scale, y_m * CENTIMETERS.scale))
        position = QPointF(plot.mapFromScene(scene))
        viewport = plot.viewport()
        QApplication.sendEvent(viewport, QMouseEvent(kind, position, QPointF(viewport.mapToGlobal(position)), button, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier))
