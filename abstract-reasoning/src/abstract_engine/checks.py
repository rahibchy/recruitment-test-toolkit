"""Checks every question must pass before it is used.

Each check works from the finished question record (question figures, options, key, rule model), so
the checks can be run again on a saved question. A question that fails any of them is redrawn.
"""
from __future__ import annotations

from itertools import permutations

from .model import ATTRS, FILLS, POSITIONS, Element, Figure
from .render import figure_problems
from .rules import (
    MIRRORS,
    SET_SHAPES,
    MatrixRule,
    Rule,
    apply_sequence,
    as_tuples,
    cell_figure,
    frame,
    from_tuples,
    inner_shape,
    matrix_cells,
    mirror_axes,
    property_holds,
    series_frames,
)
from .solvers import common_properties, matrix_features, separating_properties, solve, solve_analogy, solve_matrix
from .wording import set_property

LETTERS = "ABCDE"
RUBRIC = {   # rules per question, elements per figure (a cluster of equal shapes counts as one element)
    "Easy": {"rules": (1, 2), "elements": (1, 3)},
    "Medium": {"rules": (2, 3), "elements": (2, 4)},
    "Hard": {"rules": (3, 4), "elements": (3, 6)},
}
ONE_RULE_CODES = {"D01", "D02", "D03"}
INFO = ("passed", "mode_scores", "mode_margin", "attr_diffs")     # results that are not a pass or fail


# ---------------------------------------------------------------- comparing figures

def vector(fig: Figure) -> dict[tuple[str, str], object]:
    return {(e.type, a): getattr(e, a) for e in fig.elements for a in ATTRS}


def attr_diff(a: Figure, b: Figure) -> int:
    va, vb = vector(a), vector(b)
    return sum(va.get(k) != vb.get(k) for k in set(va) | set(vb))


def vector_diff(a: dict, b: dict) -> int:
    return sum(a.get(k) != b.get(k) for k in set(a) | set(b))


def mode_scores(options: list[Figure], vector_fn=None) -> list[int]:
    """Per option, the number of attribute values it shares with each other option.
    Only attributes that vary across the options are counted (the rest add the same to every option)."""
    vecs = [(vector_fn or vector)(f) for f in options]
    keys = sorted({k for v in vecs for k in v}, key=str)
    varying = [k for k in keys if len({repr(v.get(k)) for v in vecs}) > 1]
    return [sum(vecs[i].get(k) == vecs[j].get(k) for j in range(len(vecs)) if j != i for k in varying)
            for i in range(len(vecs))]


def unique_holders(vecs: list[dict], k) -> list[int]:
    """Indexes of the options whose value on attribute k no other option shares."""
    vals = [repr(v.get(k)) for v in vecs]
    return [i for i, x in enumerate(vals) if vals.count(x) == 1]


def isolated_attributes(options: list[Figure], key_index: int, vector_fn=None, defining=()) -> list[str]:
    """Attributes on which the key is the odd one out: its value appears in no wrong option.
    `defining` lists attribute families that Set A's rule is stated in (set classification), where
    the key must differ by definition; there it is enough that some wrong option is also the only
    one with its value on some attribute of the same family, so "the odd one out" is not unique."""
    vecs = [(vector_fn or vector)(f) for f in options]
    out = []
    for k in sorted({k for v in vecs for k in v}, key=str):
        if key_index not in unique_holders(vecs, k) or len(set(repr(v.get(k)) for v in vecs)) == 1:
            continue
        family = next((fam for fam in defining if k in fam), None)
        if family and any(i != key_index for a in family for i in unique_holders(vecs, a)):
            continue
        if any(v.get(k) == vecs[key_index].get(k) for i, v in enumerate(vecs) if i != key_index):
            continue
        out.append(str(k))
    return out


def defining_attributes(prop_a: str | None) -> tuple:
    """Set classification: the attribute family Set A's rule is stated in."""
    if not prop_a:
        return ()
    head, _, number = prop_a.partition("=")
    if head == "count":
        return (("count",),)
    if head in FILLS and number.isdigit():
        return (tuple(("shade", f) for f in FILLS),)
    if prop_a.startswith("inner="):
        return ((("inner", "shade" if number in FILLS else "kind"),),)
    if prop_a in MIRRORS:
        return (("axes",),)
    if prop_a.startswith("has:"):
        return (tuple(("kind", t) for t in SET_SHAPES),)
    return ()


