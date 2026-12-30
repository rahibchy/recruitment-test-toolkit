"""What the generator pages have in common: choose topics and how many of each
difficulty, look at the questions, then download them or send them to the question bank."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

import streamlit as st
from assembler import AssemblerError

from . import pools, show, storage
from .draft import new_seed
from .viewer import download

KEEP = {"persist_state": "session"}
MOST = 200  # questions made at once
AT_A_TIME = 20  # questions on one screen
state = st.session_state


@dataclass
class Generator:
    key: str  # starts the names of this page's values
    source: str
    title: str
    lead: str
    topics_label: str
    catalogue: list[dict]
    word_title: str
    counts: tuple[int, int, int]
    exports: list[tuple[str, str, Callable]]  # label, file ending, function(questions, title) -> bytes
    more: Callable[[], dict] | None = None  # extra fields; returns extra arguments for the engine
    more_values: Callable[[], dict] | None = None  # the same arguments, without drawing the fields
    more_problem: Callable[[], str] = field(default=lambda: "")
    cards: bool = False
    picker: Callable[[], None] | None = None  # drawn under the heading, to change to another generator


def render(g: Generator) -> None:
    for level, n in zip(("Easy", "Medium", "Hard"), g.counts):
        state.setdefault(f"{g.key}_{level}", n)
    state.setdefault(f"{g.key}_topics", [])
    state.setdefault(f"{g.key}_seed", "")
    state.setdefault(f"{g.key}_title", g.word_title)
    state.setdefault(f"{g.key}_answers", False)

    show.heading(g.title, g.lead)
    if g.picker:
        g.picker()
    with st.container(key="desk"):
        left, right = st.columns([4, 8], gap="large")
        with left, st.container(key="controls"):
            request, place = _controls(g)
        asked = request is not None
        if not asked and not state.get(f"{g.key}_opened"):
            request = _first_request(g)
        state[f"{g.key}_opened"] = True
        with right, st.container(key="made"):
            if request:
                _make(g, request, place)
                if asked:
                    show.bring_into_view(".st-key-made")
            _results(g)


def _first_request(g: Generator) -> dict:
    """The page opens with questions made from its starting settings, so there is something to look at."""
    extra = g.more_values() if g.more_values else {}
    return {"counts": dict(zip(("Easy", "Medium", "Hard"), g.counts)), "topics": None, "seed": new_seed(), **extra}


def _controls(g: Generator):
    """The settings. Returns what to make, if the button was pressed and nothing is wrong, and a
    place for progress."""
    show.subheading("What to make")
    known = list(dict.fromkeys(row["topic"] for row in g.catalogue))
    topics = st.multiselect(g.topics_label, known, key=f"{g.key}_topics", **KEEP)
    counts = {}
    for level, column in zip(("Easy", "Medium", "Hard"), st.container(key="counts").columns(3, wrap=False, gap="small")):
        with column:
            counts[level] = st.number_input(level, 0, MOST, key=f"{g.key}_{level}", **KEEP)
    total = sum(counts.values())
    problems = []
    if not 1 <= total <= MOST:
        problems.append("Ask for at least one question." if not total else f"That is {total} questions. The most is {MOST} at once.")
        show.problem(problems[-1])
    extra = g.more() if g.more else {}
    if message := g.more_problem():
        problems.append(message)
        show.problem(message)
    text = st.text_input(
        "Seed (optional)", key=f"{g.key}_seed", help="The same seed with the same settings gives the same questions. Leave it blank for new ones.", **KEEP
    ).strip()
    if text and not (text.isascii() and text.isdigit() and len(text) <= 18):
        problems.append("The seed should be a whole number of up to 18 digits, or blank.")
        show.problem(problems[-1])
    with st.container(key="action"):
        row = st.container(key="action_row", horizontal=True, vertical_alignment="center")
        place = st.empty()
    with row:
        st.html(f"<p class='tally'>{show.count(total, 'question')}</p>", width="content")
        pressed = st.button("Make questions", type="primary", key=f"{g.key}_make")
    if pressed and problems:
        state[f"{g.key}_failed"] = problems
    elif pressed:
        return {"counts": counts, "topics": topics or None, "seed": int(text) if text else new_seed(), **extra}, place
    return None, place


def _make(g: Generator, request: dict, place) -> None:
    bar = place.progress(0.0, "Making questions")
    state.pop(f"{g.key}_failed", None)
    try:
        made = pools.make(g.source, request.pop("counts"), on_progress=lambda n, of: bar.progress(n / of, f"Making questions, {n} of {of}"), **request)
    except ValueError as error:
        state[f"{g.key}_failed"] = [str(error)]
    else:
        state[f"{g.key}_made"] = {"questions": made, "seed": request["seed"]}
        state.pop(f"{g.key}_sent", None)
        state.pop(f"{g.key}_page", None)
    place.empty()


def _results(g: Generator) -> None:
    if failed := state.pop(f"{g.key}_failed", None):
        show.note("No questions were made.", failed, "bad")
    made = state.get(f"{g.key}_made")
    if not made:
        _empty(g)
        return
    questions = made["questions"]
    show.subheading(show.count(len(questions), "question"), f"Made with seed {made['seed']}. Enter it with the same settings to get these questions again.")
    _downloads(g, questions)
    _browse(g, questions)
    with st.expander("Every kind of question it can make"):
        _kinds(g)


def _empty(g: Generator) -> None:
    show.note("Choose what to make, then press Make questions. They will appear here.")
    show.subheading("What it can ask")
    _kinds(g)


def _kinds(g: Generator) -> None:
    chosen, known = state[f"{g.key}_topics"], list(dict.fromkeys(r["topic"] for r in g.catalogue))
    order = ("Easy", "Medium", "Hard")
    rows = [[r["topic"], r["difficulty"], r["description"]] for r in sorted(g.catalogue, key=lambda r: (known.index(r["topic"]), order.index(r["difficulty"]))) if not chosen or r["topic"] in chosen]
    show.table(["Topic", "Difficulty", "The question"], rows, label="Kinds of question")


@st.fragment
def _downloads(g: Generator, questions: list[dict]) -> None:
    # split() also removes a pasted soft line break (\x0b), which Word files can't hold
    title = " ".join(st.text_input("Title on the Word file", key=f"{g.key}_title", **KEEP).split()) or g.word_title
    with st.container(horizontal=True, key="downloads"):
        for label, ending, save in g.exports:
            name = show.file_name(title, ending)
            download(label, name, lambda save=save: save(questions, title), key=f"{g.key}_{label}")
        if st.button("Send to question bank", key=f"{g.key}_send"):
            state[f"{g.key}_sent"] = _send(questions)
    if sent := state.get(f"{g.key}_sent"):
        show.note(**sent)


def _send(questions: list[dict]) -> dict:
    """Adds the questions to the bank, and says how that went."""
    try:
        added = storage.bank().add(questions)
    except AssemblerError as error:
        why = error.problems[0].message.split(": ", 1)[-1]
        return {"title": f"Nothing was added to the question bank, because the papers can't print these questions: {why}.", "kind": "bad"}
    parts = [f"{show.count(added.new, 'question')} added to the question bank."] if added.new else []
    if added.updated:
        parts.append(f"{show.count(added.updated, 'question')} in the question bank replaced with this version.")
    title = " ".join(parts) or "These questions are already in the question bank."
    return {"title": title, "kind": "good"}


@st.fragment
def _browse(g: Generator, questions: list[dict]) -> None:
    answers = st.toggle("Show answers", key=f"{g.key}_answers", **KEEP)
    pages = -(-len(questions) // AT_A_TIME)
    page = st.session_state.get(f"{g.key}_page", 1)
    first = (page - 1) * AT_A_TIME
    show.questions(questions[first : first + AT_A_TIME], answers=answers, first=first + 1, cards=g.cards)
    if pages > 1:
        st.pagination(pages, key=f"{g.key}_page")
