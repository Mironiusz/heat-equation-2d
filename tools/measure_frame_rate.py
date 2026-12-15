"""Pomiar liczby klatek na sekundę okna symulacji dla zadanych rozmiarów siatki.

Uruchomienie: `make measure-fps N="500 550 600"`.
Okno ma widoczne cztery panele i wszystkie siedem krzywych bilansu mocy. Wynik służy do ustalenia pełnego limitu siatki
`GRID_NODES_FULL_LIMIT` w `heat2d/heat2d_config.py`.
"""

import sys

from PySide6.QtCore import QEventLoop, Qt, QTimer
from PySide6.QtWidgets import QApplication

from heat2d.heat2d_config import DEFAULT_CONFIG_PATH
from heat2d.heat2d_gui.heat2d_gui_window import MainWindow
from heat2d.heat2d_helpers.heat2d_helpers_config_file import fetch_simulation_config
from heat2d.heat2d_records import BalanceCurve, ScenarioKind, SettingKey

_MEASURED_SCENARIO = ScenarioKind.HEATING_PLATE
_USAGE = "Użycie: python tools/measure_frame_rate.py N [N ...], gdzie N to liczba węzłów na dłuższym boku siatki."


def measure_frame_rate(grid_nodes: int, warmup_s: float = 2.0, measure_s: float = 10.0) -> float:
    """Mierzy średnie FPS prawdziwego okna symulacji płytki do grzania przy siatce `grid_nodes` węzłów na bok.

    Okno jest zmaksymalizowane, cztery panele widoczne, wszystkie krzywe bilansu włączone, skala stała, nagrzewnica
    nieaktywna, a tempo równe krokowi czasu, więc każda klatka liczy dokładnie jeden krok (z pominięciem limitu suwaków).
    Po rozgrzewce, która obejmuje też budowę solvera dla nowej siatki, zlicza klatki z sygnału `frame_rendered`
    przez `measure_s` sekund.
    Wymaga działającej instancji `QApplication`.
    """
    config = fetch_simulation_config(DEFAULT_CONFIG_PATH)
    window = MainWindow(config)
    time_step = config.scenarios[_MEASURED_SCENARIO].time_step
    window.controls.set_grid_limit_full(True)
    for curve in BalanceCurve:
        window.controls.set_balance_curve_checked(curve, True)
    window.queue_changes({SettingKey.SCENARIO: str(_MEASURED_SCENARIO), SettingKey.GRID_NODES: float(grid_nodes), SettingKey.TEMPO: time_step})
    window.controls.set_playing(True)
    window.showMaximized()
    _wait(warmup_s)
    intervals: list[float] = []
    window.frame_rendered.connect(intervals.append)
    _wait(measure_s)
    frame_rate = len(intervals) / sum(intervals)
    grid_shape = window.session.grid.shape
    window.close()
    window.deleteLater()
    if max(grid_shape) != grid_nodes:
        raise RuntimeError(f"Siatka okna ma kształt {grid_shape}, a pomiar dotyczy N = {grid_nodes}")
    return frame_rate


def _wait(seconds: float) -> None:
    """Kręci pętlą zdarzeń Qt przez zadany czas, żeby timer okna mógł liczyć i rysować klatki."""
    loop = QEventLoop()
    QTimer.singleShot(round(seconds * 1000), loop.quit)
    loop.exec()


def main() -> int:
    """Mierzy FPS dla każdego N z wiersza poleceń i wypisuje tabelę, bez argumentów pokazuje sposób użycia.

    Konteksty OpenGL kolejnych okien są współdzielone, bo pyqtgraph trzyma skompilowane shadery w globalnym cache
    i bez tego drugie okno w tym samym procesie dostaje program shadera z kontekstu, który już nie istnieje.
    """
    if len(sys.argv) < 2:
        print(_USAGE, file=sys.stderr)
        return 2
    grid_sizes = [int(argument) for argument in sys.argv[1:]]
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    print("| N    | FPS   |")
    print("| ---- | ----- |")
    for grid_nodes in grid_sizes:
        frame_rate = measure_frame_rate(grid_nodes)
        print(f"| {grid_nodes:<4} | {frame_rate:5.1f} |", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