def matrix_vector(fig: Figure, layout: str) -> dict:
    """Attributes for the mode check and difference counts: each grid point counts as one attribute."""
    f = matrix_features(fig)
    if f is None:
        return vector(fig)
    v = {"type": f["type"], "size": f["size"], "fill": f["fill"]}
    if layout == "cluster":
        v["count"] = f["count"]
    else:
        v.update({("at", p): p in f["positions"] for p in POSITIONS})
    return v


def element_diff(a: Figure, b: Figure) -> int:
    """Differences between two figures with distinct element types: each differing attribute of a
    shared element counts 1, and each element present in only one figure counts 1."""
    ea, eb = {e.type: e for e in a.elements}, {e.type: e for e in b.elements}
    return sum(sum(getattr(ea[t], x) != getattr(eb[t], x) for x in ATTRS) if t in ea and t in eb else 1
               for t in set(ea) | set(eb))


def analogy_vector(fig: Figure) -> dict:
    v = {}
    for e in fig.elements:
        v[(e.type, "present")] = True
        for a in ("position", "size", "fill", "orientation"):
            v[(e.type, a)] = getattr(e, a)
    return v


def set_diff(a: Figure, b: Figure) -> int:
    """Fewest edits turning a into b: one per changed attribute of a matched shape, one per
    shape added or removed (best matching over all pairings)."""
    ea, eb = list(a.elements), list(b.elements)
    m = max(len(ea), len(eb))
    ea += [None] * (m - len(ea))
    eb += [None] * (m - len(eb))

    def cost(x, y):
        if x is None or y is None:
            return 0 if x is y else 1
        return sum(getattr(x, k) != getattr(y, k) for k in ATTRS)
    return min(sum(cost(x, y) for x, y in zip(ea, perm)) for perm in permutations(eb))


def set_vector(fig: Figure) -> dict:
    """Surface features a candidate compares: shapes of each kind, shapes of each shade, total, the shape
    inside another one, and how the figure can be mirrored."""
    v = {"count": sum(e.count for e in fig.elements)}
    for t in SET_SHAPES:
        v[("kind", t)] = sum(e.count for e in fig.elements if e.type == t)
    for f in FILLS:
        v[("shade", f)] = sum(e.count for e in fig.elements if e.fill == f)
    inner = inner_shape(fig)
    v[("inner", "kind")], v[("inner", "shade")] = (inner.type, inner.fill) if inner else (None, None)
    v["nested"], v["axes"] = inner is not None, mirror_axes(fig)
    v["symmetric"] = bool(v["axes"])
    return v


def format_vector(rec: dict):
    """The attribute vector each format uses for the mode and odd-one-out checks."""
    fmt = rec["format"]
    if fmt == "matrix":
        layout = rec["model"]["layout"]
        return lambda f: matrix_vector(f, layout)
    return {"series": vector, "analogy": analogy_vector, "setclass": set_vector}[fmt]


# ---------------------------------------------------------------- checks shared by all formats

def _option_checks(rec: dict, options: list[Figure], diff) -> dict:
    """Options are distinct, each wrong one is a near miss with a named error, and the option set
    gives no clue to the key."""
    k, vec = LETTERS.index(rec["key"]), format_vector(rec)
    wrong = [i for i in range(len(options)) if i != k]
    diffs = {LETTERS[i]: diff(options[i], options[k]) for i in wrong}
    scores = mode_scores(options, vec)
    margin = max(scores[i] for i in wrong) - scores[k]
    iso = isolated_attributes(options, k, vec, defining_attributes(rec["model"].get("prop_a")))
    return {"distinct": len({o.canonical() for o in options}) == len(options) == 5,
            "attr_diffs": diffs,
            "attr_diffs_pass": all(1 <= d <= 2 for d in diffs.values()),
            "dcodes_pass": all(rec["dcodes"].get(LETTERS[i]) for i in wrong),
            "mode_scores": dict(zip(LETTERS, scores)),
            "mode_margin": margin,
            "mode_pass": margin >= 0,                 # the key never has the top score to itself
            "odd_one_out": {"pass": not iso, "attributes": iso}}     # the opposite clue


def _layout_check(stem: list[Figure | None], options: list[Figure]) -> dict:
    named = [(f"figure {i + 1}", f) for i, f in enumerate(stem) if f is not None]
    named += [(f"option {LETTERS[i]}", f) for i, f in enumerate(options)]
    problems = [f"{name}: {p}" for name, f in named for p in figure_problems(f)]
    return {"pass": not problems, "problems": problems}


