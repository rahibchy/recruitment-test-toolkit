"""Building a test: choose the questions, order them for each set, print everything, and keep a
record that builds the same files again."""

from __future__ import annotations

import hashlib
import io
import json
import random
import zipfile
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from . import __version__, pdf, word
from .fitting import Block, Order, Paper, fit_set, make_blocks, paginate, set_warnings, stretch
from .questions import AssemblerError, Problem, Question, can_shuffle, from_json, question_problems, reorder_options, to_json
from .select import Pool, select
from .spec import Progress, TestSpec, printable

RECORD_FORMAT = 1


@dataclass
class SetSummary:
    label: str  # "" when the test has a single set
    pages: int  # including the cover
    answers: list[str]  # the key to question 1, 2, 3, ...
    question_ids: list[str]


@dataclass
class TestPack:
    """A finished test."""

    __test__ = False  # not a pytest class

    files: dict[str, bytes]  # file name -> contents, including record.json
    sets: list[SetSummary]
    warnings: list[str]
    record: dict[str, Any] = field(repr=False)

    @property
    def reference(self) -> str:
        """Printed on every cover and answer key, so papers and keys can be matched."""
        return self.record["reference"]

    def zip(self) -> bytes:
        return _zip(self.files)

    def save(self, folder: str | Path) -> list[Path]:
        """Writes every file into `folder`, which is made if need be, and returns their paths."""
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        paths = []
        for name, data in self.files.items():
            paths.append(folder / name)
            paths[-1].write_bytes(data)
        return paths


def check(spec: TestSpec, pools: dict[str, Pool] | None = None) -> list[Problem]:
    """What would stop a test from being built, for showing in a form as it is filled in. With
    `pools`, also checks that the lists hold enough questions. Generator functions are not called, and
    only build() finds a question too long for a page or a cover with too much on it."""
    problems = spec.problems()
    if problems or pools is None:
        return problems
    try:
        select(spec, pools, random.Random(0), call_generators=False)
    except AssemblerError as error:
        return error.problems
    return []


def build(spec: TestSpec, pools: dict[str, Pool], on_progress: Progress | None = None) -> TestPack:
    """Builds the test. `pools` maps each source's pool name to a list of questions, or to a
    function with the generators' generate() signature. `on_progress` is called as
    on_progress(message, fraction). Raises AssemblerError with a list of problems."""
    progress = on_progress or (lambda message, fraction: None)
    if problems := spec.problems():
        raise AssemblerError(problems)
    spec = printable(spec)
    seed = spec.seed if spec.seed is not None else random.SystemRandom().randrange(2**53)
    spec = replace(spec, seed=seed)

    progress("Choosing questions", 0.0)
    chosen, warnings = select(spec, pools, random.Random(f"{seed}/select"), lambda n, of: progress("Choosing questions", 0.35 * n / of))
    questions = {q["id"]: q for group in chosen for q in group}
    blocks = make_blocks(spec, chosen)

    labels = _labels(spec.sets)
    orders: list[Order] = []
    option_orders: list[dict[str, str]] = []
    for n, label in enumerate(labels):
        option_orders.append(_option_orders(spec, questions, n, f"{seed}/options/{n}"))
        paper = Paper(spec, blocks, _set_questions(questions, option_orders[-1]))
        message = f"Arranging set {label}" if label else "Arranging the pages"
        orders.append(fit_set(paper, orders, random.Random(f"{seed}/order/{n}"), lambda done: progress(message, 0.35 + 0.35 * (n + done) / len(labels))))

    record = {
        "format": RECORD_FORMAT,
        "assembler_version": __version__,
        "spec": spec.to_dict(),
        "blocks": [vars(b) for b in blocks],
        "sets": [{"label": label, "order": order, "options": options} for label, order, options in zip(labels, orders, option_orders)],
        "questions": [to_json(q) for q in questions.values()],
        "selection_warnings": warnings,
    }
    record = json.loads(json.dumps(record))  # exactly what a saved record will hold
    record["reference"] = _reference(record)
    return _print(record, progress, 0.7)


