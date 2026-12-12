"""Check whether QWidget.grab() of a whole window captures the content of a pyqtgraph GLViewWidget."""

import sys

import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from PySide6 import QtCore, QtGui, QtWidgets


def main() -> None:
    """Open a window with a 2D image and a 3D surface, grab it and report pixel variety in each half."""
    app = QtWidgets.QApplication(sys.argv)
    window = QtWidgets.QWidget()
    window.resize(800, 400)
    layout = QtWidgets.QHBoxLayout(window)
    plot = pg.PlotWidget()
    image = pg.ImageItem(np.random.default_rng(0).random((50, 50)))
    plot.addItem(image)
    view = gl.GLViewWidget()
    x = np.linspace(-1, 1, 50)
    z = np.exp(-(x[:, None] ** 2 + x[None, :] ** 2) * 3)
    colors = np.ones((50, 50, 4))
    colors[..., 0] = z
    colors[..., 2] = 1 - z
    view.addItem(gl.GLSurfacePlotItem(x=x * 10, y=x * 10, z=z * 5, colors=colors.reshape(-1, 4)))
    layout.addWidget(plot)
    layout.addWidget(view)
    window.show()

    def grab() -> None:
        """Grab the window and print how many distinct colours each half contains."""
        img = window.grab().toImage().convertToFormat(QtGui.QImage.Format.Format_RGB32)
        width, height = img.width(), img.height()
        ptr = img.constBits()
        arr = np.frombuffer(ptr, dtype=np.uint8).reshape(height, img.bytesPerLine() // 4, 4)[:, :width, :3]
        left = arr[:, : width // 2].reshape(-1, 3)
        right = arr[:, width // 2 :].reshape(-1, 3)
        print("left distinct colours:", len(np.unique(left, axis=0)))
        print("right (GL) distinct colours:", len(np.unique(right, axis=0)))
        app.quit()

    QtCore.QTimer.singleShot(800, grab)
    app.exec()


if __name__ == "__main__":
    main()
