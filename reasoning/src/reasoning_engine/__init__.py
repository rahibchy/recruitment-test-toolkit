"""Generates critical reasoning questions and logic puzzles with checked, explained answers."""
from __future__ import annotations

from . import core
from .export import to_csv, to_docx, to_json
from .formats import critical_reasoning, logic_puzzles

__all__ = ["FORMATS", "catalogue", "generate", "to_docx", "to_csv", "to_json"]
__version__ = "1.0.0"
SOURCE = "reasoning-engine"

FORMATS = {f.id: f for f in (
    core.Format("critical-reasoning", "Critical reasoning", "CRI", critical_reasoning.TEMPLATES),
    core.Format("logic-puzzles", "Logic puzzles", "PUZ", logic_puzzles.TEMPLATES),
)}


def catalogue(format: str | None = None) -> list[dict]:
    """One entry per template: type, template, topic, difficulty and description."""
    chosen = FORMATS.values() if format is None else [_format(format)]
    return [row for form in chosen for row in core.catalogue(form)]


def generate(counts, *, format: str, topics=None, seed=None, exclude=(), on_progress=None) -> list[dict]:
    """Make a list of different questions, Easy first, then Medium, then Hard.

    counts       how many of each difficulty, e.g. {"Easy": 6, "Medium": 10, "Hard": 4}
    format       the type of question, a key of FORMATS, e.g. "critical-reasoning"
    topics       use only these topics (names as in catalogue()); None means all of them
    seed         the same seed and arguments give the same questions; None picks one at random
    exclude      IDs that must not come back
    on_progress  called as on_progress(done, total) after each question

    Raises ValueError when the request cannot be met.
    """
    return core.generate(_format(format), SOURCE, counts, topics=topics, seed=seed, exclude=exclude, on_progress=on_progress)


def _format(name: str) -> core.Format:
    if name not in FORMATS:
        raise ValueError(f"Unknown format: {name}. The formats are: {', '.join(FORMATS)}.")
    return FORMATS[name]
