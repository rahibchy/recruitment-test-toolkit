"""Series: five figures in a row, what comes next?

Each attempt draws a rule model for the difficulty level, builds the figures and the answer from it,
and runs every check. A design that fails is dropped and another is drawn from the same seeded
random stream, so a question depends only on its seed, difficulty and answer letter.
"""
from __future__ import annotations

from ..checks import RUBRIC, attr_diff
from ..distractors import choose_options, series_candidates
from ..model import FILLS, HARD_TO_READ_TURNED, POSITIONS, TRACKS, TYPE_SPECS, TYPES, Element, orientations
from ..render import figure_problems
from ..rules import Rule, check_start, series_frames
from ..solvers import solve
from ..wording import explain_series
from .common import Reject, finish, search, solver_verdict

STEM_LEN = 5
MAX_ATTEMPTS = 2000         # most Hard designs are dropped early, and cheaply
ELEMENTS = {"Easy": (1, 3), "Medium": (2, 4), "Hard": (3, 5)}   # Hard capped at 5 so moves stay legible
# At most one rule in a question is out of the ordinary: a slow one, one whose steps grow, or a cycle of three.
SPECIAL = {"Easy": {"": 1},
           "Medium": {"slow": 4, "growing": 2, "cycle": 2, "": 2},
           "Hard": {"slow": 5, "growing": 3, "cycle": 3, "": 1}}
# Hard families that almost never leave room for all the shapes, or give a usable set of options.
HARD_LEFT_OUT = ("move", "move_growing", "cycle_switch", "cycle_move_switch")
# A count progression needs a single centred cluster, which only the Easy rubric (1-3 elements) allows.
CLUSTER_CHANCE = {"Easy": 0.2, "Medium": 0.0, "Hard": 0.0}
KIND_WEIGHTS = {"Easy": {"rotate": 3, "move": 3, "alternate": 3},
                "Medium": {"rotate": 3, "move": 3, "alternate": 3},
                "Hard": {"rotate": 3, "move": 2, "alternate": 3}}


def _weighted(rng, weights: dict):
    keys = list(weights)
    return rng.choices(keys, [weights[k] for k in keys])[0]


def _size(rng, t: str, crowded: bool):
    sizes = TYPE_SPECS[t].sizes
    weights = {"small": 4, "medium": 5, "large": 1 if crowded else 3}
    return rng.choices(sizes, [weights[s] for s in sizes])[0]


def _fill(rng, t: str):
    return rng.choice(("white", "grey", "black")) if TYPE_SPECS[t].fillable else None


def _rotation_step(rng, t: str, difficulty: str) -> int:
    spec = TYPE_SPECS[t]
    if spec.rotation_step == 90 or spec.period == 180:
        step = spec.rotation_step                   # 90 for a triangle; 45 for a line or bar
    else:
        step = 90 if rng.random() < (0.7 if difficulty == "Hard" else 0.5) else 45
    return step * rng.choice((1, -1))


def _alternation(rng, e: dict, attr: str) -> tuple:
    t = e["type"]
    if attr == "fill":
        other = rng.choice([f for f in ("white", "grey", "black") if f != e["fill"]])
    elif attr == "size":
        other = rng.choice([s for s in TYPE_SPECS[t].sizes if s != e["size"]])
    else:
        spec = TYPE_SPECS[t]
        turns = (90,) if spec.period == 180 else (90, 180, 270)
        other = (e["orientation"] + rng.choice(turns)) % spec.period
    return (e[attr], other)


def _cycle(rng, e: dict, attr: str) -> tuple:
    """All three shades, or all three sizes, in some order that starts from the shape's own."""
    rest = [v for v in (FILLS if attr == "fill" else TYPE_SPECS[e["type"]].sizes) if v != e[attr]]
    return (e[attr], *rng.sample(rest, 2))


def _turns(t: str) -> bool:
    return bool(TYPE_SPECS[t].rotation_step) and t not in HARD_TO_READ_TURNED


