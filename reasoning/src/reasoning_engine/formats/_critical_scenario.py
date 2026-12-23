"""The shape of the written scenarios. Each kind serves several types of question."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    """An argument with one gap, and statements sorted by what they do to it.

    A statement is (text, why). Each text can stand alone, or follow "whether" or "the possibility that".
    """

    id: str
    schema: str      # the kind of gap, a key of _critical_flaws.FLAWS
    who: str         # "The council concludes"
    facts: str       # the evidence, in whole sentences
    claim: str       # the conclusion, as a clause that can follow "that"
    gap: str         # one sentence: what the argument leaves open
    assume: tuple    # a condition the conclusion needs; `why` says what happens if it is false
    strong: tuple    # goes further than the argument needs, but points the same way
    help: tuple      # makes the conclusion more likely, though the argument could do without it
    hurt: tuple      # makes the conclusion less likely
    ask: str         # the question to settle, as a clause that can follow "Whether"
    repeat: str      # says again what the evidence has already said
    neutral: list    # four statements on the subject of the argument that make no difference to it, whether true or false


@dataclass(frozen=True)
class Puzzle:
    """Two facts that seem not to fit together."""

    id: str
    level: str
    facts: str       # the situation, ending with the surprising fact
    clash: str       # what needs to be explained, as a noun phrase
    keys: list       # (text, why): statements that explain it; a question uses one
    wrong: list      # (text, why): five that explain no part of it


@dataclass(frozen=True)
class Completion:
    """A sound argument whose last words are missing."""

    id: str
    level: str
    text: str        # the argument, ending just before the blank
    answer: tuple    # (text, why)
    wrong: list      # (text, why): five that do not follow
