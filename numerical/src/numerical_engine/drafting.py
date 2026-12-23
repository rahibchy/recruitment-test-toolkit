"""What a template is, and how its answer and mistakes become five options."""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from fractions import Fraction as F

from .text import Money, decimals_ok, num, round_to

LABELS = "ABCDE"
DIFFICULTIES = ("Easy", "Medium", "Hard")
REDRAWS = 12            # choices of wrong options tried before accepting one where the answer looks different

# Most decimal places an answer may have, by kind. Kinds not listed here are exact.
PLACES = {"money": 0, "int": 0, "num": 2, "pct": 1, "profit": 1, "change": 1, "pi": 2}
KINDS = {*PLACES, "frac", "ratio", "text"}


@dataclass(frozen=True)
class Template:
    id: str
    topic: str
    difficulty: str
    description: str
    build: Callable


def template(id: str, topic: str, difficulty: str, description: str):
    """Mark a function as a question template. See the README for an example."""
    if difficulty not in DIFFICULTIES:
        raise ValueError(f"{id}: difficulty must be one of {', '.join(DIFFICULTIES)}")

    def wrap(build):
        return Template(id, topic, difficulty, description, build)

    return wrap


@dataclass(frozen=True)
class Table:
    rows: list


@dataclass
class Raw:
    """What a template hands back: the question before its options are chosen."""

    stem: list            # strings and Tables, in order
    answer: object
    kind: str             # how values are printed, see show()
    wrong: list           # (value, the mistake that leads to it)
    working: str = ""
    unit: str = ""
    negative_ok: bool = False
    top: object = None    # every option must be below this


@dataclass
class Draft:
    """Passed to a template while it builds one question.

    The template first draws its numbers, then calls fix() with them. Every later choice (names,
    wording, which mistakes to offer) comes from pick(), which depends only on those numbers. So one
    set of numbers always gives the same question, the same options and the same ID.
    """

    template_id: str
    money: Money
    seed: str = field(default="", init=False)
    choices: random.Random = field(default=None, init=False, repr=False)

    def fix(self, **numbers) -> None:
        self.seed = self.template_id + "|" + json.dumps(numbers, sort_keys=True, default=str)
        self.choices = random.Random(self.seed)

    def pick(self, options):
        return self.choices.choice(options)

    @property
    def question_id(self) -> str:
        return "NUM-" + hashlib.sha256(self.seed.encode()).hexdigest()[:8].upper()


# ------------------------------------------------------------------ printing values
def show(value, kind: str, unit: str, money: Money) -> str:
    """The text printed in an option."""
    if kind == "text":
        return value
    if kind == "ratio":
        return f"{value[0]} : {value[1]}"
    value = F(value)
    if kind == "money":
        return money(value)
    if kind == "frac":
        return str(value)
    if kind == "pi":
        return "π" if value == 1 else num(value) + "π"
    if kind == "pct":
        return num(value) + "%"
    if kind in ("profit", "change"):
        up, down, none = (("Profit of", "Loss of", "No profit or loss") if kind == "profit"
                          else ("Increase of", "Decrease of", "No change"))
        return none if value == 0 else f"{up if value > 0 else down} {num(abs(value))}%"
    if unit and value == 1:
        unit = unit.removesuffix("s")
    return num(value) + (f" {unit}" if unit else "")


def size(value, kind: str) -> F:
    return F(value[0], value[1]) if kind == "ratio" else F(value)


def answer_is_clean(raw: Raw) -> bool:
    if raw.kind in ("text", "ratio"):
        return True
    if raw.kind == "frac":
        return F(raw.answer).denominator <= 100
    return decimals_ok(raw.answer, PLACES[raw.kind])


# ------------------------------------------------------------------ choosing the options
def choose_options(raw: Raw, draft: Draft):
    """Return (option texts, key label, {label: mistake}), or None if four usable mistakes are missing.

    Numbers are listed from smallest to largest, so the letter of the key depends on how many of the
    chosen mistakes are smaller than the answer.
    """
    money, kind = draft.money, raw.kind
    answer_text = show(raw.answer, kind, raw.unit, money)
    pool, seen = [], {answer_text}
    for value, mistake in raw.wrong:
        value = _presentable(value, raw)
        if value is None:
            continue
        text = show(value, kind, raw.unit, money)
        if text not in seen:
            seen.add(text)
            pool.append((value, text, mistake))
    if len(pool) < 4:
        return None

    target = draft.choices.randrange(5)
    if kind == "text":
        chosen = draft.choices.sample(pool, 4)
        chosen.insert(target, (raw.answer, answer_text, None))
    else:
        answer = size(raw.answer, kind)
        # Prefer mistakes within a factor of 12 of the answer: a wildly different size is easy to rule out.
        near = [p for p in pool if answer == 0 or F(1, 12) <= abs(size(p[0], kind) / answer) <= 12]
        chosen = _around(near, answer, answer_text, kind, target, draft) or _around(pool, answer, answer_text, kind, target, draft)
        chosen.append((raw.answer, answer_text, None))
        chosen.sort(key=lambda p: size(p[0], kind))
    texts = [text for _, text, _ in chosen]
    key = LABELS[[mistake for _, _, mistake in chosen].index(None)]
    return texts, key, {label: m for label, (_, _, m) in zip(LABELS, chosen) if m is not None}


def _presentable(value, raw: Raw):
    """Round a wrong value the way the answer is printed; None if it would look out of place."""
    if raw.kind == "text":
        return value
    if raw.kind == "ratio":
        a, b = value
        if a <= 0 or b <= 0:
            return None
        g = math.gcd(a, b)
        return a // g, b // g
    value = F(value)
    if raw.kind == "frac":
        if value.denominator > 900:
            return None
    else:
        # No more decimals than the answer has, so the answer is never the only round number.
        places = next(p for p in range(PLACES[raw.kind] + 1) if decimals_ok(raw.answer, p))
        value = round_to(value, places)
    if raw.top is not None and value >= raw.top:
        return None
    if value <= 0 and not raw.negative_ok and raw.kind not in ("profit", "change"):
        return None
    return value


def _around(pool, answer, answer_text, kind, target, draft: Draft):
    """Four of the pool, with as close to `target` of them below the answer as possible."""
    below = [p for p in pool if size(p[0], kind) < answer]
    above = [p for p in pool if size(p[0], kind) > answer]
    for k in sorted(range(5), key=lambda k: abs(k - target)):
        if len(below) >= k and len(above) >= 4 - k:
            for _ in range(REDRAWS):
                chosen = draft.choices.sample(below, k) + draft.choices.sample(above, 4 - k)
                if not _looks_different(answer_text, [text for _, text, _ in chosen]):
                    break
            return chosen
    return None


def _roundness(text: str) -> int:
    """How round a printed number looks: zeros at its end, or minus its decimal places."""
    figures = re.sub(r"[^\d.]", "", text)
    if "." in figures:
        return -len(figures.split(".")[1])
    return len(figures) - len(figures.rstrip("0"))


def _looks_different(answer: str, others: list[str]) -> bool:
    """True if the answer is rounder than every wrong option, or less round than every one. Either would
    let someone pick it out without working anything out."""
    own, rest = _roundness(answer), [_roundness(text) for text in others]
    return own > max(rest) or own < min(rest)