def rebuild(record: dict[str, Any] | str | bytes, on_progress: Progress | None = None) -> TestPack:
    """Builds the same files again from a record: the `record` of a TestPack, or the text of a
    saved record.json."""
    if isinstance(record, (str, bytes)):
        try:
            record = json.loads(record)
        except (ValueError, RecursionError):
            raise AssemblerError("This isn't a test record: it can't be read as JSON.") from None
    if not isinstance(record, dict) or "reference" not in record or "sets" not in record:
        raise AssemblerError("This isn't a test record.")
    if record.get("format") != RECORD_FORMAT:
        raise AssemblerError(f"This record has format {record.get('format')}, and this version of the assembler reads format {RECORD_FORMAT}.")
    if _reference(record) != record["reference"]:
        raise AssemblerError("This record has been changed since it was saved, so the original papers can't be rebuilt from it.")
    # The reference catches accidents. Anyone can work it out again after a deliberate change, so
    # nothing in a record may name a file to read or a place to write.
    if isinstance(record["spec"].get("logo"), str):
        raise AssemblerError("This record names a logo file. A record holds the logo itself.", "logo")
    if [entry["label"] for entry in record["sets"]] != _labels(len(record["sets"])):
        raise AssemblerError("This record's set letters aren't the ones the assembler gives.", "sets")
    if problems := TestSpec.from_dict(record["spec"]).problems():
        raise AssemblerError(problems)
    return _print(record, on_progress or (lambda message, fraction: None), 0.0)


def _print(record: dict[str, Any], progress: Progress, start: float) -> TestPack:
    """Every file of a test, from its record alone."""
    spec = TestSpec.from_dict(record["spec"])
    blocks = [Block(**b) for b in record["blocks"]]
    questions = {q["id"]: from_json(q) for q in record["questions"]}
    if problems := [p for q in questions.values() for p in question_problems(q)]:
        raise AssemblerError(problems[0])
    reference = record["reference"]
    warnings = list(record["selection_warnings"])
    if record["assembler_version"] != __version__:
        warnings.append(f"The record was made by version {record['assembler_version']} of the assembler; this is version {__version__}, so page breaks may differ.")

    files: dict[str, bytes] = {}
    sets, orders, plans = [], [], []
    for n, entry in enumerate(record["sets"]):
        label = entry["label"]
        progress(f"Printing set {label}" if label else "Printing the paper", start + (1 - start) * n / len(record["sets"]))
        in_set = _set_questions(questions, entry["options"])
        order: Order = [(s, [(b, ids) for b, ids in part]) for s, part in entry["order"]]
        paper = Paper(spec, blocks, in_set)
        plan = stretch(paper, paginate(paper, order))
        content = pdf.SetContent(label, order, in_set, plan, paper)
        prefix = f"Set {label} - " if label else ""
        files[f"{prefix}Question paper.pdf"] = pdf.question_paper(spec, content, reference)
        files[f"{prefix}Question paper.docx"] = _settled(word.question_paper(spec, content, reference))
        files[f"{prefix}Answer key.pdf"] = pdf.answer_key(spec, content, reference)
        files[f"{prefix}Answer key.docx"] = _settled(word.answer_key(spec, content, reference))
        sets.append(SetSummary(label, plan.pages + 1, [in_set[i]["key"] for i in content.ids], content.ids))
        orders.append(order)
        plans.append(plan)
    warnings += set_warnings(orders, [s.label for s in sets], plans)
    files["record.json"] = json.dumps(record, ensure_ascii=False, indent=1).encode()
    progress("Done", 1.0)
    return TestPack(files, sets, warnings, record)


def _labels(sets: int) -> list[str]:
    return [""] if sets == 1 else [chr(ord("A") + n) for n in range(sets)]


def _option_orders(spec: TestSpec, questions: dict[str, Question], n: int, seed: str) -> dict[str, str]:
    """Question ID -> new order of its options, for the questions that change. The first set
    keeps the options as written."""
    if not spec.shuffle_options or n == 0:
        return {}
    rng = random.Random(seed)
    orders = {}
    for i in sorted(questions):
        if can_shuffle(questions[i]):
            letters = [o["label"] for o in questions[i]["options"]]
            rng.shuffle(letters)
            orders[i] = "".join(letters)
    return orders


def _set_questions(questions: dict[str, Question], orders: dict[str, str]) -> dict[str, Question]:
    return {i: reorder_options(q, orders[i]) if i in orders else q for i, q in questions.items()}


def _reference(record: dict[str, Any]) -> str:
    """Eight characters that identify a test, from everything in its record."""
    body = {k: v for k, v in record.items() if k != "reference"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:8].upper()


# --- Files ------------------------------------------------------------------------------------


def _zip(files: dict[str, bytes]) -> bytes:
    """A zip that depends only on its contents, not on the time it was made."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files.items():
            info = zipfile.ZipInfo(name, (2000, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    return out.getvalue()


def _settled(docx: bytes) -> bytes:
    """A Word file with the times python-docx leaves in it taken out."""
    with zipfile.ZipFile(io.BytesIO(docx)) as archive:
        return _zip({name: archive.read(name) for name in archive.namelist()})