def _direction(rng, t: str) -> int:
    return rng.choice(orientations(t)) if _turns(t) else 0


def _hosts(kind: str, e: dict, taken: set) -> list[str]:
    spec = TYPE_SPECS[e["type"]]
    if kind == "rotate":
        return ["orientation"] if _turns(e["type"]) and "orientation" not in taken else []
    if kind == "move":
        return ["position"] if e["count"] == 1 and "position" not in taken else []
    if kind == "alternate":
        attrs = []
        if spec.fillable:
            attrs.append("fill")
        if len(spec.sizes) > 1:
            attrs.append("size")
        if _turns(e["type"]):
            attrs.append("orientation")
        return [a for a in attrs if a not in taken]
    return []


def _cluster_design(rng, difficulty: str, n_rules: int):
    t = rng.choice(TYPES)
    up = rng.random() < 0.5
    e = {"type": t, "position": "C", "size": _size(rng, t, crowded=False), "fill": _fill(rng, t),
         "orientation": _direction(rng, t), "count": 1 if up else 6}
    rules = [Rule("progress", 0, "count", 1 if up else -1)]
    taken = {"count"}
    for _ in range(n_rules - 1):
        options = [(k, a) for k in ("rotate", "alternate") for a in _hosts(k, e, taken)]
        if not options:
            raise Reject("design: no room for another rule on the cluster")
        kind, attr = rng.choice(options)
        taken.add(attr)
        if kind == "rotate":
            rules.append(Rule("rotate", 0, "orientation", _rotation_step(rng, t, difficulty)))
        else:
            rules.append(Rule("alternate", 0, attr, values=_alternation(rng, e, attr)))
    return [e], rules


def _pick_special(rng, special: str, specs, els):
    """The rule that will grow or run through three looks."""
    def fits(kind, k, a):
        t = TYPE_SPECS[els[k]["type"]]
        if special == "growing":
            return kind == "move" or kind == "rotate" and t.rotation_step == 45 and t.period == 360
        return kind == "alternate" and (a == "fill" or a == "size" and len(t.sizes) == 3)
    able = [s for s in specs if fits(*s)]
    if not able:
        raise Reject(f"design: no rule for {special}")
    return rng.choice(able)


