"""Wzorzec zachowania aplikacji: wyniki symulacji, błędy konfiguracji i okno, zapisane przed zmianami i porównywane po nich.

    venv/bin/python plans/deczatyzacja-kodu/attachments/wzorzec.py zapisz output/wzorzec
    venv/bin/python plans/deczatyzacja-kodu/attachments/wzorzec.py porownaj output/wzorzec

Wzorzec jest ważny tylko na komputerze, na którym powstał, dlatego leży w `output/`, poza gitem. Liczba wątków jest
ustalona, bo od niej zależą ostatnie bity wyniku mnożenia macierzy.
"""

import copy
import hashlib
import json
import os
import re
import sys
import tempfile
import tomllib
from collections.abc import Iterator
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "8"
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication, QCheckBox, QComboBox, QGroupBox, QLabel, QPushButton, QRadioButton, QSlider

try:
    from heat2d.config_file import SimulationConfigError, load_config
    from heat2d.gui.window import MainWindow
    from heat2d.model import HeaterInput
    from heat2d.settings import DEFAULT_CONFIG_PATH, BalanceCurve, ScenarioKind, SettingKey
    from heat2d.simulation import SimulationSession
except ModuleNotFoundError:  # nazwy sprzed etapu 1
    from heat2d.heat2d_config import DEFAULT_CONFIG_PATH
    from heat2d.heat2d_gui.heat2d_gui_window import MainWindow
    from heat2d.heat2d_helpers.heat2d_helpers_config_file import SimulationConfigError
    from heat2d.heat2d_helpers.heat2d_helpers_config_file import fetch_simulation_config as load_config
    from heat2d.heat2d_logic import SimulationSession
    from heat2d.heat2d_records import BalanceCurve, HeaterInput, ScenarioKind, SettingKey

# Zmiany w trakcie przebiegu: klatka -> ustawienia. Każde ustawienie na żywo zmienia się choć raz.
PLATE_CHANGES = {
    15: {SettingKey.HEATER_POWER: 60.0, SettingKey.HEATER_RADIUS: 0.015},
    30: {SettingKey.MATERIAL: "copper", SettingKey.THICKNESS: 0.003},
    40: {SettingKey.HEAT_TRANSFER: 35.0, SettingKey.AMBIENT_TEMPERATURE: 5.0},
    50: {SettingKey.TIME_STEP: 0.03, SettingKey.TEMPO: 0.07},
    60: {SettingKey.MATERIAL: "fr4"},
    70: {SettingKey.INITIAL_TEMPERATURE: 90.0},
    75: {SettingKey.PLATE_WIDTH: 0.07, SettingKey.PLATE_HEIGHT: 0.11},
}
SOURCE_CHANGES = {
    20: {SettingKey.SOURCE_POWER: 12.0, SettingKey.CYCLE_ON: 2.0, SettingKey.CYCLE_OFF: 3.0},
    45: {SettingKey.SOURCE_PROFILE: "constant"},
    80: {SettingKey.SOURCE_SIZE: 0.09, SettingKey.SOURCE_CENTER_X: 0.06, SettingKey.SOURCE_CENTER_Y: 0.01},
}
ACADEMIC_CHANGES = {30: {SettingKey.TIME_STEP: 3e-4}, 60: {SettingKey.GRID_NODES: 57.0}}


def simulation_lines() -> Iterator[str]:
    config = load_config(DEFAULT_CONFIG_PATH)
    for kind in ScenarioKind:
        session = SimulationSession(config)
        session.apply_changes({SettingKey.SCENARIO: kind.value})
        academic = kind == ScenarioKind.ACADEMIC
        if not academic:
            session.set_heater_mode(True)
        for k in range(100):
            changes = ACADEMIC_CHANGES.get(k, {}) if academic else dict(PLATE_CHANGES.get(k, {}))
            if kind == ScenarioKind.HEATED_ELEMENT:
                changes |= SOURCE_CHANGES.get(k, {})
            if changes:
                session.apply_changes(changes)
            frame = session.advance_frame(HeaterInput(k % 10 != 9, 0.03 + 0.0005 * k, 0.05))
            numbers = [frame.time, frame.duration_s, frame.max_temperature, *frame.probe_values]
            numbers += [frame.energy_j, frame.energy_start_j, frame.heat_source_j, frame.heat_heater_j]
            numbers += [frame.heat_surface_j, frame.heat_edges_j, frame.energy_supplied_j, frame.energy_lost_j]
            numbers += [frame.fixed_color_range.low, frame.fixed_color_range.high]
            if frame.error is not None:
                numbers += [frame.error.max_abs, frame.error.rms]
            field = hashlib.sha256(frame.field.tobytes()).hexdigest()[:24]
            state = f"{frame.generation} {frame.steps} {frame.field.shape} {frame.over_limit}"
            yield f"{kind.value} {k} {state} {field} {' '.join(number.hex() for number in numbers)}"


