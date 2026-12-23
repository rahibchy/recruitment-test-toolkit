"""One builder per question format, behind one entry point."""
from __future__ import annotations

from .analogy import build_analogy
from .matrix import build_matrix
from .series import build_series
from .setclass import build_setclass

FORMATS = ("series", "matrix", "analogy", "setclass")


def build(fmt: str, seed: int, difficulty: str, key_letter: str, missing: int = 8) -> dict:
    """Build one question record. `missing` is the gap for a matrix, 0 (top left) to 8 (bottom right).
    Raises RuntimeError in the unlikely case that no design passes the checks."""
    if fmt == "matrix":
        return build_matrix(seed, difficulty, key_letter, missing)
    return {"series": build_series, "analogy": build_analogy, "setclass": build_setclass}[fmt](
        seed, difficulty, key_letter)
