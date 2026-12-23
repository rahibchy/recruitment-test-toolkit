"""Wrong-option generators and the search for a balanced set of options.

Every wrong option is the key with one or two named errors applied:
  D01 breaks one rule (or changes an attribute that should stay constant)
  D02 a step rule applied 0 or 2 times
  D03 wrong direction
  D04 copies a question figure
  D05 the rule applied to the wrong element
  D06 the wrong combination (added for subtracted, kept for left out)
  D07 right elements, wrong positions
  D08 fits Set B's rule
  D09 fits neither set
The search then picks four options that pass the balance rules, above all the
mode check: the key must not be the option sharing most values with the others.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from itertools import combinations

from .checks import ONE_RULE_CODES, attr_diff, element_diff, matrix_vector, set_diff, vector, vector_diff
from .model import FILLS, HARD_TO_READ_TURNED, POSITIONS, TRACKS, TYPE_SPECS, Element, Figure
from .render import figure_problems
from .rules import (
    GEOMETRIC,
    MIRRORS,
    MATRIX_SHAPES,
    SET_SHAPES,
    Rule,
    apply_sequence,
    as_tuples,
    cell_figure,
    element_at,
    from_tuples,
    mirror_axes,
    ordinal_step,
    property_holds,
)
from .wording import CHANGES, PLACES, article, cap, differences, explain_set_option, name, shapes, value


@dataclass(frozen=True)
class Error:
    code: str
    changes: tuple[tuple[int, str, object], ...]     # (element index, attribute, new value)
    text: str


@dataclass
class Candidate:
    figure: Figure
    codes: tuple[str, ...]
    text: str
    diff: int
    stem_copy: int | None = None                    # index of the stem frame it repeats

    @property
    def code(self) -> str:
        return "+".join(self.codes)


def _apply(key: tuple[Element, ...], changes) -> Figure | None:
    attrs = [e.to_dict() for e in key]
    for k, a, v in changes:
        attrs[k][a] = v
    try:
        return Figure(tuple(Element(**d) for d in attrs))
    except ValueError:
        return None


def _growing_errors(r: Rule, e: Element, init, n: int):
    """(code, value, reason) for a turn or a move whose steps grow by one unit each time."""
    who, before = cap(name(e)), n * (n - 1) // 2
    turn = r.kind == "rotate"
    did = "turned" if turn else "moved"

    def far(units):
        return f"{units * abs(r.step)}°" if turn else shapes(units, "place")
    yield "D02", r.shifted(init, before), f"{who} has not {did}."
    for units in (n - 1, n + 1, 1):
        why = f"{who} has {did} {far(units)}{' again' if units == n - 1 else ''} instead of {far(n)}."
        yield "D02", r.shifted(init, before + units), why
    yield "D03", r.shifted(init, before - n), f"{who} has {did} the wrong way."


def _step_texts(r: Rule, e: Element) -> dict[str, str]:
    """Reasons for a turn, a move or a count that went wrong."""
    who, has = cap(name(e)), "have" if e.count > 1 else "has"
    if r.kind == "progress":
        way = "more" if r.step > 0 else "fewer"
        return {"zero": f"The number of {e.type}s has not changed; there should be one {way}.",
                "twice": f"The number of {e.type}s has changed by two instead of one.",
                "reverse": f"The number of {e.type}s has changed in the wrong direction."}
    did = "turned" if r.kind == "rotate" else "moved"
    twice = (f"turned {2 * abs(r.step)}° instead of {abs(r.step)}°" if r.kind == "rotate"
             else "moved two places instead of one")
    return {"zero": f"{who} {has} not {did}.",
            "twice": f"{who} {has} {twice}.",
            "reverse": f"{who} {has} {did} the wrong way.",
            "early": f"{who} {has} {did} at a step where it should stay as it is.",
            "back": f"{who} {has} gone back a step instead of staying as it is."}


def series_errors(elements: tuple[Element, ...], rules: tuple[Rule, ...], n: int) -> list[Error]:
    """Single errors against the key (frame n)."""
    key = tuple(element_at(e, [r for r in rules if r.element == k], n) for k, e in enumerate(elements))
    governed = {(r.element, r.attr) for r in rules}
    errors: list[Error] = []

    def add(code, k, attr, value, text):
        if value != getattr(key[k], attr):
            errors.append(Error(code, ((k, attr, value),), text))

    for r in rules:
        e0, ke = elements[r.element], key[r.element]
        who, be = cap(name(ke)), "are" if ke.count > 1 else "is"
        init = getattr(e0, r.attr)
        nk, nl = r.applications(n), r.applications(n - 1)
        if r.kind == "alternate":
            for later in range(1, len(r.values)):
                add("D01", r.element, r.attr, r.value(init, nk + later),
                    f"{who} should be {value(ke, r.attr, getattr(ke, r.attr))}.")
            domain = {"fill": FILLS, "size": TYPE_SPECS[ke.type].sizes}.get(r.attr, ())
            for v in domain:
                if v not in r.values:
                    add("D01", r.element, r.attr, v,
                        f"{who} {be} {v}, which is never seen in the series.")
            continue
        if r.grow:
            for code, v, text in _growing_errors(r, ke, init, n):
                add(code, r.element, r.attr, v, text)
            continue
        t = _step_texts(r, ke)
        if nk != nl:
            add("D02", r.element, r.attr, r.value(init, nk - 1), t["zero"])
            add("D02", r.element, r.attr, r.value(init, nk + 1), t["twice"])
            add("D03", r.element, r.attr, r.value(init, nk - 2), t["reverse"])
        else:
            add("D01", r.element, r.attr, r.value(init, nk + 1), t["early"])
            add("D03", r.element, r.attr, r.value(init, nk - 1), t["back"])

    # Attributes that should stay constant, changed.
    for k, e in enumerate(key):
        spec, who, be = TYPE_SPECS[e.type], cap(name(e)), "are" if e.count > 1 else "is"
        if (k, "fill") not in governed and spec.fillable:
            for v in FILLS:
                add("D01", k, "fill", v, f"{who} {be} {v} here but {e.fill} in every other figure.")
        if (k, "size") not in governed:
            for v in spec.sizes:
                add("D01", k, "size", v, f"{who} {be} {v} here but {e.size} in every other figure.")
        if (k, "orientation") not in governed and spec.rotation_step and e.type not in HARD_TO_READ_TURNED:
            v = (e.orientation + 90) % 360
            add("D01", k, "orientation", v,
                f"{who} {'have' if e.count > 1 else 'has'} turned, but the turn is not part of the series.")
    return errors


def series_structural(elements, rules, n) -> list[Error]:
    """D05 (rule applied to the wrong element) and D07 (two elements swap places)."""
    key = tuple(element_at(e, [r for r in rules if r.element == k], n) for k, e in enumerate(elements))
    governed = {(r.element, r.attr) for r in rules}
    errors = []
    for r in rules:
        if r.kind not in ("rotate", "move") or r.applications(n) == r.applications(n - 1):
            continue
        stay = r.value(getattr(elements[r.element], r.attr), r.applications(n) - 1)
        amount = r.step * (n if r.grow else 1)
        for k2, e2 in enumerate(key):
            if k2 == r.element or (k2, r.attr) in governed:
                continue
            if r.kind == "rotate":
                step = TYPE_SPECS[e2.type].rotation_step
                if not step or amount % step or e2.type in HARD_TO_READ_TURNED:
                    continue
                v2 = (e2.orientation + amount) % 360
            else:
                track = TRACKS[r.track]
                if e2.position not in track or e2.count > 1:
                    continue
                v2 = track[(track.index(e2.position) + amount) % len(track)]
            verb = "turned" if r.kind == "rotate" else "moved"
            errors.append(Error("D05", ((r.element, r.attr, stay), (k2, r.attr, v2)),
                                f"{cap(name(e2))} has {verb} instead of {name(key[r.element])}."))
    singles = [k for k, e in enumerate(key) if e.count == 1]
    for a, b in combinations(singles, 2):
        if key[a].position != key[b].position:
            errors.append(Error("D07", ((a, "position", key[b].position), (b, "position", key[a].position)),
                                f"{cap(name(key[a]))} and {name(key[b])} have swapped places."))
    return errors


def series_candidates(elements, rules, n: int, stem: list[Figure], pairs: bool = True) -> list[Candidate]:
    """Wrong options with one mistake, and with two if `pairs`."""
    key_els = tuple(element_at(e, [r for r in rules if r.element == k], n) for k, e in enumerate(elements))
    key = Figure(key_els)
    singles = series_errors(elements, rules, n)
    raw: list[tuple[tuple[str, ...], tuple, str]] = [((e.code,), e.changes, e.text) for e in singles]
    raw += [((e.code,), e.changes, e.text) for e in series_structural(elements, rules, n)]
    for a, b in combinations(singles if pairs else (), 2):
        if {c[:2] for c in a.changes} & {c[:2] for c in b.changes}:
            continue
        raw.append(((a.code, b.code), a.changes + b.changes, f"{a.text} {b.text}"))

    stem_index = {f.canonical(): i for i, f in enumerate(stem)}
    found: dict[tuple, Candidate] = {}

    def offer(c: Candidate):
        k = c.figure.canonical()
        old = found.get(k)
        if old is None or len(c.codes) < len(old.codes) or (len(c.codes) == len(old.codes) and old.codes == ("D04",)):
            found[k] = c

    for codes, changes, text in raw:
        fig = _apply(key_els, changes)
        if fig is None or fig.canonical() == key.canonical():
            continue
        d = attr_diff(fig, key)
        if 1 <= d <= 2 and not figure_problems(fig):
            offer(Candidate(fig, codes, text, d, stem_index.get(fig.canonical())))
    for i, f in enumerate(stem):
        d = attr_diff(f, key)
        if f.canonical() != key.canonical() and 1 <= d <= 2:
            offer(Candidate(f, ("D04",), f"Repeats figure {i + 1} of the series; {differences(f, key)}.", d, i))
    return list(found.values())


def choose_options(key: Figure, cands: list[Candidate], difficulty: str, rng: random.Random,
                   max_pool: int = 26, vector_fn=vector, require_stem_copy: bool = True,
                   required=(), medium_one_rule: bool = True,
                   defining=()) -> list[Candidate] | None:
    """Pick four wrong options that pass the balance rules; None if no set does.
    `required` lists predicates; each must hold for at least one chosen option."""
    singles = [c for c in cands if len(c.codes) == 1]
    doubles = [c for c in cands if len(c.codes) > 1]
    pool = singles if difficulty == "Hard" else singles + rng.sample(doubles, min(len(doubles), 12))
    if len(pool) > max_pool:
        keep = [c for c in pool if (require_stem_copy and c.stem_copy is not None) or any(p(c) for p in required)]
        keep = keep if len(keep) <= max_pool // 2 else rng.sample(keep, max_pool // 2)
        rest = [c for c in pool if c not in keep]
        pool = keep + rng.sample(rest, max(max_pool - len(keep), 0))
    must = ([lambda c: c.stem_copy is not None] if require_stem_copy else []) + list(required)
    if len(pool) < 4 or not all(any(p(c) for c in pool) for p in must):
        return None

    # Everything the search needs is worked out once per option or pair of options, as numbers and
    # bit masks, because it runs over every set of four (up to 14,950 sets). Option 0 is the key.
    figs = [key] + [c.figure for c in pool]
    vecs = [vector_fn(f) for f in figs]
    keys = sorted({k for v in vecs for k in v}, key=str)
    family = {k for fam in defining for k in fam}
    plain = [k for k in keys if k not in family]
    span = range(len(figs))
    varying = [row for row in ([v.get(k) for v in vecs] for k in keys) if any(x != row[0] for x in row)]
    agree = [[0] * len(figs) for _ in figs]              # the other attributes add the same to every pair
    for i, j in combinations(span, 2):
        agree[i][j] = agree[j][i] = sum(row[i] == row[j] for row in varying)
    # Attributes on which each option differs from the key. If all four chosen options differ from
    # the key on the same attribute, the key is the odd one out there: a cue.
    differs = [_mask(vecs[i], vecs[0], plain, same=False) for i in span]
    fam_same = [[[_mask(vi, vj, fam, same=True) for vj in vecs] for vi in vecs] for fam in defining]
    fulls = [(1 << len(fam)) - 1 for fam in defining]
    needs = [0] + [sum(1 << b for b, p in enumerate(must) if p(c)) for c in pool]
    need_all = (1 << len(must)) - 1
    one_rule = [0] + [int(len(c.codes) == 1 and c.codes[0] in ONE_RULE_CODES and c.diff == 1) for c in pool]
    min_one_rule = 2 if medium_one_rule and difficulty == "Medium" else 0
    min_margin = 1 if difficulty == "Hard" else 0
    a0 = agree[0]

    best, best_obj = [], None
    sets = _with_margin(agree, min_margin) if min_margin > 0 else combinations(span[1:], 4)
    for combo in sets:
        a, b, c, d = combo
        if differs[a] & differs[b] & differs[c] & differs[d]:
            continue
        if needs[a] | needs[b] | needs[c] | needs[d] != need_all:
            continue
        if one_rule[a] + one_rule[b] + one_rule[c] + one_rule[d] < min_one_rule:
            continue
        ga, gb, gc, gd = agree[a], agree[b], agree[c], agree[d]
        ab, ac, ad, bc, bd, cd = ga[b], ga[c], ga[d], gb[c], gb[d], gc[d]
        margin = max(ga[0] + ab + ac + ad, gb[0] + ab + bc + bd, gc[0] + ac + bc + cd, gd[0] + ad + bd + cd) \
            - a0[a] - a0[b] - a0[c] - a0[d]
        if margin < min_margin:
            continue
        if fam_same and any(_key_stands_out(same, combo, full) for same, full in zip(fam_same, fulls)):
            continue
        obj = (margin >= 1, len({pool[i - 1].codes[0] for i in combo}) >= 3)
        if best_obj is None or obj > best_obj:
            best, best_obj = [combo], obj
        elif obj == best_obj:
            best.append(combo)
    if not best:
        return None
    combo = rng.choice(best)
    return [pool[i - 1] for i in combo]


def _with_margin(agree: list[list[int]], margin: int) -> list[tuple[int, ...]]:
    """The sets of four in which some option shares at least `margin` more values with the others than the
    key does. Few sets pass, so finding them first saves going through all of them."""
    found, span = set(), range(1, len(agree))
    for a in span:
        gains = sorted(((agree[a][j] - agree[0][j], j) for j in span if j != a), reverse=True)
        for x, (gx, b) in enumerate(gains):
            for y in range(x + 1, len(gains) - 1):
                gy, c = gains[y]
                if gx + 2 * gy < margin:
                    break
                for gz, d in gains[y + 1:]:
                    if gx + gy + gz < margin:
                        break
                    found.add(tuple(sorted((a, b, c, d))))
    return sorted(found)


def _mask(v: dict, w: dict, keys, same: bool) -> int:
    """One bit per attribute on which two options agree (or differ)."""
    return sum(1 << b for b, k in enumerate(keys) if (v.get(k) == w.get(k)) == same)


def _key_stands_out(same, combo, full: int) -> bool:
    """True if the key is the only option with a value of its own on this family of attributes. Written out
    in full because it runs for thousands of sets."""
    a, b, c, d = combo
    k, sa, sb, sc = same[0], same[a], same[b], same[c]
    return (k[a] | k[b] | k[c] | k[d] != full
            and k[a] | sa[b] | sa[c] | sa[d] == full and k[b] | sa[b] | sb[c] | sb[d] == full
            and k[c] | sa[c] | sb[c] | sc[d] == full and k[d] | sa[d] | sb[d] | sc[d] == full)


# ---------------------------------------------------------------- matrices

MATRIX_DOMAINS = {"type": MATRIX_SHAPES, "size": ("small", "medium", "large"),
                  "fill": ("white", "grey", "black"), "count": tuple(range(1, 7))}
NEIGHBOURS = {(0, -1): "to the left of", (0, 1): "to the right of", (-1, 0): "above", (1, 0): "below"}
ADJACENT = {p: [q for q in POSITIONS
                if abs(POSITIONS.index(p) % 3 - POSITIONS.index(q) % 3)
                + abs(POSITIONS.index(p) // 3 - POSITIONS.index(q) // 3) == 1] for p in POSITIONS}


def _matrix_text(feature: str, v, want) -> str:
    if feature == "count":
        return f"It has {shapes(v)}; the gap needs {shapes(want)}."
    if feature == "type":
        return f"The shapes are {v}s; the gap needs {want}s."
    return f"The shapes are {v}; the gap needs {want} shapes."


def matrix_candidates(layout: str, rules, missing: int, cells: list[dict]) -> list[Candidate]:
    """Wrong options for a matrix: the key's features with one or two named errors."""
    key_f = cells[missing]
    key = cell_figure(layout, key_f)
    r0, c0 = divmod(missing, 3)
    row_vals = {f: [cells[r0 * 3 + j][f] for j in range(3) if j != c0] for f in key_f}
    singles: list[tuple[str, dict, str]] = []

    def add(code, feature, value, text=None):
        if feature == "count" and value not in MATRIX_DOMAINS["count"]:
            return
        if value is not None and value != key_f[feature]:
            singles.append((code, {feature: value}, text or _matrix_text(feature, value, key_f[feature])))

    for r in rules:
        f, K = r.feature, key_f[r.feature]
        dom = MATRIX_DOMAINS.get(f, ())
        if layout == "grid" and f == "size":
            dom = ("small", "medium")
        if r.kind in ("constant", "row_constant"):
            for v in dom:
                if f != "count" or abs(v - K) <= 2:
                    add("D01", f, v)
        elif r.kind == "progression":
            d = r.params[0]
            add("D02", f, ordinal_step(f, K, -d))
            add("D02", f, ordinal_step(f, K, d))
            if c0 != 1:
                add("D03", f, ordinal_step(f, K, -2 * d if c0 == 2 else 2 * d))
        elif r.kind == "distribution":
            for v in row_vals[f]:
                what = f"{v}s" if f == "type" else f"{article(v)} cell"
                add("D01", f, v, f"Row {r0 + 1} already has {what}; {_matrix_text(f, v, K).split('; ')[1]}")
            for v in dom:
                if v not in set(r.params[0]):
                    add("D01", f, v)
        elif r.kind == "arithmetic":
            add("D02", f, K - 1)
            add("D02", f, K + 1)
            first, second = r.params[1][r0]
            other = first - second if r.params[0] == "+" else first + second
            if c0 == 2:                       # only there does the wrong sum give the wrong number
                add("D06", f, other,
                    "The numbers have been " + ("subtracted instead of added." if r.params[0] == "+"
                                                else "added instead of subtracted."))
        elif r.kind in ("union", "xor"):
            first, second = (frozenset(x) for x in r.params[r0])
            other = (first ^ second) if r.kind == "union" else (first | second)
            if c0 == 2:
                add("D06", f, other or None, "It leaves out the places filled in both cells; they should stay."
                    if r.kind == "union" else "It keeps the places filled in both cells; they should be empty.")
            for p in sorted(K):
                add("D01", f, K - {p} or None, f"A shape is missing {PLACES[p]}.")
            for p in POSITIONS:
                if p not in K and len(K) < 6:
                    add("D01", f, K | {p}, f"There is an extra shape {PLACES[p]}.")
            for mirror in ({"TL": "TR", "TR": "TL", "L": "R", "R": "L", "BL": "BR", "BR": "BL"},
                           {"TL": "BL", "BL": "TL", "T": "B", "B": "T", "TR": "BR", "BR": "TR"}):
                add("D07", f, frozenset(mirror.get(p, p) for p in K),
                    "It has the right number of shapes in the wrong places.")
            for p in sorted(K):                       # one shape moved to a neighbouring free point
                for q in ADJACENT[p]:
                    if q not in K:
                        add("D07", f, (K - {p}) | {q}, f"One shape is {PLACES[q]} instead of {PLACES[p]}.")

    raw = [((c,), ch, t) for c, ch, t in singles]
    for (ca, cha, ta), (cb, chb, tb) in combinations(singles, 2):
        if set(cha) & set(chb):
            continue
        raw.append(((ca, cb), {**cha, **chb}, f"{ta} {tb}"))

    def vec(fig):
        return matrix_vector(fig, layout)

    kv = vec(key)
    found: dict[tuple, Candidate] = {}

    def offer(c: Candidate):
        k = c.figure.canonical()
        if k not in found or len(c.codes) < len(found[k].codes):
            found[k] = c

    for codes, changes, text in raw:
        try:
            fig = cell_figure(layout, {**key_f, **changes})
        except ValueError:
            continue
        if fig.canonical() == key.canonical() or figure_problems(fig):
            continue
        d = vector_diff(vec(fig), kv)
        if 1 <= d <= 2:
            offer(Candidate(fig, codes, text, d))
    for i in range(9):                                 # copies of any visible cell close to the key
        if i == missing:
            continue
        r, c = divmod(i, 3)
        fig = cell_figure(layout, cells[i])
        d = vector_diff(vec(fig), kv)
        if fig.canonical() != key.canonical() and 1 <= d <= 2:
            where = NEIGHBOURS.get((r - r0, c - c0))
            text = f"Copies the cell {where} the gap." if where else f"Copies the cell in row {r + 1}, column {c + 1}."
            text += "".join(f" {_matrix_text(f, cells[i][f], key_f[f])}" for f in key_f
                            if f != "positions" and cells[i][f] != key_f[f])
            offer(Candidate(fig, ("D04",), text, d, i))
    return list(found.values())


