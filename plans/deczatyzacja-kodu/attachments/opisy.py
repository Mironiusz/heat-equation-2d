"""Udział opisów w kodzie i lista opisów dłuższych niż trzy linie (kryterium 10, wymaganie 14).

venv/bin/python plans/deczatyzacja-kodu/attachments/opisy.py
"""

import ast
import io
import tokenize
from pathlib import Path

MAX_LINES = 3


def descriptions(source: str) -> list[tuple[int, int]]:
    """Pary (linia, długość): napisy stojące jako osobna instrukcja i bloki komentarzy `#` w osobnych liniach."""
    found = []
    for node in ast.walk(ast.parse(source)):
        body = getattr(node, "body", None)
        for child in body if isinstance(body, list) else []:
            if isinstance(child, ast.Expr) and isinstance(child.value, ast.Constant) and isinstance(child.value.value, str):
                found.append((child.lineno, (child.end_lineno or child.lineno) - child.lineno + 1))
    lines = source.splitlines()
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    comments = [t.start[0] for t in tokens if t.type == tokenize.COMMENT and lines[t.start[0] - 1].lstrip().startswith("#")]
    blocks: list[list[int]] = []
    for number in comments:
        if blocks and number == blocks[-1][-1] + 1:
            blocks[-1].append(number)
        else:
            blocks.append([number])
    found += [(block[0], len(block)) for block in blocks]
    return sorted(found)


def main() -> None:
    for root in ("heat2d", "tests", "tools", "prezentacja/filmy"):
        total = described = 0
        long = []
        for path in sorted(Path(root).rglob("*.py")):
            source = path.read_text(encoding="utf-8")
            items = descriptions(source)
            total += len(source.splitlines())
            described += sum(length for _, length in items)
            long += [f"  {path}:{line} {length} linii" for line, length in items if length > MAX_LINES]
        print(f"{root}: opisy {described} z {total} linii ({described / total:.1%}), dłuższych niż {MAX_LINES} linie: {len(long)}")
        print("\n".join(long))


if __name__ == "__main__":
    main()
