"""Renderuje filmy prezentacji do `prezentacja/src/filmy`.

`python prezentacja/filmy [nazwa ...]` albo `make films FILMS="nazwa ..."`, bez nazw powstają wszystkie."""

import os
import sys
import time
from pathlib import Path

from PySide6.QtCore import QCoreApplication, Qt
from PySide6.QtWidgets import QApplication

from program import render_application, render_fan, render_laminate, render_writing
from zjawisko import render_balance, render_distance, render_materials, render_spots, render_title

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "src" / "filmy"

# klucz to `id` slajdu
RENDERERS = {
    "tytul": render_title,
    "pytanie": render_spots,
    "odleglosc": render_distance,
    "materialy": render_materials,
    "bilans": render_balance,
    "aplikacja": render_application,
    "wentylator": render_fan,
    "pisanie": render_writing,
    "laminat": render_laminate,
}


def create_application() -> QApplication:
    """Oba ustawienia działają tylko przed startem Qt. Dwukrotne powiększenie daje ostre napisy na zrzutach,
    a wspólny kontekst OpenGL pozwala rysować powierzchnię 3D w kilku oknach po kolei."""
    os.environ["QT_SCALE_FACTOR"] = "2"
    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    return QApplication(sys.argv[:1])


def main() -> int:
    names = sys.argv[1:] or list(RENDERERS)
    unknown = [name for name in names if name not in RENDERERS]
    if unknown:
        print(f"Nieznane filmy: {', '.join(unknown)}. Do wyboru: {', '.join(RENDERERS)}", file=sys.stderr)
        return 1
    _app = create_application()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name in names:
        started = time.perf_counter()
        RENDERERS[name](OUTPUT_DIR)
        print(f"{name}: gotowe w {time.perf_counter() - started:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
