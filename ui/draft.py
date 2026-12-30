"""The test being put together on the Build a test page: its settings, checked and turned into the
assembler's TestSpec, and the papers made from them."""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import replace

import streamlit as st
from assembler import AssemblerError, Marking, Problem, Section, Source, TestPack, TestSpec, build, check
from assembler.spec import DEFAULT_CANDIDATE_FIELDS, DEFAULT_INSTRUCTIONS
from assembler.typeset import unsupported

from . import pools

state = st.session_state

DEFAULTS = {
    "t_title": "Aptitude Test",
    "t_organisation": "",
    "t_minutes": 45,
    "t_sets": 2,
    "t_mix": (30, 80),  # Easy up to the first handle, Hard after the second
    "t_any": False,
    "t_marks": False,
    "t_right": 1.0,
    "t_wrong": 0.25,
    "t_instructions": "\n".join(DEFAULT_INSTRUCTIONS),
    "t_fields": "\n".join(DEFAULT_CANDIDATE_FIELDS),
    "t_paper": "A4",
    "t_shuffle": False,
    "t_explain": True,
    "t_currency": "$",
    "t_seed": "",
}


def new_seed() -> int:
    return random.SystemRandom().randrange(100_000_000, 1_000_000_000)


def start() -> None:
    """Fills in the defaults once for each session."""
    if "t_rows" in state:
        return
    for key, value in DEFAULTS.items():
        state[key] = value
    state.t_logo = None
    state.t_drawn = new_seed()
    state.t_next = 0
    state.t_rows = []
    for source, count in ((pools.NUMERICAL, 6), ("make:sentence-correction", 4), ("make:critical-reasoning", 4), (pools.ABSTRACT, 6)):
        add_section(source, count)


# --- Sections ---------------------------------------------------------------------------------
# Every section has a number of its own that never changes, so its fields keep their values when
# sections are moved or removed.


def key(row: int, name: str) -> str:
    return f"s{row}_{name}"


def add_section(source: str = pools.NUMERICAL, count: int = 5) -> None:
    row = state.t_next
    state.t_next += 1
    name = _free_name(source, row)
    state[key(row, "name")], state[key(row, "source")], state[key(row, "count")] = name, source, count
    state[key(row, "was")], state[key(row, "named")] = source, name
    state[key(row, "topics")], state[key(row, "directions")] = [], pools.directions(source)
    state.t_rows = [*state.t_rows, row]


def _free_name(source: str, row: int) -> str:
    """The usual name for a section from this source, with a number if another section has it."""
    taken = {state[key(r, "name")].strip().casefold() for r in state.t_rows if r != row}
    name, n = pools.section_name(source), 2
    while name.casefold() in taken:
        name, n = f"{pools.section_name(source)} {n}", n + 1
    return name


def remove_section(row: int) -> None:
    state.t_rows = [r for r in state.t_rows if r != row]


def move_section(row: int, by: int) -> None:
    rows = list(state.t_rows)
    at = rows.index(row)
    to = max(0, min(len(rows) - 1, at + by))
    rows.insert(to, rows.pop(at))
    state.t_rows = rows


def source_changed(row: int) -> None:
    """A name and directions that were filled in for the old source are replaced to suit the new one."""
    old, new = state[key(row, "was")], state[key(row, "source")]
    if state[key(row, "name")] == state[key(row, "named")]:
        state[key(row, "name")] = state[key(row, "named")] = _free_name(new, row)
    if state[key(row, "directions")].strip() == pools.directions(old):
        state[key(row, "directions")] = pools.directions(new)
    state[key(row, "topics")] = []
    state[key(row, "was")] = new


# --- The specification ------------------------------------------------------------------------


def _lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def seed() -> int | None:
    text = state.t_seed.strip()
    if not text:
        return state.t_drawn
    return int(text) if text.isascii() and text.isdigit() and len(text) <= 18 else None


