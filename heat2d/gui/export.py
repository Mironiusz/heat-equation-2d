from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import QWidget

from heat2d.settings import ScenarioKind


class ExportError(RuntimeError):
    def __init__(self, path: Path) -> None:
        super().__init__(f"Nie udało się zapisać pliku PNG: {path}")
        self.path = path


def save_png(widget: QWidget, scenario: ScenarioKind, output_dir: Path, now: datetime) -> Path:
    """Milisekundy w nazwie chronią przed nadpisaniem pliku przy dwóch kliknięciach w tej samej sekundzie."""
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"heat2d_{now:%Y-%m-%d}_{now:%H-%M-%S}-{now.microsecond // 1000:03d}_{scenario.value}.png"
    if not widget.grab().save(str(path), "PNG"):
        raise ExportError(path)
    return path
