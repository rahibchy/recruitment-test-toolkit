"""The generators, wrapped so that the same request is only worked out once, and the names the app
gives to every place questions can come from."""

from __future__ import annotations

import threading
from collections import OrderedDict

import abstract_engine
import numerical_engine
from assembler import SUGGESTED_DIRECTIONS

from . import storage

NUMERICAL, ABSTRACT, BANK = "make:numerical", "make:abstract", "bank:"
CURRENCIES = ["$", "€", "£", "¥", "₹", "Tk", "{} kr"]
KEPT = 64  # requests remembered, for all sessions together

_made: OrderedDict[str, list[dict]] = OrderedDict()
_lock = threading.Lock()


def make(kind: str, counts: dict, *, topics=None, seed=None, exclude=(), on_progress=None, **options) -> list[dict]:
    """generate() of one of the two engines, remembering recent answers. Needs a seed to do so."""
    engine = numerical_engine if kind == NUMERICAL else abstract_engine
    key = repr((kind, sorted(counts.items()), sorted(topics or []), seed, tuple(exclude), sorted(options.items())))
    with _lock:
        if seed is not None and key in _made:
            _made.move_to_end(key)
            return list(_made[key])
    questions = engine.generate(counts, topics=topics, seed=seed, exclude=exclude, on_progress=on_progress, **options)
    with _lock:
        if seed is not None:
            _made[key] = questions
            while len(_made) > KEPT:
                _made.popitem(last=False)
    return list(questions)


def sources(also: str = "") -> list[str]:
    """Everywhere a section's questions can come from. `also` is kept in the list even if the bank
    no longer has that type."""
    found = [NUMERICAL, ABSTRACT, *(BANK + kind for kind in storage.bank_types())]
    return found if also in ("", *found) else [*found, also]


def label(source: str) -> str:
    if source == NUMERICAL:
        return "Numerical (newly made)"
    if source == ABSTRACT:
        return "Abstract reasoning (newly made)"
    return f"Question bank: {type_name(source.removeprefix(BANK))}"


def pool_name(source: str) -> str:
    """How messages name the source."""
    return {NUMERICAL: "numerical generator", ABSTRACT: "abstract reasoning generator"}.get(source, f"“{type_name(source.removeprefix(BANK))}” in the question bank")


def type_name(kind: str) -> str:
    """A question type as people write it: "critical-reasoning" is Critical reasoning."""
    words = kind.replace("-", " ").replace("_", " ").strip()
    return words[:1].upper() + words[1:]


def section_name(source: str) -> str:
    if source in (NUMERICAL, ABSTRACT):
        return "Numerical reasoning" if source == NUMERICAL else "Abstract reasoning"
    return type_name(source.removeprefix(BANK))


def directions(source: str) -> str:
    return SUGGESTED_DIRECTIONS.get(source.split(":", 1)[1], "")


def topics(source: str) -> list[str]:
    if source == NUMERICAL:
        return list(dict.fromkeys(row["topic"] for row in numerical_engine.catalogue()))
    if source == ABSTRACT:
        return list(abstract_engine.TOPICS)
    return sorted({q["topic"] for q in storage.bank_types().get(source.removeprefix(BANK), []) if q["topic"]})


def pool(source: str, currency: str, on_progress=None):
    """What the assembler takes questions from: a list, or a function that makes them."""
    if source.startswith(BANK):
        return storage.bank_types().get(source.removeprefix(BANK), [])
    options = {"currency": currency} if source == NUMERICAL else {}

    def generate(counts, *, topics=None, seed=None, exclude=(), on_progress=None):
        return make(source, counts, topics=topics, seed=seed, exclude=exclude, on_progress=report, **options)

    report = on_progress and (lambda done, total: on_progress(source, done, total))
    return generate


def currency_problem(text: str) -> str:
    """Why the numerical generator can't use this currency; "" when it can."""
    try:
        numerical_engine.generate({"Easy": 1}, topics=["Percents"], seed=1, currency=text or "")
    except ValueError as error:
        return str(error)
    return ""
