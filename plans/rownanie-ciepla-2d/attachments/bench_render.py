"""Benchmark of pyqtgraph redraw speed: heat map, 3D surface and a time plot updated every frame.

For each grid size the window redraws a changing N x N field as fast as possible for a fixed time
and prints the achieved frames per second, once with the full 3D surface and once with the
3D surface decimated to at most DECIMATED nodes per side.
"""

import sys
import time

import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from PySide6 import QtCore, QtWidgets

DURATION_S = 3.0
DECIMATED = 200


class Bench(QtWidgets.QWidget):
    """Window with three panels that redraws a synthetic field and counts frames."""

    def __init__(self, sizes: list[int]) -> None:
        super().__init__()
        self.resize(1600, 900)
        layout = QtWidgets.QHBoxLayout(self)
        self.image_view = pg.PlotWidget()
        self.image = pg.ImageItem()
        self.image_view.addItem(self.image)
        self.image.setLookupTable(pg.colormap.get("inferno").getLookupTable(nPts=256))
        self.gl_view = gl.GLViewWidget()
        self.surface = gl.GLSurfacePlotItem(shader="heightColor", computeNormals=False)
        self.gl_view.addItem(self.surface)
        self.plot = pg.PlotWidget()
        self.curve = self.plot.plot()
        layout.addWidget(self.image_view, 2)
        layout.addWidget(self.gl_view, 2)
        layout.addWidget(self.plot, 1)
        self.cases = [(n, dec) for n in sizes for dec in (False, True)]
        self.history: list[float] = []
        self.timer = QtCore.QTimer(self)
        self.timer.setInterval(0)
        self.timer.timeout.connect(self.frame)
        self.start_case()

    def start_case(self) -> None:
        """Prepare grids for the next case or quit when all cases are done."""
        if not self.cases:
            QtWidgets.QApplication.quit()
            return
        self.n, self.decimate = self.cases.pop(0)
        x = np.linspace(0.0, 1.0, self.n)
        self.base = np.sin(np.pi * x)[:, None] * np.sin(np.pi * x)[None, :]
        self.step = max(1, self.n // DECIMATED) if self.decimate else 1
        xs = x[:: self.step]
        self.surface.setData(x=xs * 10, y=xs * 10, z=self.base[:: self.step, :: self.step])
        self.frames = 0
        self.t_start = time.perf_counter()
        self.timer.start()

    def frame(self) -> None:
        """Push one new field to all three panels and finish the case after DURATION_S."""
        phase = time.perf_counter()
        field = self.base * (1.0 + 0.3 * np.sin(phase * 3.0))
        self.image.setImage(field, autoLevels=False, levels=(0.0, 1.3))
        self.surface.setData(z=field[:: self.step, :: self.step] * 3)
        self.history.append(float(field[self.n // 2, self.n // 2]))
        self.curve.setData(np.asarray(self.history[-3000:]))
        self.frames += 1
        elapsed = time.perf_counter() - self.t_start
        if elapsed >= DURATION_S:
            self.timer.stop()
            label = f"3D co {self.step}" if self.decimate else "3D pelne"
            print(f"N={self.n:5d} {label:10s} fps={self.frames / elapsed:7.1f} frame={elapsed / self.frames * 1e3:6.2f}ms", flush=True)
            QtCore.QTimer.singleShot(200, self.start_case)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = Bench([int(s) for s in sys.argv[1:]])
    window.show()
    app.exec()