def _answer_checks(rec: dict, options: list[Figure], sol: dict, model_key: Figure | None) -> dict:
    """Exactly one option matches the rule model, exactly one matches the solver, and it is the key."""
    pred = sol["prediction"]

    def matching(fig):
        return [LETTERS[i] for i, o in enumerate(options) if fig and o.canonical() == fig.canonical()]
    agree = pred is not None and model_key is not None and pred.canonical() == model_key.canonical()
    return {"unique": matching(model_key) == matching(pred) == [rec["key"]],
            "alt_rule": {"pass": agree, "ambiguous": sol["ambiguous"], "unexplained": sol["unexplained"]}}


def _option_difficulty(rec: dict, res: dict) -> list[str]:
    """How close the wrong options must be to the key at each level."""
    problems = []
    codes, diffs = rec["dcodes"], res["attr_diffs"]
    single = [x for x in diffs if "+" not in codes.get(x, "+")]
    if rec["difficulty"] == "Medium" and sum(codes[x] in ONE_RULE_CODES and diffs[x] == 1 for x in single) < 2:
        problems.append("fewer than two wrong options that fail only one rule")
    if rec["difficulty"] == "Hard":
        if len(single) < len(diffs):
            problems.append("a wrong option has more than one error")
        if res["mode_margin"] < 1:
            problems.append("key ties the top mode score (Hard needs a margin)")
    return problems


def _finish(res: dict) -> dict:
    res["passed"] = not failed_checks(res)
    return res


def failed_checks(res: dict) -> list[str]:
    out = []
    for name, v in res.items():
        if name in INFO or (v["pass"] if isinstance(v, dict) else v):
            continue
        detail = [str(x) for key in ("problems", "ambiguous", "unexplained", "drifting", "attributes")
                  for x in v.get(key, [])] if isinstance(v, dict) else []
        out.append(name + (f" ({'; '.join(detail)})" if detail else ""))
    return out


def _figs(dicts) -> list[Figure | None]:
    return [None if d is None else Figure.from_dict(d) for d in dicts]


# ---------------------------------------------------------------- checks by format

def check_series(rec: dict) -> dict:
    model = rec["model"]
    elements = tuple(Element.from_dict(e) for e in model["elements"])
    rules = tuple(Rule.from_dict(r) for r in model["rules"])
    stem, options = _figs(rec["stem"]), _figs(rec["options"])
    n = len(stem)
    key = options[LETTERS.index(rec["key"])]

    rebuilt, model_key = series_frames(elements, rules, n), frame(elements, rules, n)
    res = {"model_rebuild": all(a.canonical() == b.canonical() for a, b in zip(rebuilt, stem))
           and model_key.canonical() == key.canonical()}
    res |= _answer_checks(rec, options, solve(stem), model_key)

    # Every rule is shown often enough to be seen.
    problems = []
    for r in rules:
        changes = sum(r.applications(i) != r.applications(i - 1) for i in range(1, n))
        need = 2 if r.every > 1 else 3
        seq = [getattr(f.elements[r.element], r.attr) for f in rebuilt]
        if changes < need or len(set(map(repr, seq))) < 2:
            problems.append(f"{r.kind} on element {r.element}: {changes} changes shown, {need} needed")
    res["visibility"] = {"pass": not problems, "problems": problems}

    # Attributes without a rule stay constant.
    governed = {(r.element, r.attr) for r in rules}
    drift = [f"element {i} {a}" for i in range(len(elements)) for a in ATTRS
             if (i, a) not in governed and len({repr(getattr(f.elements[i], a)) for f in stem}) > 1]
    res["constants"] = {"pass": not drift, "drifting": drift}

    res |= _option_checks(rec, options, attr_diff)
    # A wrong option repeats a question figure, so "the only new figure" is no clue; and above Easy
    # the key itself is new, so it cannot be copied from the question.
    stem_keys = {f.canonical() for f in stem}
    copies = [x for x in res["attr_diffs"] if options[LETTERS.index(x)].canonical() in stem_keys]
    res["stem_copy"] = {"pass": bool(copies), "letters": copies}
    in_stem = key.canonical() in stem_keys
    res["key_new"] = {"pass": rec["difficulty"] == "Easy" or not in_stem, "in_stem": in_stem}
    res["layout"] = _layout_check(stem, options)

    rub = RUBRIC[rec["difficulty"]]
    problems = _option_difficulty(rec, res)
    if not rub["rules"][0] <= len(rules) <= rub["rules"][1]:
        problems.append(f"{len(rules)} rules, expected {rub['rules']}")
    if not rub["elements"][0] <= len(elements) <= rub["elements"][1]:
        problems.append(f"{len(elements)} elements, expected {rub['elements']}")
    res["difficulty"] = {"pass": not problems, "problems": problems}
    return _finish(res)