def _design(rng, difficulty: str):
    lo, hi = RUBRIC[difficulty]["rules"]
    special = _weighted(rng, SPECIAL[difficulty])
    n_rules = rng.randint(lo, hi)
    if rng.random() < CLUSTER_CHANCE[difficulty]:
        els, rules = _cluster_design(rng, difficulty, n_rules)
    else:
        n_el = rng.randint(*ELEMENTS[difficulty])
        types = rng.sample(TYPES, n_el)
        crowded = n_el > 2
        els = [{"type": t, "position": None, "size": _size(rng, t, crowded), "fill": _fill(rng, t),
                "orientation": _direction(rng, t), "count": 1} for t in types]
        taken = {k: set() for k in range(n_el)}
        specs = []                                   # (kind, element, attr)
        for _ in range(n_rules):
            for _try in range(20):
                kind = _weighted(rng, KIND_WEIGHTS[difficulty])
                hosts = [(k, a) for k in range(n_el) for a in _hosts(kind, els[k], taken[k])]
                if hosts:
                    k, a = rng.choice(hosts)
                    taken[k].add(a)
                    specs.append((kind, k, a))
                    break
            else:
                raise Reject("design: could not place every rule")
        odd = _pick_special(rng, special, specs, els) if special in ("growing", "cycle") else None
        # Positions: movers on tracks first, then static elements on points no mover visits.
        rules, visited = [], set()
        for kind, k, a in specs:
            if kind != "move":
                continue
            grow = (kind, k, a) == odd
            corners = not grow and rng.random() < (0.7 if difficulty == "Hard" else 0.5)
            tname = "corners4" if corners else "ring8"
            track = TRACKS[tname]
            free = [p for p in track if p not in {els[j]["position"] for j in range(n_el)}]
            if not free:
                raise Reject("design: no free start on the track")
            els[k]["position"] = rng.choice(free)
            els[k]["size"] = rng.choice([s for s in ("small", "medium") if s in TYPE_SPECS[els[k]["type"]].sizes])
            step = rng.choice((1, -1))
            i0 = track.index(els[k]["position"])
            units = (0, 1, 3, 6, 10, 15) if grow else range(-2, STEM_LEN + 3)
            visited |= {track[(i0 + step * m) % len(track)] for m in units}
            rules.append(Rule("move", k, "position", step, tname, grow=grow))
        static = [k for k in range(n_el) if els[k]["position"] is None]
        free = [p for p in POSITIONS if p not in visited]
        if len(free) < len(static):
            raise Reject("design: not enough free positions for the static elements")
        for k, p in zip(static, rng.sample(free, len(static))):
            els[k]["position"] = p
        for kind, k, a in specs:
            if kind == "rotate" and (kind, k, a) == odd:
                rules.append(Rule("rotate", k, "orientation", rng.choice((45, -45)), grow=True))
            elif kind == "rotate":
                rules.append(Rule("rotate", k, "orientation", _rotation_step(rng, els[k]["type"], difficulty)))
            elif kind == "alternate" and (kind, k, a) == odd:
                rules.append(Rule("alternate", k, a, values=_cycle(rng, els[k], a)))
            elif kind == "alternate":
                rules.append(Rule("alternate", k, a, values=_alternation(rng, els[k], a)))
    if special == "slow":
        i = rng.choice([i for i, r in enumerate(rules) if r.kind != "progress"])
        r = rules[i]
        rules[i] = Rule(r.kind, r.element, r.attr, r.step, r.track, r.values, 2, rng.randint(0, 1))
    try:
        elements = tuple(Element(**e) for e in els)
    except ValueError as exc:
        raise Reject(f"design: invalid element ({exc})")
    rules = tuple(sorted(rules, key=lambda r: (r.element, r.attr)))
    problems = check_start(elements, rules)
    if problems:
        raise Reject("design: " + "; ".join(problems))
    return elements, rules


def _attempt(rng, difficulty: str, key_letter: str) -> dict:
    elements, rules = _design(rng, difficulty)
    try:
        frames = series_frames(elements, rules, STEM_LEN + 1)
    except ValueError as exc:
        raise Reject(f"design: a frame is invalid ({exc})")
    stem, key = frames[:STEM_LEN], frames[STEM_LEN]
    # Cheapest tests first.
    if difficulty != "Easy" and any(f.canonical() == key.canonical() for f in stem):
        raise Reject("key in stem: every rule repeats within the stem, so the key can be copied")
    if min(attr_diff(f, key) for f in stem) > 2:
        raise Reject("stem copy: no stem figure within 2 attributes of the key")
    for i, f in enumerate(frames):
        problems = figure_problems(f)
        if problems:
            raise Reject(f"layout: frame {i + 1}: {problems[0]}")
    solver_verdict(solve(stem), key)
    names = {"rotate": "turn", "move": "move", "alternate": "switch", "progress": "count"}
    family = "_".join(sorted({"cycle" if len(r.values) == 3 else names[r.kind] for r in rules}))
    family += "_slow" if any(r.every > 1 for r in rules) else "_growing" if any(r.grow for r in rules) else ""
    if difficulty == "Hard" and family in HARD_LEFT_OUT:
        raise Reject("design: the catalogue leaves this family out")
    cands = series_candidates(elements, rules, STEM_LEN, stem, pairs=difficulty != "Hard")
    return finish("series", difficulty, key_letter, rng, stem=stem, key=key, family=family,
                  model={"elements": [e.to_dict() for e in elements], "rules": [r.to_dict() for r in rules]},
                  wrong=choose_options(key, cands, difficulty, rng),
                  explanation=explain_series(elements, rules, key))


def build_series(seed: int, difficulty: str, key_letter: str) -> dict:
    return search(lambda rng, _n: _attempt(rng, difficulty, key_letter), seed, MAX_ATTEMPTS)