def mix() -> dict[str, int]:
    low, high = state.t_mix
    return {"Easy": low, "Medium": high - low, "Hard": 100 - high}


def spec() -> TestSpec:
    sections = []
    for row in state.t_rows:
        source = state[key(row, "source")]
        known = pools.topics(source)
        topics = [t for t in state[key(row, "topics")] if t in known]
        taken = Source(pools.pool_name(source), state[key(row, "count")], topics)
        sections.append(Section(state[key(row, "name")], [taken], state[key(row, "directions")]))
    return TestSpec(
        title=state.t_title,
        organisation=state.t_organisation,
        logo=state.t_logo["data"] if state.t_logo else None,
        duration_minutes=state.t_minutes,
        sets=state.t_sets,
        sections=sections,
        difficulty=None if state.t_any else mix(),
        marking=Marking(state.t_right, state.t_wrong) if state.t_marks else None,
        instructions=_lines(state.t_instructions),
        candidate_fields=_lines(state.t_fields),
        paper_size=state.t_paper,
        shuffle_options=state.t_shuffle,
        explanations=state.t_explain,
        seed=seed(),
    )


def _sources() -> list[str]:
    return list(dict.fromkeys(state[key(row, "source")] for row in state.t_rows))


def signature(test: TestSpec) -> str:
    """The same for the same settings and the same questions in the bank."""
    data = test.to_dict()
    data["bank"] = {s: pools.storage.bank_mark(s.removeprefix(pools.BANK)) for s in _sources() if s.startswith(pools.BANK)}
    data["currency"] = state.t_currency if pools.NUMERICAL in _sources() else ""
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def currency_problem(text: str) -> str:
    if message := pools.currency_problem(text):
        return message
    if bad := unsupported(text):
        return f"The paper's fonts can't print {' '.join(bad)}. Use a code instead, such as BDT."
    return ""


def problems(test: TestSpec, mark: str) -> list[Problem]:
    """Everything that stops this test from being made, so far as can be told without making it,
    and whatever the last try with these settings came across."""
    if state.get("t_checked", {}).get("mark") != mark:
        found = []
        if test.seed is None:
            found.append(Problem("seed", "The seed should be a whole number of up to 18 digits, or blank."))
        if pools.NUMERICAL in _sources() and (message := currency_problem(state.t_currency)):
            found.append(Problem("currency", message))
        found += check(test, _pools())
        state.t_checked = {"mark": mark, "found": found}
    failed = state.get("t_failed", {})
    return state.t_checked["found"] + (failed["problems"] if failed.get("mark") == mark else [])


# --- Making the papers ------------------------------------------------------------------------


def _pools(on_progress=None) -> dict:
    return {pools.pool_name(s): pools.pool(s, state.t_currency, on_progress) for s in _sources()}


def make(test: TestSpec, mark: str, on_progress) -> TestPack | None:
    """Builds the test, or notes why it can't be built and returns None. `on_progress` is called
    with a message and a fraction that never goes back."""
    at = {"fraction": 0.0}

    def step(message: str, fraction: float) -> None:
        at["fraction"] = max(at["fraction"], fraction)
        on_progress(message, at["fraction"])

    share, base = 0.35 / max(1, len(test.sections)), {"done": 0.0}

    def stage(message: str, fraction: float) -> None:
        if message == "Choosing questions":
            base["done"] = fraction
        step(message, fraction)

    def generating(source: str, done: int, total: int) -> None:
        kind = pools.MAKERS[source].name.lower()
        step(f"Making {kind} questions, {done} of {total}", base["done"] + share * done / max(1, total))

    try:
        return build(test, _pools(generating), stage)
    except AssemblerError as error:
        state.t_failed = {"mark": mark, "problems": error.problems}
        return None


def for_preview(test: TestSpec) -> TestSpec:
    """Set A is the same however many sets follow it, so a preview never needs more than two."""
    return replace(test, sets=min(test.sets, 2))
