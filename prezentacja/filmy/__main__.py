"""Renderuje filmy prezentacji do `prezentacja/src/filmy`.

Użycie: `python prezentacja/filmy [nazwa ...]` albo `make films FILMS="nazwa ..."`, bez nazw powstają wszystkie.
Nowy film to funkcja przyjmująca katalog wyjściowy i wpis w `RENDERERS`.
"""

import sys
import time
from pathlib import Path

from filmy_przyklady import render_application_example, render_solver_example
from PySide6.QtWidgets import QApplication

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "src" / "filmy"

RENDERERS = {
    "przyklad-solver": render_solver_example,
    "przyklad-aplikacja": render_application_example,
}


def main() -> int:
    """Renderuje filmy podane w argumentach i zwraca kod wyjścia: 1 przy nieznanej nazwie."""
    names = sys.argv[1:] or list(RENDERERS)
    unknown = [name for name in names if name not in RENDERERS]
    if unknown:
        print(f"Nieznane filmy: {', '.join(unknown)}. Do wyboru: {', '.join(RENDERERS)}", file=sys.stderr)
        return 1
    _app = QApplication(sys.argv[:1])
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name in names:
        started = time.perf_counter()
        RENDERERS[name](OUTPUT_DIR)
        print(f"{name}: gotowe w {time.perf_counter() - started:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
