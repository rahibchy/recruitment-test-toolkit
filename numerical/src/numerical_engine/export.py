"""Save questions as Word, CSV or JSON. Every function takes a path or an open buffer."""
from __future__ import annotations

import base64
import csv
import io
import json
import os
import re

DEFAULT_TITLE = "Numerical reasoning questions"


def _write(data: bytes, target, encoding: str | None = None) -> None:
    if isinstance(target, (str, os.PathLike)):
        with open(target, "wb") as f:
            f.write(data)
    elif encoding and isinstance(target, io.TextIOBase):
        target.write(data.decode(encoding))
    else:
        target.write(data)


def _text(runs) -> str:
    return "".join(run["text"] for run in runs)


def _for_excel(text: str) -> str:
    """Excel reads 3/32 as a date and 1 : 3 as a time, so those are written as formulas that give the text."""
    return f'="{text}"' if re.fullmatch(r"\d+/\d+|\d+ : \d+", text) else text


def _stem_text(question) -> str:
    """The stem as plain text, with one line per table row."""
    lines = []
    for block in question["stem"]:
        if block["type"] == "paragraph":
            lines.append(_text(block["runs"]))
        elif block["type"] == "table":
            lines += [" | ".join(row) for row in block["rows"]]
    return "\n".join(lines)


def to_json(questions, path_or_buffer) -> None:
    """Save the questions as a JSON list. Image bytes, if there are any, are written as base64."""
    text = json.dumps(list(questions), ensure_ascii=False, indent=2,
                      default=lambda b: base64.b64encode(b).decode("ascii"))
    _write(text.encode("utf-8"), path_or_buffer, "utf-8")


def to_csv(questions, path_or_buffer) -> None:
    """Save one row per question, in a form that Excel opens with the right characters."""
    questions = list(questions)
    labels = sorted({o["label"] for q in questions for o in q["options"]}) or list("ABCDE")
    out = io.StringIO(newline="")
    rows = csv.writer(out)
    rows.writerow(["id", "topic", "template", "difficulty", "question", *labels, "key", "explanation",
                   *(f"why {label} is wrong" for label in labels)])
    for q in questions:
        options = {o["label"]: _text(o["runs"]) for o in q["options"]}
        rows.writerow([q["id"], q["topic"], q["template"], q["difficulty"], _stem_text(q),
                       *(_for_excel(options.get(label, "")) for label in labels), q["key"], q["explanation"],
                       *(q["wrong_reasons"].get(label, "") for label in labels)])
    _write(out.getvalue().encode("utf-8-sig"), path_or_buffer, "utf-8-sig")


def to_docx(questions, path_or_buffer, title: str = DEFAULT_TITLE) -> None:
    """Save a Word document: the questions first, then an answer key with worked solutions."""
    from .word import build_document

    buffer = io.BytesIO()
    build_document(list(questions), title).save(buffer)
    _write(buffer.getvalue(), path_or_buffer)
