"""The parts of a question page, measured and ready to draw: section bars, directions, questions
and the end mark. Everything here has an exact height, which is what the page fitting works with."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from .questions import Question, plain
from .typeset import BLACK, CM, RULE, TINT, WHITE, Pen, Text, picture, text_width

PAGE_SIZES = {"A4": (21.0 * CM, 29.7 * CM), "Letter": (21.59 * CM, 27.94 * CM)}

BODY, BODY_LEADING = 10.3, 13.6
INDENT = 1.0 * CM  # question numbers hang in this margin
CONDITION_INDENT = 0.6 * CM
OPTION_HANG = 0.8 * CM
OPTION_GAP = 0.35 * CM  # least space between options that share a line
STEM_GAP, OPTION_LEAD = 4.0, 3.0  # after a stem block; above the options
QUESTION_GAP = 12.0  # between questions
COLUMN_GAP = 0.9 * CM
WIDEST_IN_COLUMN = 3.2  # a figure wider than this times its height needs the full page width
MAX_FIGURE_HEIGHT = 11 * CM


@dataclass
class Page:
    """Paper size and the area questions are printed in."""

    width: float
    height: float
    left: float = 1.9 * CM
    top: float = 2.35 * CM
    bottom: float = 1.9 * CM

    @classmethod
    def of(cls, paper_size: str) -> Page:
        return cls(*PAGE_SIZES[paper_size])

    @property
    def text_width(self) -> float:
        return self.width - 2 * self.left

    @property
    def column_width(self) -> float:
        return (self.text_width - COLUMN_GAP) / 2

    @property
    def body_height(self) -> float:
        return self.height - self.top - self.bottom


@dataclass
class Box:
    """Something of a known height, with the space it wants above and below."""

    height: float
    before: float
    after: float
    draw: Callable[[Pen, float, float], None]


def number_range(first: int, last: int) -> str:
    return str(first) if first == last else f"{first}–{last}"


def section_bar(name: str, first: int, last: int, width: float) -> Box:
    count = Text(f"{'Question' if first == last else 'Questions'} {number_range(first, last)}", 5 * CM, size=8.5, leading=13,
                 font="Sans-Bold", colour=WHITE, caps=True, tracking=1, align="right")  # fmt: skip
    title = Text(name, width - count.natural_width - 1.2 * CM, size=10.5, leading=13, font="Sans-Bold", colour=WHITE, caps=True, tracking=1)
    height = title.height + 7

    def draw(pen: Pen, x: float, y: float) -> None:
        pen.box(x, y, width, height, fill=BLACK)
        title.draw(pen, x + 6, y + 3.5)
        count.draw(pen, x + width - 6 - count.width, y + 3.5)

    return Box(height, 16, 9, draw)


def lead_in(first: int, last: int) -> str:
    if first == last:
        return f"Directions for question {first}:"
    return f"Directions for questions {first} {'and' if last == first + 1 else 'to'} {last}:"


def directions(text: str, first: int, last: int, width: float) -> Box:
    runs = [{"text": lead_in(first, last) + " ", "font": "Sans-Bold", "size": 9.5}, {"text": text}]
    body = Text(runs, width - 22, size=9.6, leading=13)
    height = body.height + 10

    def draw(pen: Pen, x: float, y: float) -> None:
        pen.box(x, y, width, height, fill=TINT)
        pen.box(x, y, 3, height, fill=BLACK)
        body.draw(pen, x + 12, y + 5)

    return Box(height, 6, 10, draw)


def end_of_test(width: float) -> Box:
    text = Text("End of test", width, size=9, leading=12, font="Sans-Bold", caps=True, tracking=3, align="center")
    rule = 6.3 * CM

    def draw(pen: Pen, x: float, y: float) -> None:
        left = x + (width - rule) / 2
        pen.rule(left, y, left + rule)
        text.draw(pen, x, y + 6)
        pen.rule(left, y + 24, left + rule)

    return Box(24, 16, 0, draw)


# --- Questions --------------------------------------------------------------------------------


def option_rows(q: Question, width: float) -> tuple[int, float]:
    """How many options go on a line (all of them, two, or one, by the widest option) and the
    distance from one to the next."""
    widest = max(text_width([{"text": f"({o['label']})\u00a0"}, *o["runs"]], BODY) for o in q["options"])
    if any("\n" in plain(o["runs"]) for o in q["options"]):
        return 1, width
    count = len(q["options"])
    # Two or three options keep the spacing of a four-option line, so they stay together.
    for per_row, step in ((count, width / max(count, 4)), (2, width / 2)):
        if widest + OPTION_GAP <= step:
            return per_row, step
    return 1, width


def in_columns(q: Question) -> bool:
    """Whether a question reads well at half the page width: its options are in its figure and
    the figure isn't too wide."""
    figures = [picture(q["images"][b["name"]]) for b in q["stem"] if b["type"] == "image"]
    return q["options_layout"] == "image" and bool(figures) and all(f.width <= WIDEST_IN_COLUMN * f.height for f in figures)


def figure_size(q: Question, name: str, width: float, columns: bool) -> tuple[float, float]:
    """A figure's printed size. In a column it fills the column. At full width a figure that
    holds the options is set large; any other picture prints at 150 pixels to the inch, within
    the width of the text."""
    figure = picture(q["images"][name])
    if columns:
        return figure.fit(width, MAX_FIGURE_HEIGHT)
    if q["options_layout"] == "image":
        return figure.fit(min(width, 15 * CM), MAX_FIGURE_HEIGHT)
    return figure.fit(min(width, figure.width * 72 / 150), MAX_FIGURE_HEIGHT)


