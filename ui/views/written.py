"""The English and Reasoning pages: one generator for each type of question, chosen at the top."""

from __future__ import annotations

import english_engine
import reasoning_engine
import streamlit as st

from .. import show
from ..generator import KEEP, Generator
from ..generator import render as render_generator

LEADS = {
    "error-identification": "Find the part of the sentence that is wrong, or say that nothing is.",
    "sentence-correction": "Choose the best wording for the underlined part of a sentence.",
    "sentence-completion": "Choose the word or pair of words that the rest of the sentence calls for.",
    "rhetorical-synthesis": "Choose the sentence that uses a set of notes to reach a stated goal.",
    "reading-comprehension": "A short passage with one question about what it says or implies.",
    "critical-reasoning": "Short arguments to complete, test, strengthen or weaken, and facts to draw a conclusion from.",
    "logic-puzzles": "Orders, groups and matches to work out. Every possible arrangement is checked to confirm that only one answer is right.",
}


def _page(engine, key: str, title: str) -> None:
    state = st.session_state
    kinds = list(engine.FORMATS)
    if state.setdefault(f"{key}_kind", kinds[0]) not in kinds:
        state[f"{key}_kind"] = kinds[0]

    def picker() -> None:
        with st.container(key="kind"):
            st.segmented_control(
                "Type of question", kinds, format_func=lambda k: engine.FORMATS[k].name, key=f"{key}_kind", label_visibility="collapsed", required=True, **KEEP
            )

    kind = state[f"{key}_kind"]
    name = f"{engine.FORMATS[kind].name} questions"
    render_generator(
        Generator(
            key=f"{key}{kinds.index(kind)}",
            source=f"make:{kind}",
            title=title,
            lead=LEADS[kind],
            topics_label="Topics (blank means all)",
            catalogue=engine.catalogue(kind),
            word_title=name,
            counts=(2, 4, 2),
            exports=[
                ("Word", ".docx", lambda qs, title: show.as_bytes(lambda out: engine.to_docx(qs, out, title=title))),
                ("CSV", ".csv", lambda qs, title: show.as_bytes(engine.to_csv, qs)),
                ("JSON", ".json", lambda qs, title: show.as_bytes(engine.to_json, qs)),
            ],
            picker=picker,
        )
    )


def english() -> None:
    _page(english_engine, "e", "English questions")


def reasoning() -> None:
    _page(reasoning_engine, "r", "Reasoning questions")
