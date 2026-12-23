"""Page layout of a whole question: the question figures, a "?" where the answer goes, and options A-E.

Every function returns (primitives, (width, height)) in cell units, where one figure is 100 x 100.
"""
from __future__ import annotations

from .model import Figure
from .render import VIS, Arrow, Polygon, Primitive, Text, figure_primitives, frame_primitive, translate

CELL = VIS.cell_units
BLACK = VIS.fills["black"]
LETTERS = "ABCDE"

GAP = 20               # between figures in a row
MATRIX_GAP = 8         # between the cells of a grid
ROW_GAP = 44           # between the question figures and the options
LETTER_ROW = 28        # height kept under the options for their letters
LETTER_SIZE = 17
QUESTION_SIZE = 44
PAIR_GAP, PAIRS_GAP = 44, 64                              # analogy: around the arrow, between the pairs
SET_GAP, SET_PAD, SETS_GAP, SET_LABEL_ROW = 10, 12, 36, 28

Drawing = tuple[list[Primitive], tuple[float, float]]


def _question_mark() -> list[Primitive]:
    return [frame_primitive(), Text(CELL / 2, CELL / 2, "?", QUESTION_SIZE, BLACK)]


def _series(stem) -> Drawing:
    cells = [figure_primitives(f) for f in stem] + [_question_mark()]
    prims = [p for i, cell in enumerate(cells) for p in translate(cell, i * (CELL + GAP), 0)]
    return prims, (len(cells) * (CELL + GAP) - GAP, CELL)


def _matrix(stem) -> Drawing:
    pitch = CELL + MATRIX_GAP
    prims = []
    for i, fig in enumerate(stem):
        cell = _question_mark() if fig is None else figure_primitives(fig)
        prims += translate(cell, (i % 3) * pitch, (i // 3) * pitch)
    side = 3 * pitch - MATRIX_GAP
    return prims, (side, side)


def _analogy(stem) -> Drawing:
    pair = 2 * CELL + PAIR_GAP
    cells = [figure_primitives(f) for f in stem] + [_question_mark()]
    prims = []
    for i, cell in enumerate(cells):
        x = (i // 2) * (pair + PAIRS_GAP) + (i % 2) * (CELL + PAIR_GAP)
        prims += translate(cell, x, 0)
        if i % 2 == 0:
            prims.append(Arrow((x + CELL + 10, CELL / 2), (x + CELL + PAIR_GAP - 10, CELL / 2), 8, 8, BLACK, 2))
    return prims, (2 * pair + PAIRS_GAP, CELL)


def _setclass(stem) -> Drawing:
    panel_w = 2 * SET_PAD + 3 * CELL + 2 * SET_GAP
    panel_h = 2 * SET_PAD + 2 * CELL + SET_GAP
    top = SET_LABEL_ROW
    prims: list[Primitive] = []
    for s, name in enumerate(("Set A", "Set B")):
        x = s * (panel_w + SETS_GAP)
        prims.append(Text(x + panel_w / 2, top / 2 - 2, name, 18, BLACK))
        prims.append(Polygon(((x + 1, top), (x + panel_w - 1, top), (x + panel_w - 1, top + panel_h),
                              (x + 1, top + panel_h)), None, BLACK, VIS.inner_width))
        for i, fig in enumerate(stem[s * 6:(s + 1) * 6]):
            prims += translate(figure_primitives(fig), x + SET_PAD + (i % 3) * (CELL + SET_GAP),
                               top + SET_PAD + (i // 3) * (CELL + SET_GAP))
    return prims, (2 * panel_w + SETS_GAP, top + panel_h + 1)


STEMS = {"series": _series, "matrix": _matrix, "analogy": _analogy, "setclass": _setclass}


def stem_drawing(fmt: str, stem: list[Figure | None]) -> Drawing:
    """The question figures only."""
    return STEMS[fmt](stem)


def option_drawing(fig: Figure) -> Drawing:
    """One option without its letter."""
    return figure_primitives(fig), (CELL, CELL)


def question_drawing(fmt: str, stem: list[Figure | None], options: list[Figure]) -> Drawing:
    """The question figures with the five lettered options in a row below."""
    prims, (stem_w, stem_h) = stem_drawing(fmt, stem)
    options_w = len(options) * (CELL + GAP) - GAP
    width = max(stem_w, options_w)
    out = translate(prims, (width - stem_w) / 2, 0)
    x0, y0 = (width - options_w) / 2, stem_h + ROW_GAP
    for i, fig in enumerate(options):
        x = x0 + i * (CELL + GAP)
        out += translate(figure_primitives(fig), x, y0)
        out.append(Text(x + CELL / 2, y0 + CELL + LETTER_ROW / 2 + 3, LETTERS[i], LETTER_SIZE, BLACK))
    return out, (width, y0 + CELL + LETTER_ROW)
