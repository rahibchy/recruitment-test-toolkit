"""3x3 grids with one cell missing. Any of the nine cells can be the gap; the caller chooses it, so
that a set of questions uses them all."""
from __future__ import annotations

from ..checks import matrix_vector
from ..distractors import choose_options, matrix_candidates
from ..model import POSITIONS
from ..render import figure_problems
from ..rules import MATRIX_SHAPES, MatrixRule, cell_figure, matrix_cells
from ..solvers import solve_matrix
from ..wording import explain_matrix
from .common import Reject, finish, search, solver_verdict

MAX_ATTEMPTS = 1000
SIZES = ("small", "medium", "large")
FILLS = ("white", "grey", "black")


def _static(rng, feature: str, dom, rows_ok: bool = True) -> MatrixRule:
    """The same everywhere, or the same across each row with a different value per row."""
    if rows_ok and rng.random() < 0.5:
        return MatrixRule("row_constant", feature, tuple(rng.sample(dom, 3)))
    return MatrixRule("constant", feature, (rng.choice(dom),))


def _dist(rng, feature: str, dom) -> MatrixRule:
    return MatrixRule("distribution", feature, (tuple(rng.sample(dom, 3)), rng.choice((1, -1))))


def _prog(rng, feature: str, starts=None) -> MatrixRule:
    d = rng.choice((1, -1))
    if feature == "count":
        if starts and d < 0:                      # a falling count must stay at 1 or more
            starts = tuple(s + 2 for s in starts)
        starts = starts or ((1, 1, 1) if d > 0 else (3, 3, 3))
    else:
        dom = SIZES if feature == "size" else FILLS
        starts = (dom[0] if d > 0 else dom[2],) * 3
    return MatrixRule("progression", feature, (d, tuple(starts)))


def _easy(rng):
    progs = rng.sample(["count", "size", "fill"], rng.choice((1, 2)))
    rules = [_prog(rng, f) for f in progs]
    rules.append(_static(rng, "type", MATRIX_SHAPES))
    if "size" not in progs:
        rules.append(MatrixRule("constant", "size", (rng.choice(("small", "medium")),)))
    if "fill" not in progs:
        rules.append(_static(rng, "fill", FILLS))
    if "count" not in progs:
        rules.append(MatrixRule("constant", "count", (rng.choice((1, 2, 3)),)))
    return "cluster", rules


def _medium(rng):
    rules = [_dist(rng, "type", MATRIX_SHAPES)]
    if rng.random() < 0.6:
        rules.append(_prog(rng, "count", rng.choice(((1, 1, 1), (1, 2, 1), (2, 1, 2), (2, 2, 2)))))
        rules.append(MatrixRule("constant", "size", (rng.choice(("small", "medium")),)))
    else:
        rules.append(_prog(rng, "size"))
        rules.append(MatrixRule("constant", "count", (rng.choice((2, 3)),)))
    rules.append(_dist(rng, "fill", FILLS) if rng.random() < 0.4 else _static(rng, "fill", FILLS))
    return "cluster", rules


def _set_rows(rng, op: str):
    rows = []
    for _ in range(3):
        for _try in range(100):
            a = frozenset(rng.sample(POSITIONS, rng.randint(1, 3)))
            b = frozenset(rng.sample(POSITIONS, rng.randint(1, 3)))
            c = a | b if op == "union" else a ^ b
            if a != b and a & b and c and len(c) <= 5 and c not in (a, b):
                rows.append((tuple(sorted(a)), tuple(sorted(b))))
                break
        else:
            raise Reject("design: could not draw set rows")
    return tuple(rows)


def _hard(rng):
    kind = rng.choices(("sets", "arith", "multi"), (3, 4, 3))[0]
    if kind == "sets":
        op = rng.choice(("union", "xor"))
        return "grid", [MatrixRule(op, "positions", _set_rows(rng, op)),
                        _dist(rng, "fill", FILLS),
                        _static(rng, "type", MATRIX_SHAPES),
                        MatrixRule("constant", "size", (rng.choice(("small", "medium")),))]
    if kind == "arith":
        op = rng.choice(("+", "-"))
        pairs = []
        for _ in range(3):
            if op == "+":
                a = rng.randint(1, 4)
                b = rng.randint(1, 5 - a) if a < 5 else 1
            else:
                a = rng.randint(3, 6)
                b = rng.randint(1, a - 1)
            pairs.append((a, b))
        rules = [MatrixRule("arithmetic", "count", (op, tuple(pairs))), _dist(rng, "type", MATRIX_SHAPES),
                 MatrixRule("constant", "size", (rng.choice(("small", "medium")),))]
        rules.append(_dist(rng, "fill", FILLS) if rng.random() < 0.5 else _static(rng, "fill", FILLS))
        return "cluster", rules
    return "cluster", [_dist(rng, "type", MATRIX_SHAPES), _dist(rng, "fill", FILLS),
                       _prog(rng, "count", rng.choice(((1, 2, 3), (2, 3, 1), (3, 1, 2), (2, 2, 2), (3, 3, 3)))),
                       MatrixRule("constant", "size", (rng.choice(("small", "medium")),))]


DESIGNS = {"Easy": _easy, "Medium": _medium, "Hard": _hard}


def _attempt(rng, difficulty: str, key_letter: str, missing: int) -> dict:
    layout, rules = DESIGNS[difficulty](rng)
    rules = tuple(sorted(rules, key=lambda r: r.feature))
    if any(r.kind == "union" for r in rules):
        missing = (missing // 3) * 3 + 2          # a union is only determined in its third column
    try:
        cells = matrix_cells(layout, rules)
        figs = [cell_figure(layout, f) for f in cells]
    except ValueError as exc:
        raise Reject(f"design: invalid cell ({exc})")
    for i, f in enumerate(figs):
        problems = figure_problems(f)
        if problems:
            raise Reject(f"layout: cell {i + 1}: {problems[0]}")
    stem = [f if i != missing else None for i, f in enumerate(figs)]
    key = figs[missing]
    solver_verdict(solve_matrix(stem, missing), key)
    cands = matrix_candidates(layout, rules, missing, cells)
    wrong = choose_options(key, cands, difficulty, rng, vector_fn=lambda f: matrix_vector(f, layout),
                           require_stem_copy=False)
    return finish("matrix", difficulty, key_letter, rng, stem=stem, key=key, wrong=wrong, family=_family(rules),
                  model={"layout": layout, "rules": [r.to_dict() for r in rules], "missing_cell": missing},
                  explanation=explain_matrix(layout, rules, missing, cells))


def _family(rules) -> str:
    """The changing features, for example "arithmetic_type" or "count_type"."""
    special = [{"union": "combine", "xor": "cancel"}.get(r.kind, r.kind) for r in rules
               if r.kind in ("union", "xor", "arithmetic")]
    return "_".join(special + [r.feature for r in rules if r.kind in ("progression", "distribution")])


def build_matrix(seed: int, difficulty: str, key_letter: str, missing: int = 8) -> dict:
    return search(lambda rng, _n: _attempt(rng, difficulty, key_letter, missing), seed, MAX_ATTEMPTS)
