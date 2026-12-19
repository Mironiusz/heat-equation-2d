"""Liczy dane do filmów bez nagrywania i porównuje je z danymi policzonymi przed zmianą kodu.

    venv/bin/python plans/deczatyzacja-kodu/attachments/filmy_json.py zapisz output/filmy
    venv/bin/python plans/deczatyzacja-kodu/attachments/filmy_json.py porownaj output/filmy

Nie potrzebuje ffmpega ani ekranu: zapis filmu i zrzuty okna są podmienione na puste. Liczby liczy prawdziwy kod,
razem z jego kontrolami, a ich komunikaty trafiają do `kontrole.txt`.

Porównanie z plikami w repozytorium nie wystarcza. W filmie `laminat` palnik stoi tam, gdzie trafi piksel okna, więc
wynik zależy od rozmiaru mapy ciepła, czyli od fontów i systemu.
"""

import os
import runpy
import sys
import tempfile
import time
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["OPENBLAS_NUM_THREADS"] = "8"
os.environ["QT_SCALE_FACTOR"] = "2"

from PySide6.QtWidgets import QApplication

PRESENTATION = Path(__file__).resolve().parents[3] / "prezentacja"


class NoFilm:
    def __init__(self, path: Path, bitrate: str) -> None:
        pass

    def __enter__(self) -> "NoFilm":
        return self

    def add(self, image: object) -> None:
        pass

    def __exit__(self, *_: object) -> None:
        pass


def load_renderers() -> dict:
    sys.path.insert(0, str(PRESENTATION / "filmy"))
    renderers = runpy.run_path(str(PRESENTATION / "filmy" / "__main__.py"), run_name="filmy")["RENDERERS"]
    for module in list(sys.modules.values()):
        if not str(getattr(module, "__file__", "")).startswith(str(PRESENTATION)):
            continue
        if hasattr(module, "FilmWriter"):
            module.FilmWriter = NoFilm
        if hasattr(module, "compose_panels"):
            module.compose_panels = lambda *_: None
        if hasattr(module, "ApplicationRecorder"):
            module.ApplicationRecorder.grab = lambda _self: None
    return renderers


def record(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    messages = []
    for name, render in load_renderers().items():
        started = time.perf_counter()
        try:
            render(directory)
            messages.append(f"{name}: ok")
        except ValueError as error:
            messages.append(f"{name}: {error}")
        print(f"{messages[-1]} ({time.perf_counter() - started:.0f} s)", flush=True)
    (directory / "kontrole.txt").write_text("\n".join(messages) + "\n", encoding="utf-8")


def compare(reference: Path, current: Path) -> int:
    recorded, computed = ({path.name: path.read_bytes() for path in directory.iterdir()} for directory in (reference, current))
    names = sorted(recorded.keys() | computed.keys())
    different = [name for name in names if recorded.get(name) != computed.get(name)]
    for name in different:
        print(f"RÓŻNICA: {name}")
    if not different:
        print(f"Bez różnic. Porównane pliki: {', '.join(names)}")
    return 1 if different else 0


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in ("zapisz", "porownaj"):
        print(__doc__)
        return 2
    _app = QApplication(sys.argv[:1])
    mode, directory = sys.argv[1], Path(sys.argv[2]).resolve()
    if mode == "zapisz":
        record(directory)
        return 0
    if not directory.is_dir():
        print(f"Nie ma katalogu {directory}. Najpierw nagraj go poleceniem zapisz.")
        return 2
    with tempfile.TemporaryDirectory() as current:
        record(Path(current))
        return compare(directory, Path(current))


if __name__ == "__main__":
    raise SystemExit(main())
