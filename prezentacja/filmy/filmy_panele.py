"""Same panele aplikacji, bez okna: ukryty panel karmiony klatkami sesji i złożenie kilku paneli w jedną klatkę filmu.

Rysuje je ten sam kod co w oknie, ale panel jest mały i powiększony na filmie, więc jego napisy widać z końca sali.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from PySide6.QtCore import QRect, QRectF, QSize, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication, QWidget

PANEL_ZOOM = 3
"""Tyle razy panel jest na filmie większy niż w oknie aplikacji, razem z napisami."""


@dataclass(frozen=True)
class PanelPlace:
    """Panel i jego miejsce na klatce filmu. `crop` to wycinek panelu `x, y, szerokość, wysokość` w ułamkach jego rozmiaru."""

    panel: QWidget
    target: QRect
    crop: tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0)


def create_panel[PanelT: QWidget](kind: type[PanelT], target: QSize) -> PanelT:
    """Tworzy panel aplikacji klasy `kind`, którego nie widać na ekranie, do miejsca wielkości `target` na filmie."""
    panel = kind()
    panel.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    panel.resize(target / PANEL_ZOOM)
    panel.show()
    QApplication.processEvents()
    return panel


def compose_panels(places: Sequence[PanelPlace], width: int, height: int) -> QImage:
    """Składa zrzuty paneli w jedną klatkę `width x height` na czarnym tle.

    Osie układają swoje opisy dopiero w pętli zdarzeń Qt, więc bez niej opis osi nachodzi na liczby.
    """
    QApplication.processEvents()
    canvas = QImage(width, height, QImage.Format.Format_RGB888)
    canvas.fill(Qt.GlobalColor.black)
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    for place in places:
        shot = place.panel.grab().toImage()
        shot.setDevicePixelRatio(1.0)
        x, y, w, h = place.crop
        painter.drawImage(
            QRectF(place.target), shot, QRectF(x * shot.width(), y * shot.height(), w * shot.width(), h * shot.height())
        )
    painter.end()
    return canvas
