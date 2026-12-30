"""Your own questions: the Excel and CSV import template, the importer, and a small bank to keep
imported questions in."""

from __future__ import annotations

import csv
import datetime
import hashlib
import io
import json
import re
import sqlite3
import zipfile
import zlib
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from importlib.resources import files
from pathlib import Path, PurePosixPath

import openpyxl
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from .questions import DIFFICULTIES, LABELS, AssemblerError, Problem, Question, clean, fingerprint, from_json, plain, question_problems, right_answer, to_json

OPTION_COLUMNS = [f"option {letter}" for letter in LABELS]
COLUMNS = ["type", "topic", "difficulty", "question", *OPTION_COLUMNS, "answer", "explanation", "passage", "image"]
REQUIRED = ["type", "difficulty", "question", "option A", "option B", "answer"]

_EXAMPLES = [
    ["sentence-correction", "Agreement", "Easy", "The list of approved suppliers <u>are kept</u> in the shared folder.", "are kept", "is kept", "have been kept",
     "were kept", "", "", "B", "The subject is “list”, which is singular, so the verb is “is kept”.", "", ""],
    ["reading-comprehension", "Detail", "Medium", "According to the passage, why did the library extend its hours?", "To attract new members", "Because students asked for more evening study time",
     "To make up for a closed branch", "Because staff preferred later shifts", "", "", "B", "The passage says students had asked for more time to study in the evening.",
     "The town library now stays open until nine on weekdays. Students had asked for more time to study in the evening, and a trial in March showed that the reading room was full until closing.", ""],
]  # fmt: skip

_HELP = [
    ("Column", "What to write"),
    ("type", "Needed. A name for this kind of question, e.g. critical-reasoning. Questions of one type can be picked together."),
    ("topic", "Optional. A finer label within the type."),
    ("difficulty", "Needed. Easy, Medium or Hard."),
    ("question", "Needed. The question. Start a new paragraph with a line break inside the cell (Alt+Enter)."),
    ("option A to option F", "At least A and B are needed. Fill them from the left without gaps."),
    ("answer", "Needed. The letter of the one correct option."),
    ("explanation", "Optional. Why the answer is right. Printed in the answer key."),
    ("passage", "Optional. A text printed above the question. Repeat it for each question about the same passage."),
    ("image", "Optional. The file name of a picture, e.g. chart1.png. Supply the picture files with the workbook, or a zip of them."),
    ("Formatting", "Underline, bold and italic set in Excel are kept. In a CSV file, or in Excel if you prefer, write <u>underlined</u>, <b>bold</b> or <i>italic</i>."),
    ("Options in a picture", "If the options are drawn in the picture, write just the letter in each option column: A in option A, B in option B, and so on."),
    ("Example rows", "The two rows on the Questions sheet are examples. Delete them before you import."),
]


# --- The template -----------------------------------------------------------------------------


def blank_template() -> bytes:
    """The import template as an Excel workbook, with two example rows and a sheet of help."""
    return write_workbook(_EXAMPLES)


def write_workbook(rows: list[list[str]]) -> bytes:
    """Rows of text in the template's columns, as an Excel workbook."""
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Questions"
    sheet.append(COLUMNS)
    for row in rows:
        sheet.append([value or None for value in row])
    widths = dict(zip(COLUMNS, [22, 16, 11, 60, *[26] * 6, 9, 50, 60, 18]))
    bold, fill = Font(bold=True), PatternFill("solid", fgColor="E7E7E7")
    for column, name in enumerate(COLUMNS, start=1):
        letter = openpyxl.utils.get_column_letter(column)
        sheet.column_dimensions[letter].width = widths[name]
        sheet.cell(1, column).font, sheet.cell(1, column).fill = bold, fill
        for r in range(2, max(500, len(rows) + 1) + 1):
            # Text format stops Excel turning 1/2 into a date and 50% into 0.5.
            cell = sheet.cell(r, column)
            cell.number_format = "@"
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    sheet.freeze_panes = "A2"
    for name, choices in (("difficulty", DIFFICULTIES), ("answer", LABELS)):
        letter = openpyxl.utils.get_column_letter(COLUMNS.index(name) + 1)
        rule = DataValidation(type="list", formula1=f'"{",".join(choices)}"', allow_blank=True)
        rule.add(f"{letter}2:{letter}5000")
        sheet.add_data_validation(rule)

    help_sheet = book.create_sheet("How to fill this in")
    for row in _HELP:
        help_sheet.append(row)
    help_sheet.column_dimensions["A"].width, help_sheet.column_dimensions["B"].width = 24, 110
    for row in help_sheet.iter_rows():
        row[0].font = bold
        row[1].alignment = Alignment(wrap_text=True, vertical="top")
    help_sheet["B1"].font = bold
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def sample_bank() -> list[Question]:
    """The 24 sample questions that come with the package."""
    return import_bank(sample_bank_file(), "sample_bank.xlsx").questions


