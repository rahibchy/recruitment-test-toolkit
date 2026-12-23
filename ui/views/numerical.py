"""The numerical question generator on its own."""

from __future__ import annotations

import streamlit as st
from numerical_engine import catalogue, to_csv, to_docx, to_json

from .. import pools, show
from ..generator import Generator
from ..generator import render as render_generator
from .build import currency_field


def _currency() -> dict:
    st.session_state.setdefault("n_currency", "$")
    currency_field("n_currency")
    return {"currency": st.session_state.n_currency or ""}


def render() -> None:
    render_generator(
        Generator(
            key="n",
            source=pools.NUMERICAL,
            title="Numerical questions",
            lead="Python picks the numbers and works out the answer. Each wrong option is the result of a common mistake.",
            topics_label="Topics (blank means all)",
            catalogue=catalogue(),
            word_title="Numerical reasoning questions",
            counts=(4, 6, 2),
            exports=[
                ("Word", ".docx", lambda qs, title: show.as_bytes(lambda out: to_docx(qs, out, title=title))),
                ("CSV", ".csv", lambda qs, title: show.as_bytes(to_csv, qs)),
                ("JSON", ".json", lambda qs, title: show.as_bytes(to_json, qs)),
            ],
            more=_currency,
            more_values=lambda: {"currency": st.session_state.n_currency},
            more_problem=lambda: pools.currency_problem(st.session_state.n_currency),
        )
    )
