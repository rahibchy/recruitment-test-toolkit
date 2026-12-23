"""What the four builders share: the retry loop and the final assembly of a question record."""
from __future__ import annotations

import random

from ..checks import LETTERS, check_item, failed_checks


class Reject(Exception):
    """A design that cannot be used; the builder draws another."""


def search(attempt, seed: int, tries: int) -> dict:
    """Call attempt(rng, number) until a design passes every check. Same seed, same question."""
    rng = random.Random(seed)
    for number in range(1, tries + 1):
        try:
            return attempt(rng, number)
        except Reject:
            continue
    raise RuntimeError(f"nothing passed the checks in {tries} attempts")


def solver_verdict(sol: dict, key):
    """Reject the design unless the solver, seeing only the question figures, finds the same answer."""
    if sol["prediction"] is None or sol["prediction"].canonical() != key.canonical():
        raise Reject(f"alternative rule: {(sol['ambiguous'] + sol['unexplained'] + ['solver disagrees'])[0]}")


def finish(fmt: str, difficulty: str, key_letter: str, rng, *, model: dict, stem, key, wrong, family: str,
           explanation: str) -> dict:
    """Place the key at its letter, write the record and run every check on it."""
    if wrong is None:
        raise Reject("options: no set of four passes the balance rules")
    rng.shuffle(wrong)
    k = LETTERS.index(key_letter)
    order = wrong[:k] + [None] + wrong[k:]
    rec = {"format": fmt, "difficulty": difficulty, "family": family, "model": model,
           "stem": [None if f is None else f.to_dict() for f in stem],
           "options": [(key if c is None else c.figure).to_dict() for c in order],
           "key": key_letter, "explanation": explanation,
           "why": {LETTERS[i]: c.text for i, c in enumerate(order) if c is not None},
           "dcodes": {LETTERS[i]: c.code for i, c in enumerate(order) if c is not None}}
    res = check_item(rec)
    if not res["passed"]:
        raise Reject("checks: " + ", ".join(failed_checks(res)))
    return rec