def sample_bank_file() -> bytes:
    return files("assembler").joinpath("data", "sample_bank.xlsx").read_bytes()


# --- The importer -----------------------------------------------------------------------------


@dataclass(frozen=True)
class RowProblem:
    row: int  # as numbered in the file; 0 when the problem is with the whole file
    column: str  # "" when it isn't about one column
    message: str

    def __str__(self) -> str:
        return f"Row {self.row}: {self.message}" if self.row else self.message


@dataclass
class ImportResult:
    questions: list[Question]  # from the rows without problems
    problems: list[RowProblem]


def import_bank(file: str | Path | bytes, name: str = "", images: dict[str, bytes] | bytes | None = None) -> ImportResult:
    """Reads questions from a workbook (.xlsx) or CSV file in the template's format.

    `file` is a path, or the file's contents with its `name`. `images` holds the pictures the
    image column names: {file name: contents}, or the contents of a zip. For a path, pictures in
    the same folder are found without it. Rows with problems are left out and explained."""
    folder = None
    if not isinstance(file, bytes):
        path = Path(file)
        name, folder = name or path.name, path.parent
        try:
            file = path.read_bytes()
        except OSError:
            return ImportResult([], [RowProblem(0, "", f"The file {path} can't be opened.")])
    try:
        rows = _read_xlsx(file) if name.lower().endswith(".xlsx") else _read_csv(file) if name.lower().endswith(".csv") else None
        pictures = _pictures(images)
    except _Unreadable as error:
        return ImportResult([], [RowProblem(0, "", str(error))])
    if rows is None:
        return ImportResult([], [RowProblem(0, "", "Use an Excel workbook (.xlsx) or a CSV file. An older .xls file can be saved as .xlsx in Excel.")])
    return _Importer(name, pictures, folder).run(rows)


class _Unreadable(Exception):
    pass


MOST_UNPACKED = 200_000_000  # bytes; a small zip can unpack to far more than memory holds


def _unpacked_size(archive: zipfile.ZipFile) -> None:
    if sum(entry.file_size for entry in archive.infolist()) > MOST_UNPACKED:
        raise _Unreadable(f"This file unpacks to more than {MOST_UNPACKED // 1_000_000} MB. Use smaller pictures, or upload it in parts.")


Cell = list[dict] | str  # runs of text, or a message saying why the cell can't be used
_MARKUP = re.compile(r"<(/?)([ubi])>", re.I)
_STYLE = {"u": "underline", "b": "bold", "i": "italic"}


def _read_xlsx(data: bytes) -> Iterator[tuple[int, list[Cell]]]:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            _unpacked_size(archive)
        book = openpyxl.load_workbook(io.BytesIO(data), data_only=True, rich_text=True)
    except _Unreadable:
        raise
    except Exception:  # openpyxl raises many kinds for a damaged file
        raise _Unreadable("This file can't be opened as an Excel workbook. If it has a password, remove it first.") from None
    sheet = book["Questions"] if "Questions" in book.sheetnames else book.worksheets[0]
    return ((n, [_xlsx_cell(c) for c in row]) for n, row in enumerate(sheet.iter_rows(), start=1))


def _xlsx_cell(cell) -> Cell:
    value = cell.value
    if value is None:
        return []
    if isinstance(value, CellRichText):
        runs = []
        for part in value:
            if isinstance(part, TextBlock):
                style = {"underline": bool(part.font.u), "bold": bool(part.font.b), "italic": bool(part.font.i)}
                runs += _marked_up(part.text, {k: True for k, on in style.items() if on})
            else:
                runs += _marked_up(part)
        return runs
    if isinstance(value, bool):
        return [{"text": str(value)}]
    if isinstance(value, (datetime.date, datetime.time, datetime.timedelta)):
        return "Excel has turned this into a date or time. Format the cell as Text and type it again."
    if isinstance(value, (int, float)):
        shown = _number(value, cell.number_format or "General")
        return [{"text": shown}] if shown else "This number has a format that can't be copied. Format the cell as Text and type it as it should print."
    if cell.data_type == "e":
        return f"This cell holds an Excel error ({value})."
    font = cell.font
    style = {"underline": bool(font and font.u), "bold": bool(font and font.b), "italic": bool(font and font.i)}
    return _marked_up(str(value), {k: True for k, on in style.items() if on})


