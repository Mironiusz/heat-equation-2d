"""Pojedyncze panele aplikacji bez okna. Są małe i powiększone na filmie, żeby napisy było widać z końca sali."""

from collections.abc import Sequence
from dataclasses import dataclass

from PySide6.QtCore import QRect, QRectF, QSize, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication, QWidget

PANEL_ZOOM = 3


@dataclass(frozen=True)
class PanelPlace:
    """`crop` to wycinek panelu `x, y, szerokość, wysokość` w ułamkach jego rozmiaru."""

    panel: QWidget
    target: QRect
    crop: tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0)


def create_panel[PanelT: QWidget](kind: type[PanelT], target: QSize) -> PanelT:
    """Panel, którego nie widać na ekranie. `target` to rozmiar na filmie, już po powiększeniu."""
    panel = kind()
    panel.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    panel.resize(target / PANEL_ZOOM)
    panel.show()
    QApplication.processEvents()
    return panel


def compose_panels(places: Sequence[PanelPlace], width: int, height: int) -> QImage:
    # bez tego opis osi nachodzi na liczby, bo osie układają się dopiero w pętli zdarzeń Qt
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
