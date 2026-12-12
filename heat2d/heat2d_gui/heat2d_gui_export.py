"""Eksport bieżącego widoku okna do pliku PNG w katalogu `output/`."""

from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import QWidget

from heat2d.heat2d_records import ScenarioKind


class ExportError(RuntimeError):
    """Nie udało się zapisać zrzutu okna, `path` to plik, którego nie zapisano."""

    def __init__(self, path: Path) -> None:
        """Zapamiętuje ścieżkę pliku, którego zapis się nie udał."""
        super().__init__(f"Nie udało się zapisać pliku PNG: {path}")
        self.path = path


def apply_png_export(widget: QWidget, scenario: ScenarioKind, output_dir: Path, now: datetime) -> Path:
    """Zapisuje zrzut widżetu (razem z panelem OpenGL) do PNG i zwraca ścieżkę pliku.

    Katalog jest zakładany przy pierwszym zapisie. Nazwa pliku to
    `heat2d_<RRRR-MM-DD>_<GG-MM-SS>-<milisekundy>_<scenariusz>.png`, milisekundy chronią przed nadpisaniem
    przy dwóch kliknięciach w tej samej sekundzie. Nieudany zapis zgłasza `ExportError`.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"heat2d_{now:%Y-%m-%d}_{now:%H-%M-%S}-{now.microsecond // 1000:03d}_{scenario.value}.png"
    if not widget.grab().save(str(path), "PNG"):
        raise ExportError(path)
    return path
