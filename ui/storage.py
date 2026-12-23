"""Where the question bank and finished tests are kept.

By default everything stays in the browser session and nothing is written to disk, which is also the
safe choice when the app is hosted for several people. Started with

    streamlit run app.py -- --save

the app keeps the question bank and finished tests in local_data/, which git ignores.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st
from assembler import Added, AssemblerError, BankStore, TestPack
from assembler.questions import Problem, clean, fingerprint, plain, question_problems

SAVE_FLAG = "--save"
SAVE_COMMAND = "streamlit run app.py -- --save"
DATA = Path(__file__).resolve().parent.parent / "local_data"
SAMPLE = "Sample bank"
SESSION_TESTS = 10  # finished tests kept in memory for one session


def saving() -> bool:
    return SAVE_FLAG in sys.argv[1:]


# --- Question bank ----------------------------------------------------------------------------


class SessionBank:
    """The parts of assembler.BankStore the app uses, held in memory for one session."""

    def __init__(self):
        self._held: dict[str, dict] = {}  # fingerprint -> question
        self.revision = 0

    def add(self, questions) -> Added:
        questions = list(questions)
        if problems := [Problem("", f"{q.get('id')}: {p}") for q in questions for p in question_problems(q)]:
            raise AssemblerError(problems)
        new = updated = 0
        for q in map(clean, questions):
            mark = fingerprint(q)
            old = [k for k, other in self._held.items() if k == mark or other["id"] == q["id"]]
            if any({**self._held[k], "source": ""} == {**q, "source": ""} for k in old):
                continue
            for k in old:
                del self._held[k]
            self._held[mark] = q
            new, updated = new + (not old), updated + bool(old)
        self.revision += 1
        return Added(new, updated)

    def questions(self, *, type=None, topic=None, difficulty=None, source=None, search="") -> list[dict]:
        wanted = {k: v for k, v in dict(type=type, topic=topic, difficulty=difficulty, source=source).items() if v is not None}
        found = [
            q
            for q in self._held.values()
            if all(q[k] == v for k, v in wanted.items())
            and search.casefold() in " ".join(plain(b["runs"]) for b in q["stem"] if b["type"] == "paragraph").casefold()
        ]
        return sorted(found, key=lambda q: (q["type"], q["topic"], q["id"]))

    def delete(self, ids) -> int:
        ids, before = set(ids), len(self._held)
        self._held = {k: q for k, q in self._held.items() if q["id"] not in ids}
        self.revision += 1
        return before - len(self._held)


class SavedBank(BankStore):
    @property
    def revision(self):
        about = self.path.stat()
        return about.st_mtime_ns, about.st_size


def bank() -> SessionBank | SavedBank:
    if saving():
        DATA.mkdir(exist_ok=True)
        return SavedBank(DATA / "bank.sqlite")
    return st.session_state.setdefault("bank", SessionBank())


def _everything() -> dict:
    """The whole bank, read again only after it changes."""
    store = bank()
    held = st.session_state.get("bank_read")
    if not held or held["revision"] != store.revision:
        by_type: dict[str, list[dict]] = {}
        for q in store.questions():
            by_type.setdefault(q["type"], []).append(q)
        held = st.session_state["bank_read"] = {"revision": store.revision, "types": by_type, "marks": {}}
    return held


def bank_types() -> dict[str, list[dict]]:
    """Type -> its questions."""
    return _everything()["types"]


def bank_mark(kind: str) -> str:
    """Changes when any question of this type changes."""
    held = _everything()
    if kind not in held["marks"]:
        held["marks"][kind] = hashlib.sha256(repr(held["types"].get(kind, [])).encode()).hexdigest()
    return held["marks"][kind]


# --- Finished tests ---------------------------------------------------------------------------


def _about(pack: TestPack) -> dict:
    spec = pack.record["spec"]
    return {
        "reference": pack.reference,
        "title": spec["title"],
        "organisation": spec["organisation"],
        "sets": len(pack.sets),
        "questions": len(pack.record["questions"]),
        "minutes": spec["duration_minutes"],
        "made": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def keep(pack: TestPack) -> dict:
    """Adds a finished test to the Papers page. The same test made twice is listed once."""
    about = _about(pack)
    if saving():
        folder = DATA / "papers" / about["reference"]
        pack.save(folder)
        (folder / "about.json").write_text(json.dumps(about), encoding="utf-8")
    else:
        tests = st.session_state.setdefault("tests", {})
        tests.pop(about["reference"], None)
        tests[about["reference"]] = {**about, "pack": pack}
        while len(tests) > SESSION_TESTS:
            del tests[next(iter(tests))]
    return about


def tests() -> list[dict]:
    """The finished tests, newest first."""
    if not saving():
        return list(reversed(st.session_state.get("tests", {}).values()))
    found = []
    for path in (DATA / "papers").glob("*/about.json"):
        try:
            found.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return sorted(found, key=lambda t: t["made"], reverse=True)


def test_files(about: dict) -> dict[str, bytes]:
    if "pack" in about:
        return about["pack"].files
    folder = _folder(about["reference"])
    return {p.name: p.read_bytes() for p in sorted(folder.iterdir()) if p.name != "about.json"}


def forget(about: dict) -> None:
    if "pack" in about:
        st.session_state["tests"].pop(about["reference"], None)
    else:
        shutil.rmtree(_folder(about["reference"]), ignore_errors=True)


def _folder(reference: str) -> Path:
    if not re.fullmatch(r"[0-9A-F]{8}", reference):
        raise ValueError("not a reference")
    return DATA / "papers" / reference
