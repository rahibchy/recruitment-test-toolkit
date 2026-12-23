"""Questions in the shared format (docs/QUESTION_FORMAT.md): checking them, telling them apart,
saving them as JSON and reordering their options."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import re
from dataclasses import dataclass
from typing import Any

from PIL import Image

from .typeset import normalise, unsupported

Question = dict[str, Any]

DIFFICULTIES = ("Easy", "Medium", "Hard")
LABELS = "ABCDEF"


@dataclass(frozen=True)
class Problem:
    """Something the user has to fix. `field` says where, e.g. "sections[0].sources[1].count";
    `message` is a plain-English sentence."""

    field: str
    message: str


class AssemblerError(Exception):
    """Raised when a test can't be built as asked. `problems` lists everything found."""

    def __init__(self, problems: list[Problem] | str, field: str = ""):
        self.problems = [Problem(field, problems)] if isinstance(problems, str) else list(problems)
        super().__init__("\n".join(p.message for p in self.problems))


def question_problems(q: Question) -> list[str]:
    """What stops a question from being printed; empty when it is sound."""
    try:
        return _question_problems(q)
    except (KeyError, TypeError, AttributeError, ValueError, IndexError) as error:
        return [f"it does not follow the question format ({type(error).__name__}: {error})"]


def _question_problems(q: Question) -> list[str]:
    problems = []
    labels = [o["label"] for o in q["options"]]
    if not 2 <= len(labels) <= 6 or labels != list(LABELS[: len(labels)]):
        problems.append("it needs 2 to 6 options labelled A, B, C and so on")
    if q["key"] not in labels:
        problems.append(f"its answer ({q['key']!r}) is not one of its options")
    if q["difficulty"] not in DIFFICULTIES:
        problems.append(f"its difficulty is {q['difficulty']!r}, not Easy, Medium or Hard")
    if not q["id"] or not q["type"]:
        problems.append("it has no ID or no type")
    if not q["stem"]:
        problems.append("it has no question text")
    if q["options_layout"] not in ("list", "image", "inline"):
        problems.append(f"its options_layout is {q['options_layout']!r}, not 'list', 'image' or 'inline'")
    elif q["options_layout"] == "list":
        texts = [plain(o["runs"]).strip() for o in q["options"]]
        if not all(texts):
            problems.append("it has an empty option")
        elif len({" ".join(t.split()) for t in texts}) < len(texts):
            problems.append("two of its options are the same")
    for block in q["stem"]:
        if block["type"] == "image":
            data = q["images"].get(block["name"])
            if data is None:
                problems.append(f"its picture {block['name']!r} is missing")
            else:
                if not readable(data):
                    problems.append(f"its picture {block['name']!r} can't be read")
        elif block["type"] == "table":
            if not block["rows"] or len({len(r) for r in block["rows"]}) != 1 or not block["rows"][0]:
                problems.append("its table has rows of different lengths")
        elif block["type"] not in ("paragraph", "bullets"):
            problems.append(f"it has an unknown block type {block['type']!r}")
    if bad := unsupported("".join(texts_of(q))):
        listed = " ".join(f"{c} (U+{ord(c):04X})" for c in bad[:5])
        problems.append(f"it uses characters the fonts can't print: {listed}")
    return problems


def readable(picture: bytes) -> bool:
    """Whether a picture can be opened and read to its end. A file cut short opens but can't be read."""
    try:
        with Image.open(io.BytesIO(picture)) as image:
            image.load()
    except Exception:  # Pillow raises many kinds for a damaged file
        return False
    return True


def plain(runs: list[dict]) -> str:
    return "".join(r["text"] for r in runs)


def _stem_texts(q: Question):
    for block in q["stem"]:
        if block["type"] == "paragraph":
            yield plain(block["runs"])
        elif block["type"] == "bullets":
            yield from (plain(runs) for runs in block["items"])
        elif block["type"] == "table":
            yield from (str(cell) for row in block["rows"] for cell in row)


def texts_of(q: Question):
    """Every piece of text a paper or answer key prints for a question."""
    yield from _stem_texts(q)
    yield from (plain(o["runs"]) for o in q["options"])
    yield q.get("explanation") or ""
    yield from (q.get("wrong_reasons") or {}).values()


def clean(q: Question) -> Question:
    """A copy with the optional parts filled in and all text normalised for printing."""

    def runs(items):
        return [{**r, "text": normalise(r["text"])} for r in items]

    stem = []
    for block in q["stem"]:
        block = dict(block)
        if block["type"] == "paragraph":
            block["runs"] = runs(block["runs"])
        elif block["type"] == "bullets":
            block["items"] = [runs(i) for i in block["items"]]
        elif block["type"] == "table":
            block["rows"] = [[normalise(str(c)) for c in row] for row in block["rows"]]
        stem.append(block)
    return {
        **q,
        "topic": q.get("topic") or "",
        "template": q.get("template"),
        "stem": stem,
        "options": [{"label": o["label"], "runs": runs(o["runs"])} for o in q["options"]],
        "explanation": normalise(q.get("explanation") or ""),
        "wrong_reasons": {k: normalise(v) for k, v in (q.get("wrong_reasons") or {}).items()},
        "images": dict(q.get("images") or {}),
        "source": q.get("source") or "",
    }


