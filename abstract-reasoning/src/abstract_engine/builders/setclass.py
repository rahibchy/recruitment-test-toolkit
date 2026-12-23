"""Set classification: which option belongs to Set A?

Set A and Set B show six figures each. Set A follows a rule that no figure in Set B follows, and
everything else varies. When the rule is an exact number, Set B shows several other numbers, so that
"more than two" or "an odd number" does not separate the sets as well. The question is dropped if
any other property also separates the sets but points to another option."""
from __future__ import annotations

from ..checks import defining_attributes, set_vector
from ..distractors import choose_options, set_candidates
from ..model import FILLS, POSITIONS, Element, Figure
from ..render import figure_problems
from ..rules import SET_SHAPES, property_holds
from ..solvers import common_properties, separating_properties
from ..wording import explain_set
from .common import Reject, finish, search

MAX_ATTEMPTS = 2000
SHAPES_PER_FIGURE = {"Easy": (1, 4), "Medium": (2, 4), "Hard": (2, 5)}
_LR = [("TL", "TR"), ("L", "R"), ("BL", "BR")]
_CENTRE = ["T", "C", "B"]


def _pairs(rng, level: str) -> tuple[str, str]:
    if level == "Easy":
        a = rng.choice((1, 2, 3))
        return f"count={a}", f"count!={a}"
    if level == "Medium":
        if rng.random() < 0.5:
            a = rng.choice((0, 1, 2, 3))
            return f"black={a}", f"black!={a}"
        # "contains X" against "contains Y" is never unique: "contains no Y" separates the sets too,
        # and a figure with neither shape would then belong to Set A. Pair it with a number instead,
        # one that leaves Set A figures on both sides of it.
        return f"has:{rng.choice(SET_SHAPES)}", rng.choice(("count=2", "black=1"))
    kind = rng.choice(("balance", "balance", "corners", "relational"))
    if kind == "balance":
        return ("black=white", rng.choice(("black>white", "white>black")))
    if kind == "corners":
        a = rng.randrange(7, 15)
        return f"corners={a}", f"corners!={a}"
    # Relational rule for Set A against a simple rule for Set B, so a wrong option that fits Set B is
    # within two edits of the key.
    return ("nested", "same_fill") if rng.random() < 0.5 else ("sym_lr", f"count={rng.randint(3, 4)}")


def _element(rng, position: str, size=None) -> Element:
    return Element(rng.choice(SET_SHAPES), position, size or rng.choice(("small", "medium")), rng.choice(FILLS))


def _figure(rng, lo: int, hi: int, nested: bool = False, symmetric: bool = False) -> Figure:
    if symmetric:
        els = []
        for a, b in rng.sample(_LR, rng.randint(1, 2)):
            e = _element(rng, a)
            els += [e, Element(e.type, b, e.size, e.fill)]
        for p in rng.sample(_CENTRE, rng.randint(0, 2)):
            els.append(_element(rng, p))
        return Figure(tuple(els))
    n = rng.randint(lo, hi)
    positions = rng.sample(POSITIONS, n)
    # Occasional large shapes, so "has a large shape" does not become a second rule of nested sets.
    els = [_element(rng, p, "large" if n <= 3 and rng.random() < 0.15 else None) for p in positions]
    if nested:
        i = rng.randrange(n)
        p = positions[i]
        box = rng.choice(("circle", "square"))
        outer = rng.choice(("white", "grey"))
        inner_type = rng.choice(("circle", "diamond") if box == "circle"
                                else ("circle", "diamond", "square", "triangle"))
        inner = rng.choice([f for f in FILLS if f != outer])
        els[i] = Element(box, p, "large", outer)
        els.append(Element(inner_type, p, "small", inner))
    return Figure(tuple(els))


def _sample(rng, want: str, avoid: str, lo: int, hi: int, tries: int = 600, extra=()) -> Figure:
    for _ in range(tries):
        fig = _figure(rng, lo, hi, nested=want == "nested" and rng.random() < 0.95,
                      symmetric=want == "sym_lr" and rng.random() < 0.95)
        if (property_holds(want, fig) and not property_holds(avoid, fig) and all(property_holds(q, fig) for q in extra)
                and not figure_problems(fig)):
            return fig
    raise Reject(f"design: could not draw a figure with {want} and not {avoid}")


def _attempt(rng, level: str, key_letter: str) -> dict:
    pa, pb = _pairs(rng, level)
    lo, hi = SHAPES_PER_FIGURE[level]
    lo_a = 1 if pb == "count=2" else lo                  # so that Set A has figures with fewer shapes too
    set_a = [_sample(rng, pa, pb, lo_a, hi) for _ in range(6)]
    if pa == "black=white" and sum(property_holds("black=0", f) for f in set_a) > 1:
        raise Reject("design: too many Set A figures have no black and no white shapes")
    set_b = [_sample(rng, pb, pa, lo, hi) for _ in range(6)]
    sep = separating_properties(set_a, set_b)
    if pa not in sep:
        raise Reject("design: Set A's rule does not separate the sets")
    stem = set_a + set_b
    stem_keys = {f.canonical() for f in stem}
    key = None
    shared = [q for q in common_properties(set_a) if q != pa]
    for _ in range(40):
        fig = _sample(rng, pa, pb, lo, hi, extra=shared)
        if fig.canonical() not in stem_keys:
            key = fig
            break
    if key is None:
        raise Reject("design: no new key satisfies every separating property")
    set_a_types = [e.type for f in set_a for e in f.elements]
    cands = [c for c in set_candidates(key, pa, pb, sep, set_a_types, rng) if c.figure.canonical() not in stem_keys]
    required = (lambda c: c.codes == ("D08",), lambda c: c.codes == ("D09",))
    wrong = choose_options(key, cands, level, rng, vector_fn=set_vector, require_stem_copy=False,
                           required=required[:1] if "!=" in pb else required,
                           medium_one_rule=False, defining=defining_attributes(pa))
    return finish("setclass", level, key_letter, rng, stem=stem, key=key, wrong=wrong, family=_family(pa, pb),
                  model={"prop_a": pa, "prop_b": pb}, explanation=explain_set(pa, pb, key))


def _family(pa: str, pb: str) -> str:
    if pa.startswith("has:"):
        return "contains_vs_" + pb.split("=")[0]
    if pa == "black=white":
        return "black_equals_white"
    return {"sym_lr": "symmetry", "nested": "inside"}.get(pa, pa.split("=")[0])


def build_setclass(seed: int, difficulty: str, key_letter: str) -> dict:
    return search(lambda rng, _n: _attempt(rng, difficulty, key_letter), seed, MAX_ATTEMPTS)
