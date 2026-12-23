"""Analogies: the first figure changes into the second; which option does the third change into?

One to three changes are applied. The third figure differs from the first in at least two ways, so
the answer cannot be copied without working out the change."""
from __future__ import annotations

from ..checks import analogy_vector, element_diff
from ..distractors import analogy_candidates, choose_options
from ..model import FILLS, HARD_TO_READ_TURNED, POSITIONS, TYPE_SPECS, TYPES, Element, Figure, orientations
from ..render import figure_problems
from ..rules import GEOMETRIC, apply_sequence, as_tuples, from_tuples
from ..solvers import solve_analogy
from ..wording import explain_analogy
from .common import Reject, finish, search, solver_verdict

MAX_ATTEMPTS = 2000
KEEP_KINDS = 25          # attempts with one choice of changes before trying another
DRAWS = 60               # tries to draw one figure pair
ELEMENTS = {"Easy": (1, 3), "Medium": (2, 4), "Hard": (3, 5)}
# Which changes go together, and how often. A swap is hard to see when the whole figure also turns or
# flips, so those two are never combined; other pairs are left out because hardly any design with
# them passes the checks.
KINDS = {
    "Easy": {("geometric",): 5, ("invert",): 2, ("size",): 2, ("remove",): 1},
    "Medium": {("geometric", "invert"): 4, ("geometric", "size"): 3, ("geometric", "remove"): 3,
               ("geometric", "add"): 3, ("invert", "size"): 2, ("invert", "remove"): 2, ("invert", "add"): 2,
               ("size", "remove"): 1, ("size", "add"): 1, ("remove", "add"): 1, ("size", "swap"): 1},
    "Hard": {("geometric", "invert", "size"): 2, ("geometric", "invert", "remove"): 4,
             ("geometric", "invert", "add"): 2, ("geometric", "size", "remove"): 3,
             ("geometric", "size", "add"): 2, ("geometric", "remove", "add"): 4,
             ("invert", "size", "remove"): 2, ("invert", "remove", "add"): 3, ("invert", "swap", "remove"): 2,
             ("size", "swap", "remove"): 2, ("size", "remove", "add"): 1, ("swap", "remove", "add"): 2},
}
GEO_CHOICES = ("rotate90", "rotate180", "rotate270", "reflectLR", "reflectTB")


def _element(rng, t: str, position: str, crowded: bool) -> Element:
    spec = TYPE_SPECS[t]
    sizes = [s for s in spec.sizes if not (crowded and s == "large")]
    return Element(t, position, rng.choice(sizes), rng.choice(FILLS) if spec.fillable else None,
                   0 if t in HARD_TO_READ_TURNED else rng.choice(orientations(t)))


def _figure(rng, n: int, must=(), avoid=(), copies=()) -> Figure:
    """A random figure with one shape of each `must` kind; `copies` are shapes repeated with the same look."""
    must = tuple(t for t in must if t not in {e.type for e in copies})
    taken = {e.type for e in copies} | set(must) | set(avoid)
    n_new = n - len(copies) - len(must)
    types = list(must) + rng.sample([t for t in TYPES if t not in taken], n_new)
    positions = rng.sample(POSITIONS, n)
    out = [Element(e.type, p, e.size, e.fill, e.orientation) for e, p in zip(copies, positions)]
    return Figure(tuple(out + [_element(rng, t, p, n > 2) for t, p in zip(types, positions[len(copies):])]))


def _transforms(rng, kinds: tuple, A: Figure) -> tuple:
    types = [e.type for e in A.elements]
    out, left = [], list(types)
    for kind in kinds:
        if kind == "geometric":
            out.append((rng.choice(GEO_CHOICES), None))
        elif kind == "invert":
            out.append(("invert", None))
        elif kind == "size":
            out.append(("size", rng.choice((1, -1))))
        elif kind == "swap":
            pair = tuple(sorted(rng.sample(types, 2)))
            left = [t for t in types if t not in pair]
            out.append(("swap", pair))
        elif kind == "remove":
            if not left:
                raise Reject("design: nothing left to remove")
            out.append(("remove", ("type", rng.choice(left))))
        else:
            t = rng.choice([t for t in TYPES if t not in types])
            e = _element(rng, t, rng.choice(POSITIONS), True)
            out.append(("add", (e.type, e.position, e.size, e.fill, e.orientation)))
    return tuple(out)


