"""Choosing four wrong options, so that the length of an option tells the reader nothing."""
from __future__ import annotations

from itertools import combinations

from ..core import plain


def cap(text: str) -> str:
    return text[0].upper() + text[1:]


def pick_four(rng, answer: str, pool: list, must: list = ()) -> list | None:
    """Four of the (text, why) pairs in pool, with all of `must` among them. A place for the answer in the order of length is
    drawn first, and then a choice that comes closest to it. None if there are too few."""
    must = list(must)
    others = [w for w in pool if w not in must]
    if len(must) + len(others) < 4 or len(must) > 4:
        return None
    longer_wanted = rng.randrange(5)
    size = len(plain(answer))
    choices = [must + list(c) for c in combinations(others, 4 - len(must))]
    rng.shuffle(choices)
    return min(choices, key=lambda c: abs(sum(len(plain(text)) > size for text, _ in c) - longer_wanted))