def toml_text(table: dict, path: str = "") -> str:
    plain = {key: value for key, value in table.items() if not isinstance(value, dict)}
    lines = [f"[{path}]"] if path else []
    lines += [f"{key} = {json.dumps(value, ensure_ascii=False)}" for key, value in plain.items()]
    nested = [toml_text(table[key], f"{path}.{key}".lstrip(".")) for key in table if key not in plain]
    return "\n".join(lines + nested)


def broken_configs(data: dict) -> Iterator[tuple[str, dict]]:
    """Każde pole po kolei: bez klucza, ze złym typem, za małe i za duże, a w każdej tabeli jeden klucz nadmiarowy."""

    def tables(table: dict, path: tuple[str, ...]) -> Iterator[tuple[str, ...]]:
        yield path
        for key, value in table.items():
            if isinstance(value, dict):
                yield from tables(value, (*path, key))

    def at(root: dict, path: tuple[str, ...]) -> dict:
        for key in path:
            root = root[key]
        return root

    for path in tables(data, ()):
        extra = copy.deepcopy(data)
        at(extra, path)["extra_key"] = 1
        yield ".".join((*path, "extra_key")), extra
        for key, value in at(data, path).items():
            name = ".".join((*path, key))
            missing = copy.deepcopy(data)
            del at(missing, path)[key]
            yield f"{name} brak", missing
            for wrong in ("", "napis", True, -1e9, 1e9, 5) if not isinstance(value, dict) else ("napis",):
                changed = copy.deepcopy(data)
                at(changed, path)[key] = wrong
                yield f"{name} = {wrong!r}", changed


def load_message(text: str) -> str:
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "simulation.toml"
        path.write_text(text, encoding="utf-8")
        try:
            load_config(path)
        except SimulationConfigError as error:
            return str(error).replace(directory, "")
    return "wczytany"