# ---------------------------------------------------------------- analogies

_ROT = {"rotate90": 90, "rotate180": 180, "rotate270": 270}


def _geo_code(t: str, g: str) -> str:
    if t in _ROT and g in _ROT:
        return "D03" if (_ROT[t] + _ROT[g]) % 360 == 0 else "D02"
    if t.startswith("reflect") and g.startswith("reflect"):
        return "D03"
    return "D01"


def analogy_candidates(C: Figure, transforms: tuple, key: Figure, stem: list[Figure],
                       pairs: bool = True) -> list[Candidate]:
    """Wrong options: the key with one named error, or two if `pairs`, each touching one or two elements."""
    tkey = {e[0]: e for e in as_tuples(key)}
    tc = {e[0]: e for e in as_tuples(C)}
    local = [t for t in transforms if t[0] in GEOMETRIC or t[0] in ("invert", "size")]
    singles: list[tuple[str, dict, str]] = []           # (code, {type: element tuple or None}, text)

    swapped = {t for kind, param in transforms if kind == "swap" for t in param}

    def one(ty, seq):
        out = apply_sequence(tuple(seq), (tc[ty],))
        if out and ty in swapped:                       # swaps never go with turns, so only the place differs
            return (out[0][0], tkey[ty][1], *out[0][2:])
        return out[0] if out else None

    for t in local:
        rest = [x for x in local if x != t]
        not_done = ("been " + CHANGES[t[0]] if t[0] in GEOMETRIC else
                    "changed shade" if t[0] == "invert" else "changed size")
        for ty in tc:
            if ty not in tkey:
                continue
            alt = one(ty, rest)
            if alt:
                singles.append(("D01", {ty: alt}, f"The {ty} has not {not_done}."))
            if t[0] in GEOMETRIC:
                for g in GEOMETRIC:
                    if g != t[0]:
                        alt = one(ty, [x if x != t else (g, None) for x in local])
                        if alt:
                            singles.append((_geo_code(t[0], g), {ty: alt},
                                            f"The {ty} has been {CHANGES[g]}; it should be {CHANGES[t[0]]}."))
            elif t[0] == "size":
                for step, code in ((2 * t[1], "D02"), (-t[1], "D03")):
                    alt = one(ty, [x if x != t else ("size", step) for x in local])
                    if alt:
                        way = "larger" if t[1] > 0 else "smaller"
                        singles.append((code, {ty: alt}, f"The {ty} is the wrong size; it should get one size {way}."))
    full = apply_sequence(tuple(t for t in transforms if t[0] != "remove"), as_tuples(C))
    for kind, param in transforms:
        if kind == "remove" and full:
            gone = [e for e in full if e[0] not in tkey]
            for e in gone:
                singles.append(("D01", {e[0]: e}, f"The {e[0]} should have been removed."))
                for other in tkey:
                    singles.append(("D05", {e[0]: e, other: None},
                                    f"The {other} has been removed instead of the {e[0]}."))
        elif kind == "add":
            ty = param[0]
            singles.append(("D01", {ty: None}, f"The added {ty} is missing."))
            used = {e[1] for t, e in tkey.items() if t != ty}
            for p in POSITIONS:
                if p != param[1] and p not in used:
                    singles.append(("D07", {ty: (ty, p) + tuple(param[2:])},
                                    f"The added {ty} is {PLACES[p]}; it should be {PLACES[param[1]]}."))
            if param[3]:
                for f in FILLS:
                    if f != param[3]:
                        singles.append(("D01", {ty: (ty, param[1], param[2], f, param[4])},
                                        f"The added {ty} is {f}; it should be {param[3]}."))
        elif kind == "swap":
            a, b = param
            if a in tkey and b in tkey:
                singles.append(("D01", {a: tkey[a][:1] + tkey[b][1:2] + tkey[a][2:],
                                        b: tkey[b][:1] + tkey[a][1:2] + tkey[b][2:]},
                                f"The {a} and the {b} have not swapped places."))
    names = sorted(tkey)
    swaps = {param for kind, param in transforms if kind == "swap"}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) not in swaps and tkey[a][1] != tkey[b][1]:
                singles.append(("D07", {a: tkey[a][:1] + tkey[b][1:2] + tkey[a][2:],
                                        b: tkey[b][:1] + tkey[a][1:2] + tkey[b][2:]},
                                f"The {a} and the {b} are in each other's places."))

    raw = [((c,), ch, t) for c, ch, t in singles]
    for (ca, cha, ta), (cb, chb, tb) in combinations(singles if pairs else (), 2):
        if not set(cha) & set(chb):
            raw.append(((ca, cb), {**cha, **chb}, f"{ta} {tb}"))

    found: dict[tuple, Candidate] = {}
    stem_index = {f.canonical(): i for i, f in enumerate(stem)}
    for codes, changes, text in raw:
        els = {**tkey, **changes}
        try:
            fig = from_tuples(tuple(e for e in els.values() if e is not None))
        except ValueError:
            continue
        if not fig.elements or fig.canonical() == key.canonical() or figure_problems(fig):
            continue
        d = element_diff(fig, key)
        if 1 <= d <= 2:
            k = fig.canonical()
            if k not in found or len(codes) < len(found[k].codes):
                found[k] = Candidate(fig, codes, text, d, stem_index.get(k))
    for i, f in enumerate(stem):
        d = element_diff(f, key)
        if f.canonical() != key.canonical() and 1 <= d <= 2 and f.canonical() not in found:
            found[f.canonical()] = Candidate(f, ("D04",), f"Copies the {('first', 'second', 'third')[i]} figure.", d, i)
    return list(found.values())


