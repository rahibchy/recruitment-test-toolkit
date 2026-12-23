"""The question papers and answer keys as PDF."""

from __future__ import annotations

import io
from dataclasses import dataclass

from reportlab.pdfgen.canvas import Canvas

from .fitting import Order, Paper, Plan, flat
from .layout import Page, number_range
from .questions import AssemblerError, Question, plain
from .spec import TestSpec
from .typeset import BLACK, CM, GREY, INK, RULE, TINT, WHITE, Pen, Text, picture

LOGO_BOX = (7.9 * CM, 2.0 * CM)
SMALL_LOGO_BOX = (3.2 * CM, 0.62 * CM)
CANDIDATE_LABEL = 4.6 * CM
KEY_ROWS = 40  # most answers in one column of the key
KEY_ANSWER_X, KEY_ID_X = 32.0, 56.0  # where they start in a column of the key


@dataclass
class SetContent:
    """One finished set: what both the PDF and the Word files are made from."""

    label: str  # "" when the test has a single set
    order: Order
    questions: dict[str, Question]  # with this set's option order and keys
    plan: Plan
    paper: Paper

    @property
    def ids(self) -> list[str]:
        return flat(self.order)

    def section_ranges(self, spec: TestSpec) -> list[tuple[str, int, int]]:
        """Each section's name and its first and last question numbers, in this set's order."""
        ranges, first = [], 1
        for section, blocks in self.order:
            last = first - 1 + sum(len(ids) for _, ids in blocks)
            ranges.append((spec.sections[section].name, first, last))
            first = last + 1
        return ranges


def marks(value: float) -> str:
    return f"{value:g} mark{'' if value == 1 else 's'}"


def marking_sentence(spec: TestSpec) -> str | None:
    if spec.marking is None:
        return None
    wrong = spec.marking.wrong
    penalty = f"Each wrong answer loses {marks(wrong)}. Blank answers score 0." if wrong else "No marks are lost for wrong answers."
    return f"Each correct answer scores {marks(spec.marking.correct)}. {penalty}"


def all_instructions(spec: TestSpec) -> list[str]:
    """The numbered list on the cover: the facts of the test, then the specification's own
    instructions."""
    total, sections = spec.total_questions, len(spec.sections)
    lines = [
        f"This test has {total} question{'' if total == 1 else 's'} in {sections} section{'' if sections == 1 else 's'}. "
        f"You have {minutes(spec)} to complete it."
    ]
    if sentence := marking_sentence(spec):
        lines.append(sentence)
    if spec.sets > 1:
        lines.append("Check that every page of your paper shows the same set letter as this page.")
    return lines + spec.instructions


def minutes(spec: TestSpec) -> str:
    return f"{spec.duration_minutes} minute{'' if spec.duration_minutes == 1 else 's'}"


def info_cells(spec: TestSpec, label: str) -> list[tuple[str, str]]:
    cells = [("Set", label)] if label else []
    cells += [("Duration", minutes(spec)), ("Questions", str(spec.total_questions))]
    if spec.marking:
        cells.append(("Total marks", f"{spec.marking.correct * spec.total_questions:g}"))
    return cells


BANNER = "Do not turn this page until you are told to begin"


class _Document:
    def __init__(self, page: Page, title: str):
        self.page, self.out = page, io.BytesIO()
        self.canvas = Canvas(self.out, pagesize=(page.width, page.height), invariant=1, pageCompression=1)
        self.canvas.setTitle(title)
        self.canvas.setAuthor("")
        self.canvas.setSubject("")
        self.canvas.setCreator("")
        self.pen = Pen(self.canvas, page.height)

    def finish(self) -> bytes:
        self.canvas.save()
        return self.out.getvalue()