def _number(value: float, shown_as: str) -> str | None:
    """A number as Excel shows it, for the plain formats: 0, 0.00, #,##0.00 and 0.0%. None for any
    other, such as currencies, which would be printed wrongly without anyone noticing."""
    if shown_as in ("General", "@"):
        return f"{value:.10f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    match = re.fullmatch(r"(#,##)?0(?:\.(0+))?(%)?", shown_as)
    if not match:
        return None
    commas, decimals, percent = match.groups()
    exact = Decimal(repr(value)) * (100 if percent else 1)
    rounded = exact.quantize(Decimal(1).scaleb(-len(decimals or "")), ROUND_HALF_UP)
    return f"{rounded:{',' if commas else ''}f}{percent or ''}"


# how the numerical CSV writes a fraction or a ratio, so that Excel does not make it a date or a time
_AS_TEXT = re.compile(r'^="(\d+/\d+|\d+ : \d+)"$')


def _read_csv(data: bytes) -> Iterator[tuple[int, list[Cell]]]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252", errors="replace")
    first = text.split("\n", 1)[0]
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=first.count))

    def rows():
        start = 1
        try:
            for row in reader:
                yield start, [_marked_up(_AS_TEXT.sub(r"\1", value)) for value in row]
                start = reader.line_num + 1  # the line a row starts on, as a text editor counts
        except csv.Error as error:
            raise _Unreadable(f"This CSV file can't be read past line {reader.line_num}: {error}.") from None

    return iter(list(rows()))


def _marked_up(text: str, style: dict | None = None) -> list[dict]:
    """Text with <u>, <b> and <i> marks, as runs."""
    runs, active, position = [], dict(style or {}), 0
    for mark in [*_MARKUP.finditer(text), None]:
        piece = text[position : mark.start() if mark else len(text)]
        if piece:
            runs.append({"text": piece, **active})
        if mark:
            position = mark.end()
            if mark[1]:
                active.pop(_STYLE[mark[2].lower()], None)
            else:
                active[_STYLE[mark[2].lower()]] = True
    return runs


def _pictures(images: dict[str, bytes] | bytes | None) -> dict[str, bytes]:
    if isinstance(images, bytes):
        try:
            with zipfile.ZipFile(io.BytesIO(images)) as archive:
                _unpacked_size(archive)
                images = {n: archive.read(n) for n in archive.namelist() if not n.endswith("/") and not n.startswith("__MACOSX")}
        except (zipfile.BadZipFile, zlib.error, EOFError, RuntimeError):
            raise _Unreadable("The file of pictures can't be opened as a zip.") from None
    return {PurePosixPath(n.replace("\\", "/")).name.casefold(): data for n, data in (images or {}).items()}


def _paragraphs(runs: list[dict]) -> list[dict]:
    """Runs split into paragraph blocks at line breaks."""
    paragraphs: list[list[dict]] = [[]]
    for run in runs:
        for n, piece in enumerate(run["text"].replace("\r\n", "\n").split("\n")):
            if n:
                paragraphs.append([])
            if piece:
                paragraphs[-1].append({**run, "text": piece})
    return [{"type": "paragraph", "runs": p, "indent": False} for p in paragraphs if plain(p).strip()]