def check_matrix(rec: dict) -> dict:
    model = rec["model"]
    layout, missing = model["layout"], model["missing_cell"]
    rules = tuple(MatrixRule.from_dict(r) for r in model["rules"])
    cells, options = _figs(rec["stem"]), _figs(rec["options"])
    key = options[LETTERS.index(rec["key"])]

    feats = matrix_cells(layout, rules)
    rebuilt = [cell_figure(layout, f) for f in feats]
    res = {"model_rebuild": cells[missing] is None and rebuilt[missing].canonical() == key.canonical()
           and all(rebuilt[i].canonical() == cells[i].canonical() for i in range(9) if i != missing)}
    res |= _answer_checks(rec, options, solve_matrix(cells, missing), rebuilt[missing])

    # Every changing rule is visible in the two complete rows; set rules must show an overlap
    # there, or combining and cancelling would look the same.
    problems = []
    for r in rules:
        if r.kind in ("constant", "row_constant"):
            continue
        rows = [[feats[i * 3 + j][r.feature] for j in range(3)] for i in range(3) if i != missing // 3]
        if all(len({repr(v) for v in row}) == 1 for row in rows):
            problems.append(f"{r.kind} on {r.feature} does not change in the complete rows")
        if r.kind in ("union", "xor") and not any(row[0] & row[1] for row in rows):
            problems.append(f"{r.kind}: no complete row shows overlapping shapes")
    res["visibility"] = {"pass": not problems, "problems": problems}

    vec = format_vector(rec)
    res |= _option_checks(rec, options, lambda a, b: vector_diff(vec(a), vec(b)))
    res["layout"] = _layout_check(cells, options)

    counted = [r for r in rules if r.kind not in ("constant", "row_constant")]
    kinds = {r.kind for r in counted}
    most = max(sum(e.count for e in f.elements) for f in rebuilt)
    rub, level = RUBRIC[rec["difficulty"]], rec["difficulty"]
    problems = _option_difficulty(rec, res)
    lo, hi = rub["rules"]
    if level == "Hard" and kinds & {"union", "xor", "arithmetic"}:
        lo = 2
    if not lo <= len(counted) <= hi:
        problems.append(f"{len(counted)} rules, expected {lo}-{hi}")
    if level == "Easy" and not kinds <= {"progression"}:
        problems.append(f"Easy uses {sorted(kinds)}")
    if level == "Medium" and "distribution" not in kinds:
        problems.append("Medium matrix without a one-of-each rule")
    if not rub["elements"][0] <= most <= rub["elements"][1]:
        problems.append(f"up to {most} shapes per cell, expected {rub['elements']}")
    res["difficulty"] = {"pass": not problems, "problems": problems}
    return _finish(res)


def check_analogy(rec: dict) -> dict:
    transforms = tuple((k, _tuplify(p)) for k, p in rec["model"]["transforms"])
    A, B, C = _figs(rec["stem"])
    options = _figs(rec["options"])
    key = options[LETTERS.index(rec["key"])]

    tb, tkey = apply_sequence(transforms, as_tuples(A)), apply_sequence(transforms, as_tuples(C))
    res = {"model_rebuild": tb == as_tuples(B) and tkey == as_tuples(key)}
    res |= _answer_checks(rec, options, solve_analogy(A, B, C), from_tuples(tkey) if tkey is not None else None)

    # Every change is needed, both for the first pair and for the answer.
    problems = []
    for i, t in enumerate(transforms):
        rest = transforms[:i] + transforms[i + 1:]
        if apply_sequence(rest, as_tuples(A)) == tb:
            problems.append(f"{t[0]} does not show in the first pair")
        if apply_sequence(rest, as_tuples(C)) == tkey:
            problems.append(f"{t[0]} does not show in the answer")
    res["visibility"] = {"pass": not problems, "problems": problems}
    res["c_differs"] = {"pass": element_diff(A, C) >= 2, "attr_diff": element_diff(A, C)}
    res |= _option_checks(rec, options, element_diff)
    res["layout"] = _layout_check([A, B, C], options)

    rub = RUBRIC[rec["difficulty"]]["elements"]
    most = max(len(f.elements) for f in (A, B, C))
    n_rules = {"Easy": 1, "Medium": 2, "Hard": 3}[rec["difficulty"]]
    problems = _option_difficulty(rec, res)
    if len(transforms) != n_rules:
        problems.append(f"{len(transforms)} changes, expected {n_rules}")
    if not rub[0] <= most <= rub[1]:
        problems.append(f"up to {most} elements, expected {rub}")
    res["difficulty"] = {"pass": not problems, "problems": problems}
    return _finish(res)


def _tuplify(p):
    return tuple(_tuplify(x) for x in p) if isinstance(p, list) else p


SET_SHAPES_SHOWN = {"Easy": (1, 4), "Medium": (2, 4), "Hard": (3, 6)}
SET_LEVEL = {"Easy": ("count=",), "Medium": ("black=", "has:", "same_fill"),
             "Hard": ("black=white", "black>white", "white>black", "corners=", "inner=", "sym_lr", "sym_tb")}


def check_setclass(rec: dict) -> dict:
    model, level = rec["model"], rec["difficulty"]
    pa, pb = model["prop_a"], model["prop_b"]
    stem, options = _figs(rec["stem"]), _figs(rec["options"])
    set_a, set_b = stem[:6], stem[6:]
    key = options[LETTERS.index(rec["key"])]

    def only(p, q, figs):
        return all(property_holds(p, f) and not property_holds(q, f) for f in figs)
    res = {"sets_follow_rules": len(set_a) == len(set_b) == 6 and only(pa, pb, set_a) and only(pb, pa, set_b),
           "key_fits_a_only": only(pa, pb, [key]),
           "unique": [LETTERS[i] for i, o in enumerate(options) if property_holds(pa, o)] == [rec["key"]]}

    # Any other property that separates the sets must pick the key and nothing else.
    sep = separating_properties(set_a, set_b)
    other = {p: [LETTERS[i] for i, o in enumerate(options) if property_holds(p, o)] for p in sep if p != pa}
    clash = [f"{p} ({set_property(p)}) picks {', '.join(v) or 'no option'}"
             for p, v in other.items() if v != [rec["key"]]]
    res["alt_rule"] = {"pass": pa in sep and not clash, "separating": sep, "ambiguous": clash}
    # Whatever else the six Set A figures happen to share, the key shares too.
    missing = [set_property(p) for p in common_properties(set_a) if not property_holds(p, key)]
    res["key_looks_like_a"] = {"pass": not missing, "problems": missing}

    # Wrong options: some fit Set B, some fit neither set. When Set B is "any other number", all fit it.
    fits_b = {LETTERS[i]: property_holds(pb, o) for i, o in enumerate(options) if LETTERS[i] != rec["key"]}
    code_ok = all(rec["dcodes"].get(x) == ("D08" if b else "D09") for x, b in fits_b.items())
    res["d08_d09"] = {"pass": code_ok and any(fits_b.values()) and all(fits_b.values()) == ("!=" in pb)}

    variety = []
    for name, group, prop in (("Set A", set_a, pa), ("Set B", set_b, pb)):
        if len({f.canonical() for f in group}) < 6:
            variety.append(f"{name} repeats a figure")
        if not prop.startswith("count=") and len({sum(e.count for e in f.elements) for f in group}) < 2:
            variety.append(f"{name}: every figure has the same number of shapes")
        if len({tuple(sorted(e.type for e in f.elements)) for f in group}) < 3:
            variety.append(f"{name}: shape kinds hardly vary")
        if prop.split("=")[0] not in FILLS and len(
                {tuple(sorted(str(e.fill) for e in f.elements)) for f in group}) < 3:
            variety.append(f"{name}: shading hardly varies")
    res["variety"] = {"pass": not variety, "problems": variety}
    stem_keys = {f.canonical() for f in stem}
    res["options_new"] = not any(o.canonical() in stem_keys for o in options)
    res |= _option_checks(rec, options, set_diff)
    res["layout"] = _layout_check(stem, options)

    problems = []
    levels = list(SET_LEVEL)
    easier = [s for lv in levels[:levels.index(level) + 1] for s in SET_LEVEL[lv]]
    plain_b = pb.replace("!=", "=")
    if not any(pa.startswith(s) for s in SET_LEVEL[level]) or not any(plain_b.startswith(s) for s in easier):
        problems.append(f"properties {pa} / {pb} do not match {level}")
    most = max(sum(e.count for e in f.elements) for f in stem)
    rub = SET_SHAPES_SHOWN[level]
    if most > rub[1] or (level != "Easy" and most < rub[0]):
        problems.append(f"up to {most} shapes per figure, expected {rub}")
    if level == "Hard" and res["mode_margin"] < 1:
        problems.append("key ties the top mode score (Hard needs a margin)")
    res["difficulty"] = {"pass": not problems, "problems": problems}
    return _finish(res)


CHECKERS = {"series": check_series, "matrix": check_matrix, "analogy": check_analogy, "setclass": check_setclass}


def check_item(rec: dict) -> dict:
    return CHECKERS[rec["format"]](rec)