def _tag(pen: Pen, right: float, y: float, text: str) -> None:
    label = Text(text, 12 * CM, size=9.5, leading=12, font="Sans-Bold", colour=WHITE, caps=True, tracking=1.3)
    width = label.natural_width + 11
    pen.box(right - width, y, width, 16, fill=BLACK)
    label.draw(pen, right - width + 6, y + 2)


def _header_footer(pen: Pen, page: Page, spec: TestSpec, tag: str, foot_left: str, number: int, total: int) -> None:
    left, right = page.left, page.width - page.left
    rule = 1.85 * CM
    if spec.logo:
        w, h = picture(spec.logo).fit(*SMALL_LOGO_BOX)
        pen.image(picture(spec.logo), left, rule - 5 - h, w, h)
    else:
        name = Text(spec.organisation or spec.title, page.text_width * 0.7, size=9.5, leading=12, font="Sans-Bold")
        _one_line(name).draw(pen, left, rule - 18)
    if tag:
        _tag(pen, right, rule - 21, tag)
    pen.rule(left, rule, right)
    foot = page.height - 1.35 * CM
    pen.rule(left, foot, right, colour=RULE, weight=0.5)
    _one_line(Text(foot_left, page.text_width * 0.75, size=8, leading=10, font="Sans", colour=GREY)).draw(pen, left, foot + 5)
    Text(f"Page {number} of {total}", page.text_width, size=8, leading=10, font="Sans", colour=GREY, align="right").draw(pen, left, foot + 5)


def _one_line(text: Text) -> Text:
    """The first line only, for places with room for no more."""
    text.lines, text.line_widths = text.lines[:1], text.line_widths[:1]
    return text


def question_paper(spec: TestSpec, content: SetContent, reference: str) -> bytes:
    paper, plan = content.paper, content.plan
    page = paper.page
    document = _Document(page, spec.title)
    pen = document.pen
    _cover(pen, page, spec, content, reference)
    column_line = page.left + page.text_width / 2
    for number in range(1, plan.pages + 1):
        document.canvas.showPage()
        foot_left = spec.title if spec.logo or spec.organisation else ""
        _header_footer(pen, page, spec, f"Set {content.label}" if content.label else "", foot_left, number + 1, plan.pages + 1)
        for p, x, y, box in plan.boxes:
            if p == number:
                box.draw(pen, page.left + x, page.top + y)
        for p, top, bottom in plan.columns:
            if p == number:
                pen.rule(column_line, page.top + top, column_line, y2=page.top + bottom, colour=RULE, weight=0.5)
        for n, (p, x, y, i) in enumerate(plan.questions, start=1):
            if p == number:
                paper.boxes[i].draw(pen, page.left + x, page.top + y, n)
    return document.finish()


# --- Cover ------------------------------------------------------------------------------------


def _heading(pen: Pen, page: Page, y: float, text: str) -> float:
    Text(text, page.text_width, size=9, leading=12, font="Sans-Bold", caps=True, tracking=1.8).draw(pen, page.left, y)
    pen.rule(page.left, y + 15, page.left + page.text_width)
    return y + 15


def _cover(pen: Pen, page: Page, spec: TestSpec, content: SetContent, reference: str) -> None:
    left, width = page.left, page.text_width
    banner_top = page.height - 2.9 * CM

    # With a long list of instructions or sections, the spacing closes up before giving in.
    for tight in (1.0, 0.75, 0.5):
        if _cover_body(None, page, spec, content, tight) <= banner_top - 10:
            break
    else:
        over = (_cover_body(None, page, spec, content, 0.5) - banner_top + 10) / CM
        raise AssemblerError(f"The cover page is {over:.1f} cm too full. Use fewer or shorter instructions, candidate details or sections.", "instructions")
    _cover_body(pen, page, spec, content, tight)

    pen.box(left, banner_top, width, 24, fill=BLACK)
    Text(BANNER, width, size=10, leading=14, font="Sans-Bold", colour=WHITE, caps=True, tracking=1.3, align="center").draw(pen, left, banner_top + 5)
    Text(f"Reference {reference}", width, size=8, leading=10, font="Sans", colour=GREY).draw(pen, left, page.height - 1.35 * CM + 5)