class QuestionBox:
    """One question, measured at the width it will be printed at. Never split."""

    def __init__(self, q: Question, width: float, *, columns: bool = False):
        self.id = q["id"]
        self.parts: list[tuple[float, float, object]] = []  # x, y, something with draw(pen, x, y)
        self.y = 0.0
        text_w = width - INDENT
        for n, block in enumerate(q["stem"]):
            kind = block["type"]
            if n:
                self.y += STEM_GAP
            if kind == "paragraph":
                indent = CONDITION_INDENT if block.get("indent") else 0
                self._add(INDENT + indent, Text(block["runs"], text_w - indent, size=BODY, leading=BODY_LEADING))
            elif kind == "bullets":
                for k, item in enumerate(block["items"]):
                    if k:
                        self.y += 2
                    self._put(INDENT + 0.35 * CM, Text("•", 10, size=BODY, leading=BODY_LEADING))
                    self._add(INDENT + 0.8 * CM, Text(item, text_w - 0.8 * CM, size=BODY, leading=BODY_LEADING))
            elif kind == "table":
                self.y += 2
                self._add(INDENT, Table(block["rows"], block.get("header_rows", 0), text_w))
                self.y += 3
            else:
                left = 0 if columns and n else INDENT
                w, h = figure_size(q, block["name"], width - left, columns)
                self.y += 2
                self._add(left, _Figure(picture(q["images"][block["name"]]), w, h))
                self.y += 2
        if q["options_layout"] == "list":
            self._options(q, text_w)
        self.height = self.y

    def _put(self, x: float, part) -> None:
        self.parts.append((x, self.y, part))

    def _add(self, x: float, part) -> None:
        self._put(x, part)
        self.y += part.height

    def _options(self, q: Question, width: float) -> None:
        self.y += STEM_GAP + OPTION_LEAD
        per_row, step = option_rows(q, width)
        for start in range(0, len(q["options"]), per_row):
            row = q["options"][start : start + per_row]
            if start:
                self.y += 2
            for k, option in enumerate(row):
                label = {"text": f"({option['label']})"}
                if per_row == 1:
                    self._put(INDENT, Text([label], OPTION_HANG, size=BODY, leading=BODY_LEADING))
                    text = Text(option["runs"], width - OPTION_HANG, size=BODY, leading=BODY_LEADING)
                    self._put(INDENT + OPTION_HANG, text)
                else:
                    text = Text([{"text": label["text"] + "\u00a0"}, *option["runs"]], step, size=BODY, leading=BODY_LEADING)
                    self._put(INDENT + k * step, text)
            self.y += text.height

    def draw(self, pen: Pen, x: float, y: float, number: int) -> None:
        Text(f"{number}.", INDENT, size=10, leading=BODY_LEADING, font="Sans-Bold").draw(pen, x, y)
        for dx, dy, part in self.parts:
            part.draw(pen, x + dx, y + dy)


class _Figure:
    def __init__(self, figure, width: float, height: float):
        self.figure, self.width, self.height = figure, width, height

    def draw(self, pen: Pen, x: float, y: float) -> None:
        pen.image(self.figure, x, y, self.width, self.height)


_NUMBER = re.compile(r"[^\w]{0,3}[A-Z]{0,3}[^\w]{0,2}\d[\d,. /:]*[^\w]{0,2}[a-z%°]{0,3}[²³]?$")


def table_shape(rows: list[list[str]], header_rows: int, width: float) -> tuple[list[float], list[str]]:
    """Column widths and alignments for a table no wider than `width`: columns as wide as their
    text needs, with columns of numbers set to the right."""
    pad = 0.45 * CM
    columns = list(zip(*rows))
    natural = [
        max(text_width(cell, 9 if r < header_rows else 10, "Sans-Bold" if r < header_rows else "Serif") for r, cell in enumerate(column)) + 2 * pad
        for column in columns
    ]
    total = sum(natural)
    target = min(width, max(total, 0.62 * width))
    if total > width:  # shrink the wide columns, leaving the narrow ones alone
        share = width / len(natural)
        spare = sum(share - n for n in natural if n < share)
        over = sum(n - share for n in natural if n > share)
        widths = [n if n <= share else share + (n - share) * spare / over for n in natural]
    else:
        widths = [n + (target - total) / len(natural) for n in natural]
    aligns = ["right" if k and all(_NUMBER.match(c.strip()) or not c.strip() or c.strip() in "-–—" for c in column[header_rows:]) else "left"
              for k, column in enumerate(columns)]  # fmt: skip
    return widths, aligns


class Table:
    """A data table with horizontal rules only."""

    PAD, ROW_PAD = 0.2 * CM, 2.2

    def __init__(self, rows: list[list[str]], header_rows: int, width: float):
        self.widths, aligns = table_shape(rows, header_rows, width)
        self.width, self.header_rows = sum(self.widths), header_rows
        self.rows = []
        for r, row in enumerate(rows):
            header = r < header_rows
            cells = [
                Text(cell, w - 2 * self.PAD, size=9 if header else 10, leading=12.5, font="Sans-Bold" if header else "Serif", align=a)
                for cell, w, a in zip(row, self.widths, aligns)
            ]
            self.rows.append((cells, max(c.height for c in cells) + 2 * self.ROW_PAD))
        self.height = sum(h for _, h in self.rows)

    def draw(self, pen: Pen, x: float, y: float) -> None:
        pen.rule(x, y, x + self.width, weight=1)
        for r, (cells, height) in enumerate(self.rows, start=1):
            left = x
            for cell, width in zip(cells, self.widths):
                cell.draw(pen, left + self.PAD, y + self.ROW_PAD)
                left += width
            y += height
            strong = r in (self.header_rows, len(self.rows))
            pen.rule(x, y, x + self.width, colour=BLACK if strong else RULE, weight=0.75 if strong else 0.5)