# ---------------------------------------------------------------- set classification

def set_candidates(key: Figure, prop_a: str, prop_b: str, separating: list[str], set_a_types: list[str],
                   rng: random.Random) -> list[Candidate]:
    """One or two edits of the key (shade, kind, size, a shape removed or added). An option that fits
    Set B's rule is D08; one that fits neither set but keeps Set A's look is D09. No wrong option may
    satisfy Set A's rule or any other property that separates the sets."""
    els = list(key.elements)
    used = {e.position for e in els}
    edits: list[dict] = []                              # {index: element or None, "add": element}
    for i, e in enumerate(els):
        for f in FILLS:
            if f != e.fill:
                edits.append({i: Element(e.type, e.position, e.size, f, e.orientation)})
        for t in SET_SHAPES:
            if t != e.type and e.size in TYPE_SPECS[t].sizes:
                edits.append({i: Element(t, e.position, e.size, e.fill)})
        for s in ("small", "medium"):
            if s != e.size:
                edits.append({i: Element(e.type, e.position, s, e.fill, e.orientation)})
        if len(els) > 1:
            edits.append({i: None})
    free = [p for p in POSITIONS if p not in used]
    for t in sorted(set(set_a_types)):
        for f in FILLS:
            if free:
                p = rng.choice(free)
                edits.append({"add": Element(t, p, "small", f)})

    def build(change):
        out = [change.get(i, e) for i, e in enumerate(els)]
        out = [e for e in out if e is not None]
        if "add" in change:
            out.append(change["add"])
        return Figure(tuple(out)) if out and len(out) <= 6 else None

    pairs = [{**x, **y} for x, y in combinations(edits, 2) if not set(x) & set(y)]
    changes = edits + rng.sample(pairs, min(len(pairs), 150))
    if prop_a in MIRRORS:                               # shapes moved until the figure mirrors another way
        moves = [{i: Element(e.type, p, e.size, e.fill, e.orientation)} 
                 for i, e in enumerate(els) for p in POSITIONS if p != e.position]
        moved = [{**x, **y} for x, y in combinations(moves, 2) if not set(x) & set(y)]
        changes = [c for c in moves + moved
                   if len({(c.get(i) or e).position for i, e in enumerate(els)}) == len(els) and mirror_axes(build(c))]
    found: dict[tuple, Candidate] = {}
    for change in changes:
        try:
            fig = build(change)
        except ValueError:
            continue
        if fig is None or fig.canonical() == key.canonical() or figure_problems(fig):
            continue
        if property_holds(prop_a, fig) or any(property_holds(q, fig) for q in separating):
            continue
        d = set_diff(fig, key)
        if not 1 <= d <= 2:
            continue
        fits_b = property_holds(prop_b, fig)
        c = Candidate(fig, ("D08" if fits_b else "D09",), explain_set_option(prop_a, prop_b, fig, fits_b), d)
        k = fig.canonical()
        if k not in found or d < found[k].diff:
            found[k] = c
    return list(found.values())
