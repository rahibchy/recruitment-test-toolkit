"""Solvers that work out the answer from the question figures alone.

A solver never sees the rule model a question was built from. It tries every rule in the catalogue
on the figures a test taker sees and returns an answer only if all the rules that fit agree on it.
If two fitting rules lead to different answers, the question is ambiguous and is thrown away, even
when the second answer is not among the options.
"""
from __future__ import annotations

from functools import lru_cache
from itertools import combinations, permutations

from .model import ATTRS, FILLS, HARD_TO_READ_TURNED, MAX_COUNT, POSITIONS, SIZES, TRACKS, TYPE_SPECS, Element, Figure
from .rules import (
    GEOMETRIC,
    apply_transform,
    as_tuples,
    cell_figure,
    from_tuples,
    ordinal_step,
    property_holds,
    property_library,
)

# ---------------------------------------------------------------- series

def by_type(fig: Figure) -> dict[str, Element] | None:
    """Elements keyed by type; None if a type repeats (then elements cannot be followed)."""
    out = {}
    for e in fig.elements:
        if e.type in out:
            return None
        out[e.type] = e
    return out


def _groups(n: int, k: int, phase: int):
    return [(i + phase) // k for i in range(n)]


def _compress(seq, k, phase):
    """Collapse a sequence into one value per group of k frames; None if a group is not constant."""
    comp = {}
    for g, v in zip(_groups(len(seq), k, phase), seq):
        if comp.setdefault(g, v) != v:
            return None
    return [comp[g] for g in range(max(comp) + 1)]


def _cycle_hypotheses(comp, j):
    for p in range(1, len(comp)):
        if all(comp[i] == comp[i - p] for i in range(p, len(comp))):
            yield f"repeats every {p}", comp[j - p] if j >= len(comp) else comp[j]


def _arith(comp, j, name, index_of, value_of, steps, modulus=None):
    """Arithmetic step hypotheses on an indexed domain (with wrap-around if modulus is given)."""
    idx = [index_of(v) for v in comp]
    if None in idx or len(comp) < 3:
        return
    for d in steps:
        def at(n):
            x = idx[0] + d * n
            return x % modulus if modulus else x
        if all(at(n) == idx[n] for n in range(len(comp))):
            yield f"{name} {d:+d}", value_of(at(j))


def _growing(seq, name, index_of, value_of, modulus):
    """Steps that get longer (or shorter) by the same amount each time: 1, 2, 3, 4 places. Five values are
    needed; with fewer, almost anything would fit."""
    idx = [index_of(v) for v in seq]
    if len(seq) < 5 or None in idx:
        return
    steps = [(b - a) % modulus for a, b in zip(idx, idx[1:])]
    growth = {(b - a) % modulus for a, b in zip(steps, steps[1:])}
    if len(growth) == 1 and growth != {0}:
        yield f"{name} growing", value_of((idx[-1] + steps[-1] + growth.pop()) % modulus)


def _hypotheses(etype: str, attr: str, seq: list):
    """All catalogue rules that fit a stem sequence, with the value each predicts for the next frame."""
    n = len(seq)
    for k in (1, 2):
        for phase in range(k):
            comp = _compress(seq, k, phase)
            if comp is None:
                continue
            j = (n + phase) // k                       # group of the next frame
            tag = "" if k == 1 else f" (every 2, phase {phase})"
            for desc, v in _cycle_hypotheses(comp, j):
                yield desc + tag, v
            if attr == "orientation" and None not in comp:
                period = TYPE_SPECS[etype].period
                m = period // 45
                yield from ((d + tag, v) for d, v in _arith(
                    comp, j, "turn 45x", lambda v: v // 45 if v % 45 == 0 else None,
                    lambda x: x * 45, range(1, m), modulus=m))
                if k == 1:
                    yield from _growing(comp, "turn", lambda v: v // 45 if v % 45 == 0 else None, lambda x: x * 45, m)
            elif attr == "position":
                for tname, track in TRACKS.items():
                    yield from ((f"{tname} " + d + tag, v) for d, v in _arith(
                        comp, j, "step", lambda v: track.index(v) if v in track else None,
                        lambda x: track[x], range(1, len(track)), modulus=len(track)))
                    if k == 1:
                        yield from _growing(comp, tname, lambda v: track.index(v) if v in track else None,
                                            lambda x: track[x], len(track))
            elif attr == "count":
                yield from ((d + tag, v) for d, v in _arith(
                    comp, j, "count", lambda v: v, lambda x: x, (-2, -1, 1, 2)))
            elif attr in ("size", "fill"):
                domain = SIZES if attr == "size" else FILLS
                yield from ((d + tag, v) for d, v in _arith(
                    comp, j, f"{attr} ladder", lambda v: domain.index(v) if v in domain else None,
                    lambda x: domain[x] if 0 <= x < len(domain) else None, (-1, 1)))


def _valid(etype: str, attr: str, value) -> bool:
    if value is None:
        return attr == "fill" and not TYPE_SPECS[etype].fillable
    if attr == "count":
        return 1 <= value <= MAX_COUNT
    return True


def solve(stem: list[Figure]) -> dict:
    """Predict the next figure from the stem pictures alone."""
    frames = [by_type(f) for f in stem]
    types = list(frames[0] or {})
    if any(f is None or list(f) != types for f in frames):
        return {"prediction": None, "ambiguous": [], "unexplained": ["elements cannot be followed across frames"]}
    ambiguous, unexplained, elements = [], [], []
    for t in types:
        attrs = {}
        for a in ATTRS:
            seq = [f[t].to_dict()[a] for f in frames]
            hyps = [(d, v) for d, v in _hypotheses(t, a, seq) if _valid(t, a, v)]
            preds = sorted({repr(v) for _, v in hyps})
            if not hyps:
                unexplained.append(f"{t} {a}: no catalogue rule fits {seq}")
            elif len(preds) > 1:
                ambiguous.append({"element": t, "attr": a, "sequence": seq,
                                  "predictions": {d: v for d, v in hyps}})
            else:
                attrs[a] = hyps[0][1]
        if len(attrs) == len(ATTRS):
            try:
                elements.append(Element(t, **attrs))
            except ValueError as exc:
                unexplained.append(f"{t}: predicted element is invalid ({exc})")
    ok = not ambiguous and not unexplained and len(elements) == len(types)
    if ok:
        ambiguous = broken_links(frames, dict(zip(types, elements)))
        ok = not ambiguous
    return {"prediction": Figure(tuple(elements)) if ok else None,
            "ambiguous": ambiguous, "unexplained": unexplained}


# ---------------------------------------------------------------- links between two shapes
#
# "The arrow always points at the circle" says as much about the next figure as "the arrow turns 45°". If a
# link holds in every figure shown but not in the figure the single rules lead to, there are two answers.

def _xy(e: Element) -> tuple[int, int]:
    i = POSITIONS.index(e.position)
    return i % 3, i // 3


def pointing(x: Element, y: Element) -> str | None:
    """Whether x points straight at y, straight away from it, or neither. Only lines through both count."""
    if TYPE_SPECS[x.type].rotation_step is None or x.type in HARD_TO_READ_TURNED:
        return None
    (x0, y0), (x1, y1) = _xy(x), _xy(y)
    dx, dy = x1 - x0, y1 - y0
    if (dx, dy) == (0, 0) or (dx and dy and abs(dx) != abs(dy)):
        return None
    to_y = {(0, -1): 0, (1, -1): 45, (1, 0): 90, (1, 1): 135, (0, 1): 180, (-1, 1): 225, (-1, 0): 270, (-1, -1): 315}[
        (dx > 0) - (dx < 0), (dy > 0) - (dy < 0)]
    period = TYPE_SPECS[x.type].period
    if (x.orientation - to_y) % period == 0:
        return "at"
    return "away" if (x.orientation - to_y) % period == 180 else None


def _facing(name: str):
    move = GEOMETRIC[name][0]

    def link(x, y):
        (x0, y0), (x1, y1) = _xy(x), _xy(y)
        return True if move(x0 - 1, y0 - 1) == (x1 - 1, y1 - 1) else None
    return link


def _offset(x, y):
    (x0, y0), (x1, y1) = _xy(x), _xy(y)
    return x1 - x0, y1 - y0


def _places_apart(x, y):
    ring = TRACKS["ring8"]
    return (ring.index(y.position) - ring.index(x.position)) % 8 if "C" not in (x.position, y.position) else None


def _turns(e: Element) -> bool:
    return TYPE_SPECS[e.type].rotation_step is not None and e.type not in HARD_TO_READ_TURNED


def _angle_between(x, y):
    period = min(TYPE_SPECS[x.type].period, TYPE_SPECS[y.type].period)
    return (y.orientation - x.orientation) % period if _turns(x) and _turns(y) else None


def _mirrored_angle(x, y):
    period = min(TYPE_SPECS[x.type].period, TYPE_SPECS[y.type].period)
    return (y.orientation + x.orientation) % period if _turns(x) and _turns(y) else None


def _shades(x, y):
    if x.fill is None or y.fill is None:
        return None
    return "same" if x.fill == y.fill else "opposite" if {x.fill, y.fill} == {"black", "white"} else None


# Each gives a value for a pair of shapes, or None. A link holds if the value is the same in every figure.
LINKS = {
    "one points at or away from the other": pointing,
    "they are opposite each other": _facing("rotate180"),
    "they are mirrored left to right": _facing("reflectLR"),
    "they are mirrored top to bottom": _facing("reflectTB"),
    "they are mirrored along a diagonal": _facing("reflectD1"),
    "they are mirrored along the other diagonal": _facing("reflectD2"),
    "one is always at the same distance and side of the other": _offset,
    "they are always the same number of places apart around the edge": _places_apart,
    "they keep the same angle between them": _angle_between,
    "they turn as mirror images": _mirrored_angle,
    "their shades match or are opposite": _shades,
    "they have the same size": lambda x, y: True if x.size == y.size else None,
}


def broken_links(frames: list[dict[str, Element]], new: dict[str, Element]) -> list[dict]:
    """Links between two shapes that hold in every frame and would not hold in the new figure."""
    out = []
    for a, b in permutations(new, 2):
        xs, ys = [f[a] for f in frames], [f[b] for f in frames]
        for name, link in LINKS.items():
            values = {link(x, y) for x, y in zip(xs, ys)}
            if len(values) == 1 and None not in values and link(new[a], new[b]) not in values:
                out.append(f"{a} and {b}: {name}")
        # "The circle is black whenever the arrow points up": one look of b always goes with one look of a. It
        # counts once b has come back to an earlier look, so that the figures put it to the test.
        for look in ("position", "size", "fill", "orientation"):
            when = [getattr(y, look) for y in ys]
            if not 1 < len(set(when)) < len(when) or getattr(new[b], look) not in when:
                continue
            for attr in ("position", "size", "fill", "orientation"):
                goes_with = {}
                if all(goes_with.setdefault(w, getattr(x, attr)) == getattr(x, attr) for w, x in zip(when, xs)) \
                        and goes_with[getattr(new[b], look)] != getattr(new[a], attr):
                    out.append(f"{a} and {b}: the {attr} of one goes with the {look} of the other")
    return out


# ---------------------------------------------------------------- matrices

ALL_POSITION_SETS = [frozenset(p for i, p in enumerate(POSITIONS) if m >> i & 1) for m in range(1, 512)]
SET_OPS = {"union": lambda a, b: a | b, "xor": lambda a, b: a ^ b, "subtract": lambda a, b: a - b}


def matrix_features(fig: Figure | None) -> dict | None:
    """Features of a matrix cell, or None if its shapes are not uniform."""
    if fig is None or not fig.elements:
        return None
    first = fig.elements[0]
    if any((e.type, e.size, e.fill, e.orientation) != (first.type, first.size, first.fill, first.orientation)
           for e in fig.elements):
        return None
    if len(fig.elements) == 1 and first.count > 1:
        positions, count = frozenset({"C"}), first.count
    elif any(e.count > 1 for e in fig.elements):
        return None
    else:
        positions, count = frozenset(e.position for e in fig.elements), len(fig.elements)
    return {"type": first.type, "size": first.size, "fill": first.fill, "count": count, "positions": positions}


def _lines(values: list, missing: int, direction: str):
    r, c = divmod(missing, 3)
    if direction == "row":
        return [[values[i * 3 + j] for j in range(3)] for i in range(3)], r, c
    return [[values[i * 3 + j] for i in range(3)] for j in range(3)], c, r


def _matrix_hypotheses(feature: str, lines, ml: int, mi: int):
    """(description, [predicted values]) for every catalogue rule that fits the complete lines."""
    complete = [ln for i, ln in enumerate(lines) if i != ml]
    known = {i: v for i, v in enumerate(lines[ml]) if i != mi}
    kv = list(known.values())
    if all(ln[0] == ln[1] == ln[2] for ln in complete) and kv[0] == kv[1]:
        yield "constant", [kv[0]]
    if feature in ("size", "fill", "count"):
        for d in ((-2, -1, 1, 2) if feature == "count" else (-1, 1)):
            if all(ordinal_step(feature, ln[0], d) == ln[1] and ordinal_step(feature, ln[1], d) == ln[2]
                   for ln in complete):
                (i0, v0), (i1, v1) = known.items()
                p = ordinal_step(feature, v0, d * (mi - i0))
                if feature == "count" and p is not None and not 1 <= p <= MAX_COUNT:
                    p = None
                if ordinal_step(feature, v0, d * (i1 - i0)) == v1:
                    yield f"progression {d:+d}", [p]
    if all(len(set(ln)) == 3 for ln in complete) and len({frozenset(ln) for ln in complete}) == 1:
        s = frozenset(complete[0])
        if len(set(kv)) == 2 and set(kv) <= s:
            yield "distribution", list(s - set(kv))
    if feature == "count":
        for op, fn in (("+", lambda a, b: a + b), ("-", lambda a, b: a - b)):
            if all(fn(ln[0], ln[1]) == ln[2] for ln in complete):
                preds = [x for x in range(1, MAX_COUNT + 1)
                         if fn(*[x if i == mi else known[i] for i in (0, 1)]) == (x if mi == 2 else known[2])]
                yield f"arithmetic {op}", preds
        totals = {sum(ln) for ln in complete}
        if len(totals) == 1:
            yield "equal totals", [x for x in range(1, MAX_COUNT + 1) if x + sum(kv) in totals]
    if feature == "positions":
        for name, fn in SET_OPS.items():
            if all(fn(ln[0], ln[1]) == ln[2] for ln in complete):
                def val(x, i):
                    return x if i == mi else known[i]
                preds = [x for x in ALL_POSITION_SETS if len(x) <= MAX_COUNT and fn(val(x, 0), val(x, 1)) == val(x, 2)]
                yield name, preds


def solve_matrix(cells: list[Figure | None], missing: int) -> dict:
    """Predict the missing cell from the eight visible cells alone (rows and columns)."""
    feats = [matrix_features(f) if i != missing else None for i, f in enumerate(cells)]
    if any(f is None for i, f in enumerate(feats) if i != missing):
        return {"prediction": None, "ambiguous": [], "unexplained": ["a cell's shapes are not uniform"]}
    pred, ambiguous, unexplained = {}, [], []
    clusters = all(f["positions"] == {"C"} for f in feats if f)
    for feature in ("type", "size", "fill", "count", "positions"):
        values = [f[feature] if f else None for f in feats]
        found = {}
        for direction in ("row", "col"):
            lines, ml, mi = _lines(values, missing, direction)
            for desc, preds in _matrix_hypotheses(feature, lines, ml, mi):
                if desc == "equal totals" and not clusters:
                    continue                  # a total alone does not say which places are filled
                found[f"{direction} {desc}"] = preds
        allvals = {repr(sorted(v) if isinstance(v, frozenset) else v): v for ps in found.values() for v in ps
                   if v is not None}
        if (not found or not allvals) and feature == "count":
            continue                      # grid cells: the count follows from the set of shapes
        if not found or not allvals:
            unexplained.append(f"{feature}: no catalogue rule fits")
        elif len(allvals) > 1:
            ambiguous.append({"element": "cell", "attr": feature, "sequence": [],
                              "predictions": {d: (sorted(p[0]) if p and isinstance(p[0], frozenset) else p)
                                              for d, p in found.items()}})
        else:
            pred[feature] = next(iter(allvals.values()))
    # "Circles are always black": one feature that always goes with another in the eight cells shown.
    seen = [f for f in feats if f]
    for a, b in permutations(pred, 2):
        goes_with = {}
        if all(goes_with.setdefault(f[a], f[b]) == f[b] for f in seen) and len(goes_with) > 1 \
                and [f[a] for f in seen].count(pred[a]) > 1 and goes_with[pred[a]] != pred[b]:
            ambiguous.append({"element": "cell", "attr": b, "sequence": [],
                              "predictions": {f"goes with {a}": str(goes_with[pred[a]]), "own rule": str(pred[b])}})
    fig = None
    if not ambiguous and not unexplained:
        if "count" not in pred:
            if pred["positions"] == frozenset({"C"}):
                unexplained.append("count: no catalogue rule fits")
                return {"prediction": None, "ambiguous": ambiguous, "unexplained": unexplained}
            pred["count"] = len(pred["positions"])
        if pred["positions"] == frozenset({"C"}):
            try:
                fig = cell_figure("cluster", pred)
            except ValueError as exc:
                unexplained.append(f"predicted cell is invalid ({exc})")
        elif pred["count"] != len(pred["positions"]):
            unexplained.append("predicted count and predicted set of shapes disagree")
        else:
            fig = cell_figure("grid", pred)
    return {"prediction": fig, "ambiguous": ambiguous, "unexplained": unexplained}


# ---------------------------------------------------------------- analogies

RECOLOURINGS = ((("white", "black"),), (("black", "white"),),          # one way only
                *(tuple((f, to) for f in FILLS if f != to) for to in FILLS))     # everything one shade


def _readings(els: tuple, new: list) -> dict[str, dict[tuple, list]]:
    """Every way to read one change to a figure: {kind of change: {figure after it: [readings]}}.

    Several readings can give the same figure here and still differ on another figure. With a single
    white circle turning black, "black and white swap", "white turns black", "everything turns
    black" and "the circle changes shade" all fit."""
    types = {e[0] for e in els}
    out: dict[str, dict[tuple, list]] = {}

    def offer(group, kind, param, must_change=False):
        after = apply_transform(kind, param, els)
        if after is None or (must_change and after == els):
            return
        readings = out.setdefault(group, {}).setdefault(after, [])
        readings.append((kind, param))
        if kind in GEOMETRIC or kind in ("invert", "size"):
            before, now = {e[0]: e for e in els}, {e[0]: e for e in after}
            changed = tuple(sorted(t for t in types if now[t] != before[t]))
            if changed and (len(changed) < len(types) or len(types) == 1):
                readings.append(("only", ((kind, param), changed)))
                for i, attr in ((1, "position"), (2, "size"), (3, "fill")):
                    looks = {before[t][i] for t in changed}
                    if len(looks) == 1 and None not in looks and {t for t in types if before[t][i] in looks} == set(changed):
                        readings.append(("only_look", ((kind, param), (attr, looks.pop()))))

    for g in GEOMETRIC:
        offer("geometric", g, None)
        offer("geometric", "move_only", g, must_change=True)
        offer("geometric", "turn_only", g, must_change=True)
    offer("shade", "invert", None)
    for mapping in RECOLOURINGS:
        offer("shade", "recolour", mapping, must_change=True)
    for step in (1, -1):
        offer("size", "size", step)
    for size in SIZES:
        if all(size in TYPE_SPECS[t].sizes for t in types):
            offer("size", "resize", size, must_change=True)
    for i, attr in enumerate(("type", "position", "size", "fill")):
        for value in {e[i] for e in els} - {None}:
            offer("remove", "remove", (attr, value))
    for which in ("largest", "smallest"):
        offer("remove", "remove_extreme", which)
    for e in new:
        offer("add", "add", e)
        look, spot = (e[0], *e[2:]), POSITIONS.index(e[1])
        for other in els:
            at = POSITIONS.index(other[1])
            gap = spot % 3 - at % 3, spot // 3 - at // 3
            for anchor in (other[0],) + (("the only shape",) if len(els) == 1 else ()):
                if max(map(abs, gap)) == 1:                              # next to the other shape
                    offer("add", "add_near", (look, anchor, gap))
                if e[1] != other[1]:                                     # straight across from it
                    offer("add", "add_near", (look, anchor, "rotate180"))
    for a, b in combinations(sorted(els), 2):
        offer("swap", "swap", (a[0], b[0]))
        offer("swap", "swap_places", (a[1], b[1]))
        for g in ("rotate180", "reflectLR", "reflectTB"):                # each of the two went straight across
            moved = apply_transform("move_only", g, (a,))[0][1], apply_transform("move_only", g, (b,))[0][1]
            if moved == (b[1], a[1]) and len(els) > 2:
                offer("swap", "only", (("move_only", g), (a[0], b[0])))
    return out


def _still_needed(els: tuple, target: tuple) -> list[set]:
    """The kinds of change without which `els` cannot become `target`; any one of each set will do."""
    now, goal = {e[0]: e for e in els}, {e[0]: e for e in target}
    shared = [(now[t], goal[t]) for t in now if t in goal]
    out = [{"add"}] if set(goal) - set(now) else []
    if set(now) - set(goal):
        out.append({"remove"})
    if any(x[3] != y[3] for x, y in shared):
        out.append({"shade"})
    if any(x[2] != y[2] for x, y in shared):
        out.append({"size"})
    if any(x[4] != y[4] for x, y in shared):
        out.append({"geometric"})
    elif any(x[1] != y[1] for x, y in shared):
        out.append({"geometric", "swap"})
    return out


def solve_analogy(A: Figure, B: Figure, C: Figure, max_len: int = 3) -> dict:
    """Follow every sequence of up to three changes, one of each kind and in any order, that turns A
    into B, and apply every reading of it to C. All the answers must agree; the search stops as soon
    as two do not."""
    ta, tb, tc = as_tuples(A), as_tuples(B), as_tuples(C)
    new = [e for e in tb if e[0] not in {x[0] for x in ta}]
    answers: dict[tuple, Figure] = {}
    frontier = {(ta, frozenset()): {tc}}              # (A so far, kinds used) -> what C can have become
    readings_of: dict[tuple, dict] = {}
    for left in range(max_len - 1, -1, -1):           # changes still allowed after this one
        reached: dict[tuple, set] = {}
        for (els, used), c_states in frontier.items():
            if els not in readings_of:
                readings_of[els] = _readings(els, new)
            for group, results in readings_of[els].items():
                if group in used:
                    continue
                now_used = used | {group}
                for after, readings in results.items():
                    needed = _still_needed(after, tb)
                    if len(needed) > left or any(n <= now_used for n in needed):
                        continue
                    c_after = {apply_transform(k, p, c) for k, p in readings for c in c_states} - {None}
                    if c_after:
                        reached.setdefault((after, now_used), set()).update(c_after)
        for (els, _used), c_states in reached.items():
            for t in c_states if els == tb else ():
                try:
                    fig = from_tuples(t)
                except ValueError:                     # for example a small chevron, which is never drawn
                    continue
                answers[fig.canonical()] = fig
        if len(answers) > 1:
            return {"prediction": None, "unexplained": [], "ambiguous": ["more than one answer fits"]}
        frontier = reached
    if not answers:
        return {"prediction": None, "ambiguous": [],
                "unexplained": ["no change in the catalogue explains the first pair"]}
    answer = next(iter(answers.values()))
    shown = [by_type(f) for f in (A, B, C)]
    links = [f"{a} and {b}: {name}" for a, b in permutations(sorted(set.intersection(*map(set, shown))), 2)
             for name in ("one points at or away from the other", "they are opposite each other")
             if _held(LINKS[name], a, b, shown) and _breaks(LINKS[name], a, b, shown[0], by_type(answer))]
    if links:
        return {"prediction": None, "ambiguous": links, "unexplained": []}
    return {"prediction": answer, "ambiguous": [], "unexplained": []}


def _held(link, a: str, b: str, shown: list[dict]) -> bool:
    values = {link(f[a], f[b]) for f in shown}
    return len(values) == 1 and None not in values


def _breaks(link, a: str, b: str, first: dict, answer: dict) -> bool:
    return a in answer and b in answer and link(answer[a], answer[b]) != link(first[a], first[b])


# ---------------------------------------------------------------- set classification

@lru_cache(maxsize=4096)
def library_properties(fig: Figure) -> frozenset[str]:
    """Every library property the figure has."""
    return frozenset(p for p in property_library() if property_holds(p, fig))


def common_properties(set_a: list[Figure]) -> list[str]:
    """Library properties true for every Set A figure."""
    shared = set.intersection(*(set(library_properties(f)) for f in set_a))
    return [p for p in property_library() if p in shared]


def separating_properties(set_a: list[Figure], set_b: list[Figure]) -> list[str]:
    """Library properties true for every Set A figure and false for every Set B figure."""
    found = set().union(*(library_properties(f) for f in set_b))
    return [p for p in common_properties(set_a) if p not in found]