class _Importer:
    def __init__(self, source: str, pictures: dict[str, bytes], folder: Path | None):
        self.source, self.pictures, self.folder = source, pictures, folder
        self.result = ImportResult([], [])
        self.seen: dict[str, tuple[int, str]] = {}  # fingerprint -> row and right answer

    def problem(self, row: int, column: str, message: str) -> None:
        self.result.problems.append(RowProblem(row, column, message))

    def run(self, rows: Iterator[tuple[int, list[Cell]]]) -> ImportResult:
        number, header = next(rows, (0, []))
        names = [plain(c).strip().casefold() if isinstance(c, list) else "" for c in header]
        known = {c.casefold(): c for c in COLUMNS}
        where = {known[n]: i for i, n in reversed(list(enumerate(names))) if n in known}
        if missing := [c for c in REQUIRED if c not in where]:
            self.problem(number, "", f"The first row should hold the column names. Missing: {', '.join(missing)}.")
            return self.result
        if unknown := [n for n in names if n and n not in known]:
            self.problem(number, "", f"Columns that aren't in the template were ignored: {', '.join(unknown)}.")
        for number, cells in rows:
            row = {c: cells[i] if i < len(cells) else [] for c, i in where.items()}
            if any(isinstance(c, str) or plain(c).strip() for c in row.values()):
                self.row(number, {c: row.get(c, []) for c in COLUMNS})
        if not self.result.questions and not self.result.problems:
            self.problem(0, "", "The file has no questions in it.")
        return self.result

    def row(self, number: int, row: dict[str, Cell]) -> None:
        before = len(self.result.problems)
        for column, cell in row.items():
            if isinstance(cell, str):
                self.problem(number, column, f"{column}: {cell}")
        if len(self.result.problems) > before:
            return
        text = {c: plain(cell).strip() for c, cell in row.items()}

        if text["question"] in {plain(_marked_up(example[3])) for example in _EXAMPLES}:
            self.problem(number, "", "This is an example row from the template, so it was left out.")
            return
        for column in ("type", "question", "difficulty", "answer"):
            if not text[column]:
                self.problem(number, column, f"The {column} is empty.")
        difficulty = text["difficulty"].capitalize()
        if text["difficulty"] and difficulty not in DIFFICULTIES:
            self.problem(number, "difficulty", f"The difficulty is “{text['difficulty']}”. Use Easy, Medium or Hard.")

        filled = [letter for letter in LABELS if text[f"option {letter}"]]
        if len(filled) < 2:
            self.problem(number, "option A", "At least two options are needed.")
        elif filled != list(LABELS[: len(filled)]):
            gap = next(letter for letter in LABELS if letter not in filled)
            self.problem(number, f"option {gap}", f"Option {gap} is empty but a later option is filled in.")
        key = re.sub(r"[\s().]|option", "", text["answer"], flags=re.I).upper()
        if text["answer"] and key not in filled:
            shown = f"{', '.join(filled[:-1])} or {filled[-1]}" if len(filled) > 1 else "the letter of an option"
            self.problem(number, "answer", f"The answer is “{text['answer']}”. Use {shown}.")

        stem = _paragraphs(row["passage"]) + _paragraphs(row["question"])
        images = {}
        if text["image"]:
            data = self.picture(text["image"])
            if data is None:
                self.problem(number, "image", f"The picture “{text['image']}” wasn't supplied with the file.")
            else:
                images[text["image"]] = data
                stem.append({"type": "image", "name": text["image"]})
        if len(self.result.problems) > before:
            return

        in_picture = bool(images) and all(text[f"option {letter}"].upper() == letter for letter in filled)
        q = clean(
            {
                "id": "",
                "type": text["type"],
                "topic": text["topic"],
                "template": None,
                "difficulty": difficulty,
                "stem": stem,
                "options": [{"label": letter, "runs": [] if in_picture else _trim(row[f"option {letter}"])} for letter in filled],
                "options_layout": "image" if in_picture else "list",
                "key": key,
                "explanation": text["explanation"],
                "wrong_reasons": {},
                "images": images,
                "source": self.source,
            }
        )
        mark = fingerprint(q)
        q["id"] = f"BANK-{mark[:8].upper()}"
        if text["passage"]:
            # Questions on one passage count as variations, so a paper doesn't print it twice.
            q["template"] = "passage-" + hashlib.sha256(" ".join(text["passage"].split()).casefold().encode()).hexdigest()[:12]
        found = question_problems(q)
        # a hyphen and a minus sign print alike; checked only here, so that saved records still rebuild
        if not found and not in_picture and len({" ".join(plain(o["runs"]).replace("\u2212", "-").split()) for o in q["options"]}) < len(filled):
            found = ["two of its options are the same"]
        for message in found:
            self.problem(number, "", f"This question can't be used: {message}.")
        if len(self.result.problems) > before:
            return
        if mark in self.seen:
            first, answer = self.seen[mark]
            if answer == right_answer(q):
                self.problem(number, "question", f"This is the same question as row {first}, so it was left out.")
            else:
                self.problem(number, "answer", f"This is the same question as row {first} but with a different answer. Only row {first} was imported, so check which is right.")
            return
        self.seen[mark] = number, right_answer(q)
        self.result.questions.append(q)

    def picture(self, name: str) -> bytes | None:
        plain_name = PurePosixPath(name.replace("\\", "/")).name
        if plain_name.casefold() in self.pictures:
            return self.pictures[plain_name.casefold()]
        if self.folder:
            try:
                return (self.folder / plain_name).read_bytes()
            except OSError:
                return None
        return None


