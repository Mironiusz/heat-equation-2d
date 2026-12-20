import os
import subprocess
import sys
from pathlib import Path
from types import TracebackType
from typing import Self

from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtGui import QImage

FRAMES_PER_SECOND = 30
_JPEG_QUALITY = 97


def find_ffmpeg() -> Path:
    """Ffmpeg z najnowszej instalacji Playwrighta. Umie tylko VP8, dlatego filmy są w WebM."""
    root = Path(os.environ["LOCALAPPDATA"]) if sys.platform == "win32" else Path.home() / ".cache"
    found = sorted((root / "ms-playwright").glob("ffmpeg-*/ffmpeg-*"))
    if not found:
        raise FileNotFoundError(
            f"Brak ffmpega w {root / 'ms-playwright'}. Zainstaluj go: cd prezentacja && npx playwright install ffmpeg"
        )
    return found[-1]


class FilmWriter:
    """Koduje klatki do pliku WebM. Działa w bloku `with`, a wszystkie klatki muszą mieć ten sam rozmiar."""

    def __init__(self, path: Path, bitrate: str) -> None:
        """`bitrate` to górna granica, np. `4M`."""
        self._path = path
        source = f"-f image2pipe -c:v mjpeg -framerate {FRAMES_PER_SECOND} -i pipe:0"
        codec = (
            f"-c:v libvpx -crf 8 -b:v {bitrate} -g {FRAMES_PER_SECOND}"
            " -quality good -cpu-used 1 -threads 8 -pix_fmt yuv420p"
        )
        self._process = subprocess.Popen(
            [str(find_ffmpeg()), "-y", "-loglevel", "error", *source.split(), *codec.split(), str(path)],
            stdin=subprocess.PIPE,
        )

    def __enter__(self) -> Self:
        return self

    def add(self, image: QImage) -> None:
        buffer = QBuffer()
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        # typy PySide6 nie przewidują formatu jako str przy zapisie do bufora
        image.save(buffer, "JPEG", _JPEG_QUALITY)  # type: ignore[call-overload]
        if self._process.stdin is None:
            raise RuntimeError("ffmpeg nie ma otwartego wejścia")
        self._process.stdin.write(bytes(buffer.data().data()))

    def __exit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None:
        if self._process.stdin is not None:
            self._process.stdin.close()
        code = self._process.wait()
        if code != 0 and error is None:
            raise RuntimeError(f"ffmpeg zakończył się kodem {code} przy pliku {self._path}")