def config_lines() -> Iterator[str]:
    data = tomllib.loads(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
    yield f"bez zmian: {load_message(toml_text(data))}"
    yield f"zła składnia: {load_message('zepsute = = 1')}"
    yield f"brak pliku: {missing_file_message()}"
    for name, config in broken_configs(data):
        message = load_message(toml_text(config))
        yield f"{name}: {message}"
        bounds = re.search(r"w zakresie \[(\S+), (\S+)\]", message)
        if bounds and name.endswith("= 1000000000.0"):
            *path, key = name.removesuffix(" = 1000000000.0").split(".")
            for bound in bounds.groups():
                edge = copy.deepcopy(data)
                target = edge
                for part in path:
                    target = target[part]
                target[key] = int(bound) if key == "grid_nodes" else float(bound)
                yield f"{name.split(' ')[0]} = {bound} (granica): {load_message(toml_text(edge))}"


def missing_file_message() -> str:
    try:
        load_config(Path("nie-ma-takiego.toml"))
    except SimulationConfigError as error:
        return str(error)
    return "wczytany"


class Window:
    def __init__(self, shots: Path) -> None:
        self.shots = shots
        self.app = QApplication.instance() or QApplication(sys.argv[:1])
        self.window = MainWindow(load_config(DEFAULT_CONFIG_PATH))
        self.window._fps_label.hide()
        self.window._timer.stop()
        self.window.resize(1600, 2400)
        self.window.show()

    def frames(self, count: int) -> None:
        for _ in range(count):
            self.window._on_frame()
            self.window._timer.stop()
            self.app.processEvents()

    def mouse(self, kind: QEvent.Type, button: Qt.MouseButton, x_cm: float, y_cm: float) -> None:
        plot = self.window._heat_map._plot
        position = QPointF(plot.mapFromScene(plot.getPlotItem().vb.mapViewToScene(QPointF(x_cm, y_cm))))
        viewport = plot.viewport()
        place = QPointF(viewport.mapToGlobal(position))
        held = Qt.MouseButton.LeftButton
        event = QMouseEvent(kind, position, place, button, held, Qt.KeyboardModifier.NoModifier)
        self.app.sendEvent(viewport, event)

    def state(self, name: str) -> Iterator[str]:
        """Zrzut okna do PNG i wszystkie napisy oraz pozycje kontrolek jako tekst, żeby było widać, co się różni."""
        self.window.grab().toImage().save(str(self.shots / f"{name}.png"))
        for kind in (QGroupBox, QLabel, QPushButton, QCheckBox, QRadioButton, QComboBox, QSlider):
            for i, widget in enumerate(self.window.findChildren(kind)):
                if widget is self.window._fps_label:
                    continue
                if isinstance(widget, QSlider):
                    shown = f"{widget.minimum()} {widget.maximum()} {widget.value()}"
                elif isinstance(widget, QComboBox):
                    shown = f"{[widget.itemText(k) for k in range(widget.count())]} {widget.currentIndex()}"
                else:
                    shown = repr(widget.title() if isinstance(widget, QGroupBox) else widget.text())
                    shown += f" {widget.isChecked()}" if isinstance(widget, QCheckBox | QRadioButton) else ""
                yield f"{name} {kind.__name__} {i}: {shown} {'' if widget.isEnabled() else 'wyszarzony'}".rstrip()


def window_lines(shots: Path) -> Iterator[str]:
    w = Window(shots)
    controls = w.window.controls
    w.frames(2)
    yield from w.state("1-start")
    controls.set_playing(True)
    w.mouse(QEvent.Type.MouseMove, Qt.MouseButton.NoButton, 5, 5)
    w.mouse(QEvent.Type.MouseButtonPress, Qt.MouseButton.LeftButton, 5, 5)
    w.frames(40)
    yield from w.state("2-grzanie")
    w.mouse(QEvent.Type.MouseButtonRelease, Qt.MouseButton.LeftButton, 5, 5)
    w.frames(5)
    yield from w.state("3-puszczony-przycisk")
    for i, kind in enumerate((ScenarioKind.COOLING, ScenarioKind.HEATED_ELEMENT, ScenarioKind.ACADEMIC), start=4):
        w.window.queue_changes({SettingKey.SCENARIO: kind.value})
        w.frames(30)
        yield from w.state(f"{i}-{kind.value}")
    w.window.queue_changes({SettingKey.SCENARIO: ScenarioKind.HEATED_ELEMENT.value})
    w.frames(2)
    for curve in BalanceCurve:
        controls.set_balance_curve_checked(curve, True)
    w.frames(30)
    yield from w.state("7-wszystkie-krzywe")
    for i in range(len(controls.findChildren(QSlider))):
        for part, name in ((0, "min"), (1, "max"), (0.66, "")):
            slider = controls.findChildren(QSlider)[i]
            if slider.isEnabled():
                slider.setValue(round(slider.minimum() + part * (slider.maximum() - slider.minimum())))
                if name:
                    yield f"suwak {i} {name}: {slider.value()} {slider.parent().findChild(QLabel).text()}"
        w.frames(1)
    w.frames(10)
    yield from w.state("8-suwaki")
    controls.set_grid_limit_full(True)
    w.frames(1)
    yield from w.state("9-pelny-limit")


def record(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    parts = {"symulacja": simulation_lines(), "konfiguracja": config_lines(), "okno": window_lines(directory)}
    for name, lines in parts.items():
        text = "\n".join(lines) + "\n"
        (directory / f"{name}.txt").write_text(text, encoding="utf-8")
        print(f"{name}: {text.count(chr(10))} linii")


def differences(expected: Path, actual: Path) -> list[str]:
    found = []
    for name in sorted({path.name for path in [*expected.iterdir(), *actual.iterdir()]}):
        old, new = expected / name, actual / name
        if not old.exists() or not new.exists():
            found.append(f"{name}: jest tylko {'we wzorcu' if old.exists() else 'teraz'}")
        elif old.read_bytes() != new.read_bytes():
            found.append(f"{name}: inna treść")
            if old.suffix == ".txt":
                pairs = zip(old.read_text("utf-8").splitlines(), new.read_text("utf-8").splitlines(), strict=False)
                changed = [(a, b) for a, b in pairs if a != b]
                found += [f"  było: {a[:200]}\n  jest: {b[:200]}" for a, b in changed[:5]]
    return found


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in ("zapisz", "porownaj"):
        print(__doc__, file=sys.stderr)
        return 2
    reference = Path(sys.argv[2])
    if sys.argv[1] == "zapisz":
        record(reference)
        return 0
    with tempfile.TemporaryDirectory() as directory:
        record(Path(directory))
        found = differences(reference, Path(directory))
    print("\n".join(found) if found else "Bez różnic.")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
