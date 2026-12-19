"""Nagrywanie prawdziwego okna aplikacji: skrypt jeździ myszą po mapie i zmienia ustawienia, a okno liczy i maluje klatki na jego polecenie."""

from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QImage, QMouseEvent
from PySide6.QtWidgets import QApplication

from heat2d.config_file import load_config
from heat2d.gui.panels import CENTIMETERS
from heat2d.gui.window import MainWindow
from heat2d.model import FrameResult
from heat2d.settings import DEFAULT_CONFIG_PATH, SettingKey

FILM_SIZE = (1600, 900)
"""Rozmiar okna i klatki nagrania."""


class ApplicationRecorder:
    """Okno aplikacji, które liczy i maluje jak zwykle, ale nie pokazuje się na ekranie i nie idzie samo do przodu.

    Timer okna jest zatrzymany, a klatki woła `advance`. Gdyby tykał dalej, okno liczyłoby symulację także wtedy,
    gdy skrypt zapisuje klatkę, i na filmie brakowałoby kawałków symulacji.
    Mysz wysyła do mapy ciepła prawdziwe zdarzenia Qt, więc działa ten sam kod co przy ręce użytkownika.
    """

    def __init__(self, changes: dict[SettingKey, float | str]) -> None:
        """Otwiera okno z ustawieniami `changes`, na początku symulacji, z włączoną animacją.

        Licznik FPS jest ukryty, bo robienie zrzutów spowalnia okno i licznik pokazywałby prędkość nagrywania.
        """
        self.window = MainWindow(load_config(DEFAULT_CONFIG_PATH))
        self.window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        self.window.resize(*FILM_SIZE)
        self.window._fps_label.hide()
        self.window.show()
        self.change(changes)
        self.advance()
        self.set_playing(True)

    @property
    def frame(self) -> FrameResult:
        """Bieżący stan symulacji w oknie."""
        return self.window.session.current_frame()

    def change(self, changes: dict[SettingKey, float | str]) -> None:
        """Przestawia ustawienia na żywo. Okno zastosuje je w następnej klatce, tak jak po ruszeniu suwaka."""
        self.window.queue_changes(changes)

    def set_playing(self, playing: bool) -> None:
        """Wciska przycisk startu albo pauzy. Na pauzie okno dalej stosuje zmiany ustawień, ale czas symulacji stoi."""
        self.window.controls.set_playing(playing)

    def advance(self) -> None:
        """Liczy i maluje dokładnie jedną klatkę okna, a potem zatrzymuje timer, który okno ustawiło na następną."""
        self.window._on_frame()
        self.window._timer.stop()
        QApplication.processEvents()

    def grab(self) -> QImage:
        """Zwraca zrzut okna w rozmiarze `FILM_SIZE`."""
        return (
            self.window.grab()
            .toImage()
            .scaled(*FILM_SIZE, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        )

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