class _NoPen:
    """Takes the place of a pen when only the height is wanted."""

    def __getattr__(self, name):
        return lambda *args, **kwargs: None


def _cover_body(pen: Pen | None, page: Page, spec: TestSpec, content: SetContent, tight: float) -> float:
    """Draws the cover down to the last instruction and returns where it ends."""
    pen = pen or _NoPen()
    left, width = page.left, page.text_width
    y = 2.0 * CM

    if spec.logo:
        w, h = picture(spec.logo).fit(*LOGO_BOX)
        pen.image(picture(spec.logo), left, y, w, h)
        y += h + 22 * tight
    if spec.organisation:
        name = Text(spec.organisation, width, size=11, leading=14, font="Sans-Bold", colour=GREY)
        name.draw(pen, left, y)
        y += name.height + 4
    title = Text(spec.title, width, size=24, leading=28, font="Sans-Bold")
    title.draw(pen, left, y)
    y += title.height + 16 * tight

    cells = info_cells(spec, content.label)
    cell_width, cell_height = width / len(cells), 45
    for n, (name, value) in enumerate(cells):
        x = left + n * cell_width
        black = name == "Set"
        if black:
            pen.box(x, y, cell_width, cell_height, fill=BLACK)
        elif n:
            pen.rule(x, y, x, y2=y + cell_height, weight=1.5)
        Text(name, cell_width, size=8, leading=10, font="Sans-Bold", colour=WHITE if black else GREY, caps=True, tracking=1.3).draw(pen, x + 9, y + 7)
        Text(value, cell_width, size=20 if black else 14, leading=20, font="Sans-Bold", colour=WHITE if black else INK).draw(pen, x + 9, y + 20)
    pen.box(left, y, width, cell_height, stroke=BLACK, weight=1.5)
    y += cell_height + 22 * tight

    if spec.candidate_fields:
        y = _heading(pen, page, y, "Candidate details") + 8
        top = y
        for name in spec.candidate_fields:
            label = Text(name, CANDIDATE_LABEL - 16, size=10, leading=12, font="Sans-Bold")
            height = max((1.13 if tight == 1 else 0.95) * CM, label.height + 10)
            pen.box(left, y, CANDIDATE_LABEL, height, fill=TINT)
            label.draw(pen, left + 8, y + (height - label.height) / 2)
            if y > top:
                pen.rule(left, y, left + width, weight=1)
            y += height
        pen.rule(left + CANDIDATE_LABEL, top, left + CANDIDATE_LABEL, y2=y, weight=1)
        pen.box(left, top, width, y - top, stroke=BLACK, weight=1)
        y += 22 * tight

    y = _heading(pen, page, y, "In this paper") + 3
    narrow = 2.6 * CM
    columns = (left, left + width - 2 * narrow, left + width - narrow)

    def cell(x: float, text: str, **style) -> None:
        Text(text, narrow, **style, align="right").draw(pen, x, y + 3)

    small = dict(size=8, leading=12, font="Sans-Bold", colour=GREY, caps=True, tracking=1)
    Text("Section", width, **small).draw(pen, columns[0], y + 3)
    cell(columns[1], "Questions", **small)
    cell(columns[2], "Number", **small)
    y += 17
    for name, first, last in content.section_ranges(spec):
        pen.rule(left, y, left + width, colour=RULE, weight=0.5)
        text = Text(name, columns[1] - left, size=10.5, leading=14)
        text.draw(pen, left, y + 3)
        cell(columns[1], number_range(first, last), size=10, leading=14, font="Sans")
        cell(columns[2], str(last - first + 1), size=10, leading=14, font="Sans")
        y += text.height + 6
    pen.rule(left, y, left + width, colour=RULE, weight=0.5)
    y += 22 * tight

    y = _heading(pen, page, y, "Instructions") + 8
    for n, line in enumerate(all_instructions(spec), start=1):
        Text(f"{n}.", 20, size=9.5, leading=13.6, font="Sans-Bold").draw(pen, left, y)
        text = Text(line, width - 0.7 * CM, size=10.3, leading=13.6)
        text.draw(pen, left + 0.7 * CM, y)
        y += text.height + 5 * tight
    return y


