"""The generators, wrapped so that the same request is only worked out once, and the names the app
gives to every place questions can come from."""

from __future__ import annotations

import threading
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

import abstract_engine
import english_engine
import numerical_engine
import reasoning_engine
from assembler import SUGGESTED_DIRECTIONS

from . import storage



@dataclass(frozen=True)
class Maker:
    """One generator: what it makes and the names it goes by."""

    name: str  # in lists and messages
    section: str  # the usual name of a section filled from it
    generate: Callable
    catalogue: Callable[[], list[dict]]


NUMERICAL, ABSTRACT, BANK = "make:numerical", "make:abstract", "bank:"
MAKERS: dict[str, Maker] = {
    NUMERICAL: Maker("Numerical", "Numerical reasoning", numerical_engine.generate, numerical_engine.catalogue),
    **{
        f"make:{kind}": Maker(form.name, form.name, partial(engine.generate, format=kind), partial(engine.catalogue, kind))
        for engine in (english_engine, reasoning_engine)
        for kind, form in engine.FORMATS.items()
    },
    ABSTRACT: Maker("Abstract reasoning", "Abstract reasoning", abstract_engine.generate, abstract_engine.catalogue),
}
CURRENCIES = ["$", "€", "£", "¥", "₹", "Tk", "{} kr"]
KEPT = 64  # requests remembered, for all sessions together

_made: OrderedDict[str, list[dict]] = OrderedDict()
_lock = threading.Lock()


def make(kind: str, counts: dict, *, topics=None, seed=None, exclude=(), on_progress=None, **options) -> list[dict]:
    """generate() of one of the engines, remembering recent answers. Needs a seed to do so."""
    key = repr((kind, sorted(counts.items()), sorted(topics or []), seed, tuple(exclude), sorted(options.items())))
    with _lock:
        if seed is not None and key in _made:
            _made.move_to_end(key)
            return list(_made[key])
    questions = MAKERS[kind].generate(counts, topics=topics, seed=seed, exclude=exclude, on_progress=on_progress, **options)
    with _lock:
        if seed is not None:
            _made[key] = questions
            while len(_made) > KEPT:
                _made.popitem(last=False)
    return list(questions)


def sources(also: str = "") -> list[str]:
    """Everywhere a section's questions can come from. `also` is kept in the list even if the bank
    no longer has that type."""
    found = [*MAKERS, *(BANK + kind for kind in storage.bank_types())]
    return found if also in ("", *found) else [*found, also]


def label(source: str) -> str:
    if source in MAKERS:
        return f"{MAKERS[source].name} (newly made)"
    return f"Question bank: {type_name(source.removeprefix(BANK))}"


def pool_name(source: str) -> str:
    """How messages name the source."""
    if source in MAKERS:
        return f"{MAKERS[source].name.lower()} generator"
    return f"“{type_name(source.removeprefix(BANK))}” in the question bank"


def type_name(kind: str) -> str:
    """A question type as people write it: "critical-reasoning" is Critical reasoning."""
    words = kind.replace("-", " ").replace("_", " ").strip()
    return words[:1].upper() + words[1:]


def section_name(source: str) -> str:
    if source in MAKERS:
        return MAKERS[source].section
    return type_name(source.removeprefix(BANK))


def directions(source: str) -> str:
    return SUGGESTED_DIRECTIONS.get(source.split(":", 1)[1], "")


def topics(source: str) -> list[str]:
    if source in MAKERS:
        return list(dict.fromkeys(row["topic"] for row in MAKERS[source].catalogue()))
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