def _trim(runs: list[dict]) -> list[dict]:
    """Runs without spaces at either end."""
    runs = [dict(r) for r in runs]
    while runs and not runs[0]["text"].lstrip():
        runs.pop(0)
    while runs and not runs[-1]["text"].rstrip():
        runs.pop()
    if runs:
        runs[0]["text"] = runs[0]["text"].lstrip()
        runs[-1]["text"] = runs[-1]["text"].rstrip()
    return runs


# --- Keeping questions ------------------------------------------------------------------------


@dataclass(frozen=True)
class Added:
    new: int
    updated: int  # already in the bank, and replaced by a changed version


class BankStore:
    """Questions kept in one SQLite file. Each call opens and closes the file, so a store can be
    shared between threads."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        with self._open() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS questions (id TEXT PRIMARY KEY, fingerprint TEXT UNIQUE, type TEXT, topic TEXT, "
                "difficulty TEXT, source TEXT, words TEXT, data TEXT)"
            )

    @contextmanager
    def _open(self):
        try:
            db = sqlite3.connect(self.path)
        except sqlite3.Error:
            raise AssemblerError(f"The question bank {self.path} can't be opened.") from None
        try:
            with db:
                yield db
        except sqlite3.DatabaseError as error:
            raise AssemblerError(f"The question bank {self.path} can't be used: {error}.") from None
        finally:
            db.close()

    def add(self, questions: Iterable[Question]) -> Added:
        """Adds questions. One that is already in the bank is replaced if anything about it has
        changed, such as its answer or explanation. Raises AssemblerError, adding nothing, if any
        question is unsound."""
        questions = list(questions)
        if problems := [Problem("", f"{q.get('id')}: {p}") for q in questions for p in question_problems(q)]:
            raise AssemblerError(problems)
        new = updated = 0
        with self._open() as db:
            for q in map(clean, questions):
                mark = fingerprint(q)
                old = db.execute("SELECT data FROM questions WHERE id = ? OR fingerprint = ?", (q["id"], mark)).fetchall()
                if any({**json.loads(data), "source": ""} == {**to_json(q), "source": ""} for (data,) in old):
                    continue
                db.execute("DELETE FROM questions WHERE id = ? OR fingerprint = ?", (q["id"], mark))
                words = " ".join(plain(b["runs"]) for b in q["stem"] if b["type"] == "paragraph").casefold()
                values = (q["id"], mark, q["type"], q["topic"], q["difficulty"], q["source"], words, json.dumps(to_json(q)))
                db.execute("INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?, ?)", values)
                new, updated = new + (not old), updated + bool(old)
        return Added(new, updated)

    def questions(self, *, type: str | None = None, topic: str | None = None, difficulty: str | None = None, source: str | None = None, search: str = "") -> list[Question]:
        """The questions that match every filter given. `search` looks in the question text."""
        filters = {k: v for k, v in dict(type=type, topic=topic, difficulty=difficulty, source=source).items() if v is not None}
        where = "".join(f" AND {column} = ?" for column in filters)
        with self._open() as db:
            rows = db.execute(f"SELECT data FROM questions WHERE instr(words, ?){where} ORDER BY type, topic, id", (search.casefold(), *filters.values())).fetchall()
        return [from_json(json.loads(data)) for (data,) in rows]

    def counts(self) -> list[dict]:
        """How many questions there are of each kind: {"type", "topic", "difficulty", "count"}."""
        with self._open() as db:
            rows = db.execute("SELECT type, topic, difficulty, COUNT(*) FROM questions GROUP BY 1, 2, 3 ORDER BY 1, 2, 3").fetchall()
        return [dict(zip(("type", "topic", "difficulty", "count"), row)) for row in rows]

    def delete(self, ids: Iterable[str]) -> int:
        """Deletes questions by ID and returns how many there were."""
        with self._open() as db:
            before = db.total_changes
            db.executemany("DELETE FROM questions WHERE id = ?", [(i,) for i in ids])
            return db.total_changes - before

    def __len__(self) -> int:
        with self._open() as db:
            return db.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
