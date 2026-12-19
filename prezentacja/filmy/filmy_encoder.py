"""Zapis klatek do filmu WebM programem ffmpeg, który instaluje się razem z Playwrightem."""

import os
import subprocess
import sys
from pathlib import Path
from types import TracebackType
from typing import Self

from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtGui import QImage

FRAMES_PER_SECOND = 30
"""Liczba klatek na sekundę wszystkich filmów."""

_JPEG_QUALITY = 97


def resolve_ffmpeg() -> Path:
    """Zwraca ścieżkę do ffmpega z najnowszej instalacji Playwrighta.

    Gdy go nie ma, zgłasza `FileNotFoundError` z poleceniem, które go instaluje.
    """
    root = Path(os.environ["LOCALAPPDATA"]) if sys.platform == "win32" else Path.home() / ".cache"
    found = sorted((root / "ms-playwright").glob("ffmpeg-*/ffmpeg-*"))
    if not found:
        raise FileNotFoundError(
            f"Brak ffmpega w {root / 'ms-playwright'}. Zainstaluj go: cd prezentacja && npx playwright install ffmpeg"
        )
    return found[-1]


class FilmWriter:
    """Koduje kolejne klatki do pliku WebM (VP8). Używany jako menedżer kontekstu, na wyjściu domyka plik."""

    def __init__(self, path: Path, bitrate: str) -> None:
        """Uruchamia ffmpeg, który czyta klatki JPEG ze standardowego wejścia. `bitrate` to górna granica, np. `4M`."""
        self._path = path
        source = ["-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FRAMES_PER_SECOND), "-i", "pipe:0"]
        codec = [
            "-c:v",
            "libvpx",
            "-crf",
            "8",
            "-b:v",
            bitrate,
            "-g",
            str(FRAMES_PER_SECOND),
            "-quality",
            "good",
            "-cpu-used",
            "1",
            "-threads",
            "8",
            "-pix_fmt",
            "yuv420p",
        ]
        self._process = subprocess.Popen(
            [str(resolve_ffmpeg()), "-y", "-loglevel", "error", *source, *codec, str(path)], stdin=subprocess.PIPE
        )

    def __enter__(self) -> Self:
        """Zwraca siebie, żeby blok `with` mógł dopisywać klatki."""
        return self

    def add(self, image: QImage) -> None:
        """Dopisuje klatkę. Wszystkie klatki filmu muszą mieć ten sam rozmiar."""
        buffer = QBuffer()
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        image.save(buffer, "JPEG", _JPEG_QUALITY)  # type: ignore[call-overload]  # stuby PySide6 nie znają bufora jako str formatu
        if self._process.stdin is None:
            raise RuntimeError("ffmpeg nie ma otwartego wejścia")
        self._process.stdin.write(bytes(buffer.data().data()))

    def __exit__(
        self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None
    ) -> None:
        """Domyka wejście, czeka na ffmpeg i zgłasza `RuntimeError`, gdy kodowanie się nie udało."""
        if self._process.stdin is not None:
            self._process.stdin.close()
        code = self._process.wait()
        if code != 0 and error is None:
            raise RuntimeError(f"ffmpeg zakończył się kodem {code} przy pliku {self._path}")