# --- Answer key -------------------------------------------------------------------------------


def key_layout(count: int, width: float) -> tuple[int, int, float, float, bool]:
    """The key grid: how many columns, how many rows, how wide a column and the gap after it
    are, and whether there is room for the question IDs."""
    columns = max(3, -(-count // KEY_ROWS))
    rows = max(-(-count // columns), min(count, 10))
    gap = (0.8 if columns == 3 else 0.5) * CM
    column = (width - gap * (columns - 1)) / columns
    return columns, rows, column, gap, column - KEY_ID_X >= 50


def key_facts(spec: TestSpec, content: SetContent, reference: str) -> list[str]:
    ranges = "; ".join(f"{name} {number_range(first, last)}" for name, first, last in content.section_ranges(spec))
    lines = [f"{spec.total_questions} question{'' if spec.total_questions == 1 else 's'}. {ranges}."]
    if sentence := marking_sentence(spec):
        lines.append(sentence)
    lines.append(f"Reference {reference}, as printed on the cover of the paper this key belongs to.")
    return lines


def explanation_runs(q: Question) -> list[list[dict]]:
    """The paragraphs of an explanation: why the key is right, then why each other option is not."""
    paragraphs = [[{"text": q["explanation"]}]] if q["explanation"] else []
    for label, reason in sorted(q["wrong_reasons"].items()):
        paragraphs.append([{"text": f"({label})\u00a0", "bold": True}, {"text": reason}])
    return paragraphs


def key_text(q: Question) -> list[dict]:
    """The key as "(B) 12%", or just "(B)" when the options are in a figure."""
    option = next(o for o in q["options"] if o["label"] == q["key"])
    return [{"text": f"({q['key']})"}, *([{"text": "\u00a0"}, *option["runs"]] if plain(option["runs"]) else [])]


def answer_key(spec: TestSpec, content: SetContent, reference: str) -> bytes:
    document = _KeyPages(spec, content)
    document.grid(reference)
    if spec.explanations:
        document.explanations()
    return document.finish()


class _KeyPages:
    """Collects drawing steps page by page, so "Page X of Y" is known before drawing."""

    def __init__(self, spec: TestSpec, content: SetContent):
        self.spec, self.content = spec, content
        self.page = Page.of(spec.paper_size)
        self.pages: list[list] = [[]]
        self.y = self.page.top

    def add(self, part, x: float, y: float) -> None:
        self.pages[-1].append((part, x, y))

    def new_page(self) -> None:
        self.pages.append([])
        self.y = self.page.top

    def grid(self, reference: str) -> None:
        page, content = self.page, self.content
        title = Text(self.spec.title, page.text_width, size=18, leading=22, font="Sans-Bold")
        self.add(title, page.left, self.y)
        self.y += title.height + 4
        for line in key_facts(self.spec, content, reference):
            text = Text(line, page.text_width, size=10, leading=13)
            self.add(text, page.left, self.y)
            self.y += text.height + 2
        self.y += 12

        ids = content.ids
        columns, rows, width, gap, with_ids = key_layout(len(ids), page.text_width)
        room = page.height - page.bottom - self.y - 18
        height = min(17.0, room / rows)
        for c in range(columns):
            part = list(enumerate(ids, start=1))[c * rows : (c + 1) * rows]
            if part:
                entries = [(str(n), content.questions[i]["key"], i) for n, i in part]
                self.add(_KeyColumn(entries, width, height, with_ids), page.left + c * (width + gap), self.y)

    def explanations(self) -> None:
        page = self.page
        entries = [(n, self.content.questions[i]) for n, i in enumerate(self.content.ids, start=1)]
        entries = [(n, q, paragraphs) for n, q in entries if (paragraphs := explanation_runs(q))]
        if not entries:
            return
        self.new_page()
        title = Text("Explanations", page.text_width, size=14, leading=18, font="Sans-Bold")
        self.add(title, page.left, self.y)
        self.y += title.height + 8
        foot = page.height - page.bottom
        width = page.text_width - 1.0 * CM
        for n, q, paragraphs in entries:
            bold_key = [{**r, "bold": True} for r in key_text(q)]
            parts = [Text(runs, width, size=9.8, leading=12.8) for runs in [bold_key, *paragraphs]]
            height = sum(p.height + 2 for p in parts)
            if self.y + min(height, page.body_height) > foot and self.y > page.top:
                self.new_page()
            self.add(Text(f"{n}.", 1.0 * CM, size=9.5, leading=12.8, font="Sans-Bold"), page.left, self.y)
            for part in parts:
                for piece in _pieces(part, page.body_height):
                    if self.y + piece.height > foot + 0.01:
                        self.new_page()
                    self.add(piece, page.left + 1.0 * CM, self.y)
                    self.y += piece.height
                self.y += 2
            self.y += 7

    def finish(self) -> bytes:
        document = _Document(self.page, f"{self.spec.title}: answer key")
        tag = f"Answer key · Set {self.content.label}" if self.content.label else "Answer key"
        for number, parts in enumerate(self.pages, start=1):
            if number > 1:
                document.canvas.showPage()
            _header_footer(document.pen, self.page, self.spec, tag, "Confidential. Keep apart from the question papers.", number, len(self.pages))
            for part, x, y in parts:
                part.draw(document.pen, x, y)
        return document.finish()


def _pieces(text: Text, room: float) -> list[Text]:
    """A text in page-sized pieces, for the rare explanation longer than a page."""
    if text.height <= room:
        return [text]
    per_page = int(room // text.leading)
    pieces = []
    for start in range(0, len(text.lines), per_page):
        piece = object.__new__(Text)
        piece.__dict__.update(text.__dict__)
        piece.lines, piece.line_widths = text.lines[start : start + per_page], text.line_widths[start : start + per_page]
        piece.height = piece.leading * len(piece.lines)
        pieces.append(piece)
    return pieces


class _KeyColumn:
    def __init__(self, entries: list[tuple[str, str, str]], width: float, row: float, with_ids: bool):
        self.entries, self.width, self.row, self.with_ids = entries, width, row, with_ids

    def draw(self, pen: Pen, x: float, y: float) -> None:
        head = dict(size=7.5, leading=12, font="Sans-Bold", colour=GREY, caps=True, tracking=0.8)
        number_w = 22
        Text("No.", number_w, **head, align="right").draw(pen, x, y)
        Text("Key", 30, **head).draw(pen, x + KEY_ANSWER_X, y)
        if self.with_ids:
            Text("Question ID", 80, **head).draw(pen, x + KEY_ID_X, y)
        y += 15
        pen.rule(x, y, x + self.width)
        for number, key, i in self.entries:
            top = y + (self.row - 13) / 2
            Text(number, number_w, size=9.5, leading=13, font="Sans", align="right").draw(pen, x, top)
            Text(key, 30, size=11, leading=13, font="Sans-Bold").draw(pen, x + KEY_ANSWER_X, top)
            if self.with_ids:
                _one_line(Text(i, self.width - KEY_ID_X, size=7.5, leading=13, font="Sans", colour=GREY)).draw(pen, x + KEY_ID_X, top)
            y += self.row
            pen.rule(x, y, x + self.width, colour=RULE, weight=0.5)