def _apply(transforms, fig: Figure, name: str) -> Figure:
    out = apply_sequence(transforms, as_tuples(fig))
    if out is None:
        raise Reject(f"design: a transformation does not apply to {name}")
    try:
        result = from_tuples(out)
    except ValueError as exc:
        raise Reject(f"design: {name} would be invalid ({exc})")
    problems = figure_problems(result)
    if problems:
        raise Reject(f"layout: {name}: {problems[0]}")
    return result


def _first_pair(rng, difficulty: str, kinds: tuple) -> tuple:
    """A, the changes, and B, redrawn until every change can be applied and can be seen."""
    lo, hi = ELEMENTS[difficulty]
    hi -= "add" in kinds                               # room for the added shape
    lo = max(lo, 2 if {"invert", "remove", "swap"} & set(kinds) else 1)
    for _ in range(DRAWS):
        A = _figure(rng, rng.randint(lo, hi), avoid=HARD_TO_READ_TURNED if "geometric" in kinds else ())
        # Black turning white and white turning black must both be shown.
        if "invert" in kinds and not {"black", "white"} <= {e.fill for e in A.elements}:
            continue
        if figure_problems(A):
            continue
        try:
            transforms = _transforms(rng, kinds, A)
            return A, transforms, _apply(transforms, A, "B")
        except Reject:
            continue
    raise Reject("design: no first pair could be drawn")


def _second_pair(rng, difficulty: str, A: Figure, transforms: tuple) -> tuple[Figure, Figure]:
    """C and the answer."""
    lo, hi = ELEMENTS[difficulty]
    must = tuple(t for k, p in transforms if k == "swap" for t in p)
    # The shape that disappears looks the same in both pairs, so it is clear which one goes.
    copies = tuple(e for k, p in transforms if k == "remove" for e in A.elements if e.type == p[1])
    avoid = tuple(p[0] for k, p in transforms if k == "add")
    hi -= len(avoid)
    if any(k in GEOMETRIC for k, _ in transforms):
        avoid += HARD_TO_READ_TURNED
    lo = max(lo, len(must) + len(copies), 2 if copies else 1)
    for _ in range(DRAWS):
        C = _figure(rng, rng.randint(lo, hi), must, avoid, copies)
        if figure_problems(C):
            continue
        try:
            return C, _apply(transforms, C, "the answer")
        except Reject:
            continue
    raise Reject("design: no second pair could be drawn")


def _attempt(rng, difficulty: str, key_letter: str, kinds: tuple) -> dict:
    A, transforms, B = _first_pair(rng, difficulty, kinds)
    C, key = _second_pair(rng, difficulty, A, transforms)
    if element_diff(A, C) < 2:
        raise Reject("design: C is too close to A")
    for i in range(len(transforms)):               # every change must be needed
        rest = transforms[:i] + transforms[i + 1:]
        if apply_sequence(rest, as_tuples(A)) == as_tuples(B) or apply_sequence(rest, as_tuples(C)) == as_tuples(key):
            raise Reject(f"design: {transforms[i][0]} is not visible")
    solver_verdict(solve_analogy(A, B, C), key)
    stem = [A, B, C]
    cands = analogy_candidates(C, transforms, key, stem, pairs=difficulty != "Hard")
    wrong = choose_options(key, cands, difficulty, rng, vector_fn=analogy_vector, require_stem_copy=False)
    return finish("analogy", difficulty, key_letter, rng, stem=stem, key=key, wrong=wrong,
                  family="_".join(_family(transforms)), explanation=explain_analogy(transforms, key),
                  model={"transforms": [[k, list(p) if isinstance(p, tuple) else p] for k, p in transforms]})


def _family(transforms) -> list[str]:
    turns = {k: "turn" if k.startswith("rotate") else "mirror" for k in GEO_CHOICES}
    return [turns.get(k, k) for k, _ in transforms]


def build_analogy(seed: int, difficulty: str, key_letter: str) -> dict:
    kinds = ()

    def attempt(rng, number):
        nonlocal kinds
        if number % KEEP_KINDS == 1:
            kinds = rng.choices(list(KINDS[difficulty]), list(KINDS[difficulty].values()))[0]
        return _attempt(rng, difficulty, key_letter, kinds)
    return search(attempt, seed, MAX_ATTEMPTS)