def fingerprint(q: Question) -> str:
    """The same for two questions that print the same, whatever their IDs or option order."""
    options = sorted(plain(o["runs"]).strip().casefold() for o in q["options"])
    stem = [" ".join(t.split()).casefold() for t in _stem_texts(q)]
    images = [hashlib.sha256(q["images"][b["name"]]).hexdigest() for b in q["stem"] if b["type"] == "image"]
    return hashlib.sha256(json.dumps([stem, options, images]).encode()).hexdigest()


def right_answer(q: Question) -> str:
    """The text of the correct option, or its letter when the options are in a figure or a sentence.
    Two copies of a question that disagree on this contradict each other."""
    if q["options_layout"] == "inline":
        return q["key"]
    text = next(plain(o["runs"]) for o in q["options"] if o["label"] == q["key"])
    return " ".join(text.split()).casefold() or q["key"]


# --- JSON -------------------------------------------------------------------------------------


def to_json(q: Question) -> Question:
    """The question with its pictures as base64 text, ready for json.dumps."""
    return {**q, "images": {name: base64.b64encode(data).decode() for name, data in q["images"].items()}}


def from_json(q: Question) -> Question:
    return {**q, "images": {name: base64.b64decode(text) for name, text in q["images"].items()}}


# --- Option order -----------------------------------------------------------------------------

_POSITIONAL = re.compile(
    # "None of these is correct", "All of the statements above", but not "Some of those people"
    r"\b(all|none|both|neither|any|either|some|two|more than one)( of)?( the)?( other)?"
    r" (above|below|these|those|others?|options|answers|choices|statements)"
    r"(\W*$| (options|answers|choices|statements|is|are|was|were|has|have|can|could|must|may|would|will|follows?|appl(y|ies))\b)"
    r"|\b(of the|the|options|answers|statements) above\b",
    re.I,
)
_LETTERS = re.compile(
    r"\([A-F]\)"
    r"|\b(options?|choices?|answers?|statements?)\s+[A-F]\b"
    r"|\b[A-F]\s+(and|or|nor|&)\s+[A-F]\b"
    r"|\b(only|both|neither|either)\s+[A-F]\b"
    r"|\b[A-F]\s+(is|are|was|has|does|says|states|gives|uses|repeats|would|can|cannot|goes|contradicts|changes)\b"
    r"|\b(first|second|third|fourth|fifth|sixth|last|previous|next|other) (options?|choices?|answers?)\b"
)
# Options that sum up the others without saying so: "Both", "None of them", "All four"
_SUMMING_UP = re.compile(r"\W*(all|both|none|neither|either)( of them)?( (two|three|four|five))?\W*", re.I)
# Options that carry or combine letters: "A) 12%", "a and b", "Both a) and b)"
_LETTERED = re.compile(r"^\W*[A-F]\s*[).:]|\b[A-F]\)?\s*(,|and|or|nor|&)\s*\(?[A-F]\b\)?|\b(only|both|neither|either)\s+\(?[A-F]\b(?!\s+[a-z])", re.I)
# An explanation that may name an option by its letter: any capital B to F on its own; A unless it
# looks like the word ("A company has"); a small letter after "answer is" or before a bracket.
_NAMED = re.compile(
    r"(?<![\w$€£'’])[B-F](?![\w'’])"
    r"|(?<![\w'’])A(?![\w'’])(?!\s+[a-z])"
    r"|(?<![\w'’])A\s+[a-z]*[a-rt-z]s\b"
    r"|\b(?i:options?|answers?|choices?|correct|therefore)\W+(?:(?i:is|are|was|therefore|option|answer|choice)\W+)*(?:[b-f]\b|a\b(?!\s+[a-z]))"
    r"|(?<!\w)[a-f]\)"
)


def can_shuffle(q: Question) -> bool:
    """Whether the options can change places without the question or its explanation going
    wrong: never when the question says that their order is fixed, when they are drawn in a picture
    or marked inside the sentence, or when any text seems to refer to an option
    by its letter or position ("None of these", "Both A and B"). When in doubt the answer is no:
    that only leaves one question's options in the same order in every set."""
    if q["options_layout"] != "list" or q.get("fixed_order"):
        return False
    options = [plain(o["runs"]) for o in q["options"]]
    if any(_POSITIONAL.search(t) or _SUMMING_UP.fullmatch(t) or _LETTERED.search(t) for t in options):
        return False
    if any(_NAMED.search(t) for t in (q["explanation"], *q["wrong_reasons"].values())):
        return False
    return not any(_LETTERS.search(text) for text in texts_of(q))


def reorder_options(q: Question, order: str) -> Question:
    """The question with its options in a new order: "CAB" puts the old C first. The key and
    the reasons for the wrong options follow their options."""
    if order == "".join(o["label"] for o in q["options"]):
        return q
    old = {o["label"]: o for o in q["options"]}
    new_label = {before: LABELS[i] for i, before in enumerate(order)}
    return {
        **q,
        "options": [{**old[before], "label": new_label[before]} for before in order],
        "key": new_label[q["key"]],
        "wrong_reasons": {new_label[k]: v for k, v in sorted(q["wrong_reasons"].items(), key=lambda kv: new_label[kv[0]])},
    }
