"""Rule catalogue as functions on element attributes.

Series rules (Rule) act on one attribute of one element:
  rotate     the element turns by a fixed step
  move       it steps along a track (the four corners, or the eight places around the edge)
  alternate  its shade, size or direction switches between two values
  progress   the number of copies rises or falls by a fixed step
Any of them can be slow: applied at every second step only. A turn or a move can also grow: one unit at
the first step, two at the second, three at the third.
Matrix rules (MatrixRule) set one feature of every cell of a 3x3 grid. Analogy transformations change
a whole figure. Set properties are true or false for a figure.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from .model import FILLS, TRACKS, TYPE_SPECS, Element, Figure

KIND_ATTRS = {
    "progress": ("count",),
    "rotate": ("orientation",),
    "move": ("position",),
    "alternate": ("fill", "size", "orientation"),
}


@dataclass(frozen=True)
class Rule:
    kind: str
    element: int                 # index into the model's element list
    attr: str
    step: int = 0                # degrees, track places or copies; + is clockwise or up
    track: str | None = None     # move only
    values: tuple = ()           # alternate only: the looks it goes through, two or three
    every: int = 1               # 2 = applied every second frame (a slow rule)
    phase: int = 0               # 0 .. every-1: which frames the slow rule changes on
    grow: bool = False           # rotate and move only: each step is one unit longer than the last

    def __post_init__(self):
        if self.kind not in KIND_ATTRS:
            raise ValueError(f"unknown rule kind {self.kind!r}")
        if self.attr not in KIND_ATTRS[self.kind]:
            raise ValueError(f"{self.kind} cannot act on {self.attr}")
        if self.every not in (1, 2) or not 0 <= self.phase < self.every:
            raise ValueError("every must be 1 or 2 and 0 <= phase < every")
        if self.grow and (self.kind not in ("rotate", "move") or self.every != 1):
            raise ValueError("only a turn or a move at every step can grow")
        if self.kind == "alternate":
            object.__setattr__(self, "values", tuple(self.values))
            if len(self.values) not in (2, 3) or len(set(self.values)) < len(self.values):
                raise ValueError("alternation needs two or three different values")
        elif self.step == 0:
            raise ValueError(f"{self.kind} needs a non-zero step")
        if self.kind == "move" and self.track not in TRACKS:
            raise ValueError(f"unknown track {self.track!r}")

    def applications(self, i: int) -> int:
        """How many times the rule has been applied by frame i (frame 0 = initial state)."""
        return (i + self.phase) // self.every

    def value(self, initial, n: int):
        """The attribute value after n applications, starting from `initial`."""
        if self.kind == "alternate":
            return self.values[n % len(self.values)]
        return self.shifted(initial, n * (n + 1) // 2 if self.grow else n)

    def shifted(self, initial, units: int):
        """The attribute value `units` steps on from `initial`."""
        if self.kind == "rotate":
            return (initial + units * self.step) % 360
        if self.kind == "move":
            t = TRACKS[self.track]
            return t[(t.index(initial) + units * self.step) % len(t)]
        return initial + units * self.step        # progress

    def to_dict(self) -> dict:
        d = {"kind": self.kind, "element": self.element, "attr": self.attr}
        if self.kind == "alternate":
            d["values"] = list(self.values)
        else:
            d["step"] = self.step
        if self.track:
            d["track"] = self.track
        if self.every > 1:
            d["every"], d["phase"] = self.every, self.phase
        if self.grow:
            d["grow"] = True
        return d

    @classmethod
    def from_dict(cls, d: dict) -> Rule:
        return cls(d["kind"], d["element"], d["attr"], d.get("step", 0), d.get("track"),
                   tuple(d.get("values", ())), d.get("every", 1), d.get("phase", 0), d.get("grow", False))


def check_start(elements: tuple[Element, ...], rules: tuple[Rule, ...]) -> list[str]:
    """Problems with a rule set: overlapping rules, or frame 0 not matching the elements."""
    problems, seen = [], set()
    for r in rules:
        if not 0 <= r.element < len(elements):
            problems.append(f"rule on missing element {r.element}")
            continue
        if (r.element, r.attr) in seen:
            problems.append(f"two rules on element {r.element} {r.attr}")
        seen.add((r.element, r.attr))
        init = getattr(elements[r.element], r.attr)
        if r.value(init, 0) != init:
            problems.append(f"rule on element {r.element} does not start from its {r.attr}")
    return problems


def element_at(e: Element, rules, i: int, apps: dict | None = None) -> Element:
    """Element e after applying its rules up to frame i; `apps` overrides the application count per rule."""
    attrs = e.to_dict()
    for r in rules:
        n = apps[r] if apps and r in apps else r.applications(i)
        attrs[r.attr] = r.value(getattr(e, r.attr), n)
    return Element(**attrs)


def frame(elements: tuple[Element, ...], rules: tuple[Rule, ...], i: int) -> Figure:
    return Figure(tuple(element_at(e, [r for r in rules if r.element == k], i)
                        for k, e in enumerate(elements)))


def series_frames(elements, rules, n: int) -> list[Figure]:
    return [frame(elements, rules, i) for i in range(n)]


# ---------------------------------------------------------------- matrix rules
#
# A matrix cell is described by features. Two layouts:
#   cluster  one cluster at the centre: type, size, fill, count
#   grid     one small shape on each of a set of grid points: type, size, fill, positions
# Each feature is set by exactly one MatrixRule acting along the rows.

MATRIX_SHAPES = ("circle", "square", "triangle", "diamond", "pentagon")
MATRIX_FEATURES = {"cluster": ("type", "size", "fill", "count"),
                   "grid": ("type", "size", "fill", "positions")}
ORDINAL = {"size": ("small", "medium", "large"), "fill": ("white", "grey", "black")}


@dataclass(frozen=True)
class MatrixRule:
    kind: str
    feature: str
    params: tuple                     # kind-specific, stored as nested tuples (see grid_values)

    def to_dict(self) -> dict:
        return {"kind": self.kind, "feature": self.feature, "params": _listify(self.params)}

    @classmethod
    def from_dict(cls, d: dict) -> "MatrixRule":
        return cls(d["kind"], d["feature"], _tuplify(d["params"]))


def _listify(x):
    return [_listify(v) for v in x] if isinstance(x, (tuple, list, frozenset)) else x


def _tuplify(x):
    return tuple(_tuplify(v) for v in x) if isinstance(x, list) else x


def ordinal_step(feature: str, value, d: int):
    if feature == "count":
        return value + d
    dom = ORDINAL[feature]
    i = dom.index(value) + d
    return dom[i] if 0 <= i < len(dom) else None


def grid_values(rule: MatrixRule) -> list[list]:
    """The 3x3 values a rule gives its feature. Positions are returned as frozensets."""
    k, p = rule.kind, rule.params
    if k == "constant":                                   # (value,)
        return [[p[0]] * 3 for _ in range(3)]
    if k == "row_constant":                               # (v_row0, v_row1, v_row2)
        return [[p[r]] * 3 for r in range(3)]
    if k == "progression":                                # (d, (start_row0, start_row1, start_row2))
        d, starts = p
        return [[ordinal_step(rule.feature, starts[r], d * c) for c in range(3)] for r in range(3)]
    if k == "distribution":                               # ((a, b, c), shift): row r is the values shifted r*shift
        values, shift = p
        return [[values[(c + shift * r) % 3] for c in range(3)] for r in range(3)]
    if k == "arithmetic":                                 # (op, ((a0, b0), (a1, b1), (a2, b2)))
        op, pairs = p
        return [[a, b, a + b if op == "+" else a - b] for a, b in pairs]
    if k in ("union", "xor"):                             # (((A0...), (B0...)), ...) per row
        rows = []
        for a, b in p:
            a, b = frozenset(a), frozenset(b)
            rows.append([a, b, a | b if k == "union" else a ^ b])
        return rows
    raise ValueError(f"unknown matrix rule {k!r}")


def cell_figure(layout: str, feats: dict) -> Figure:
    if layout == "cluster":
        return Figure((Element(feats["type"], "C", feats["size"], feats["fill"], 0, feats["count"]),))
    order = ("TL", "T", "TR", "L", "C", "R", "BL", "B", "BR")
    return Figure(tuple(Element(feats["type"], p, feats["size"], feats["fill"])
                        for p in order if p in feats["positions"]))


def matrix_cells(layout: str, rules: tuple[MatrixRule, ...]) -> list[dict]:
    """Feature dicts for the nine cells, row by row."""
    grids = {r.feature: grid_values(r) for r in rules}
    missing = set(MATRIX_FEATURES[layout]) - set(grids)
    if missing or len(grids) != len(rules):
        raise ValueError(f"every feature needs exactly one rule (missing {sorted(missing)})")
    return [{f: grids[f][i // 3][i % 3] for f in MATRIX_FEATURES[layout]} for i in range(9)]


# ---------------------------------------------------------------- analogy transformations
#
# Figures are handled as tuples of (type, position, size, fill, orientation) for speed; the
# solver tries thousands of transformation sequences per item.

_GRID = {p: (i % 3 - 1, i // 3 - 1) for i, p in enumerate(("TL", "T", "TR", "L", "C", "R", "BL", "B", "BR"))}
_FROM_XY = {v: k for k, v in _GRID.items()}
# Geometric transformations of the square (y points down): position map and orientation map.
GEOMETRIC = {
    "rotate90": (lambda x, y: (-y, x), lambda o: o + 90),
    "rotate180": (lambda x, y: (-x, -y), lambda o: o + 180),
    "rotate270": (lambda x, y: (y, -x), lambda o: o + 270),
    "reflectLR": (lambda x, y: (-x, y), lambda o: -o),
    "reflectTB": (lambda x, y: (x, -y), lambda o: 180 - o),
    "reflectD1": (lambda x, y: (y, x), lambda o: 270 - o),        # top-left to bottom-right diagonal
    "reflectD2": (lambda x, y: (-y, -x), lambda o: 90 - o),       # top-right to bottom-left diagonal
}
_INVERT = {"white": "black", "black": "white", "grey": "grey", None: None}
_SIZES = ("small", "medium", "large")


def as_tuples(fig: Figure) -> tuple:
    return tuple(sorted((e.type, e.position, e.size, e.fill, e.orientation) for e in fig.elements))


def from_tuples(t) -> Figure:
    return Figure(tuple(Element(ty, p, s, f, o) for ty, p, s, f, o in t))


def _orient(ty: str, o: int) -> int:
    spec = TYPE_SPECS[ty]
    return 0 if spec.rotation_step is None else o % spec.period


def _selects(el, sel) -> bool:
    attr, value = sel
    return el[{"type": 0, "position": 1, "size": 2, "fill": 3}[attr]] == value


def apply_transform(kind: str, param, els: tuple):
    """One transformation on a tuple figure; None if it does not apply. Questions are built from the
    geometric kinds, invert, size, remove, add and swap; the rest are other ways to read a pair of
    figures, which the solver tries as well."""
    if kind in GEOMETRIC:
        pos_fn, or_fn = GEOMETRIC[kind]
        return tuple(sorted((ty, _FROM_XY[pos_fn(*_GRID[p])], s, f, _orient(ty, or_fn(o)))
                            for ty, p, s, f, o in els))
    if kind in ("move_only", "turn_only"):                # one half of a geometric transformation
        pos_fn, or_fn = GEOMETRIC[param]
        return tuple(sorted((ty, _FROM_XY[pos_fn(*_GRID[p])] if kind == "move_only" else p, s, f,
                             _orient(ty, or_fn(o)) if kind == "turn_only" else o) for ty, p, s, f, o in els))
    if kind == "only":                                    # a transformation applied to some kinds of shape only
        (inner, inner_param), types = param
        chosen = tuple(e for e in els if e[0] in types)
        out = apply_transform(inner, inner_param, chosen) if chosen else None
        return None if out is None else tuple(sorted(out + tuple(e for e in els if e[0] not in types)))
    if kind == "only_look":                               # applied only to shapes with one place, size or shade
        (inner, inner_param), selection = param
        chosen = tuple(e for e in els if _selects(e, selection))
        out = apply_transform(inner, inner_param, chosen) if chosen else None
        return None if out is None else tuple(sorted(out + tuple(e for e in els if not _selects(e, selection))))
    if kind == "remove_extreme":                          # the largest or the smallest shape goes
        ranked = sorted(els, key=lambda e: _SIZES.index(e[2]), reverse=param == "largest")
        if len(ranked) < 2 or ranked[0][2] == ranked[1][2]:
            return None
        return tuple(e for e in els if e != ranked[0])
    if kind == "add_near":                                # a shape added at a place that depends on another shape
        (ty, s, f, o), anchor, where = param
        found = [e for e in els if anchor in (e[0], "the only shape")]
        if len(found) != 1 or (anchor == "the only shape" and len(els) != 1):
            return None
        x, y = _GRID[found[0][1]]
        spot = _FROM_XY.get(GEOMETRIC[where][0](x, y) if isinstance(where, str) else (x + where[0], y + where[1]))
        if spot is None or any(e[0] == ty or e[1] == spot for e in els):
            return None
        return tuple(sorted(els + ((ty, spot, s, f, o),)))
    if kind == "recolour":                                # ((from, to), ...)
        new = dict(param)
        return tuple(sorted((ty, p, s, new.get(f, f), o) for ty, p, s, f, o in els))
    if kind == "resize":                                  # every shape becomes this size
        return tuple(sorted((ty, p, param, f, o) for ty, p, s, f, o in els))
    if kind == "swap_places":                             # whatever is on two grid points
        a, b = param
        if not {a, b} <= {e[1] for e in els}:
            return None
        return tuple(sorted((ty, {a: b, b: a}.get(p, p), s, f, o) for ty, p, s, f, o in els))
    if kind == "invert":
        return tuple(sorted((ty, p, s, _INVERT[f], o) for ty, p, s, f, o in els))
    if kind == "size":
        out = []
        for ty, p, s, f, o in els:
            i = _SIZES.index(s) + param
            if not 0 <= i < 3:
                return None
            out.append((ty, p, _SIZES[i], f, o))
        return tuple(sorted(out))
    if kind == "remove":
        kept = tuple(e for e in els if not _selects(e, param))
        return kept if kept and len(kept) < len(els) else None
    if kind == "add":
        if any(e[0] == param[0] or e[1] == param[1] for e in els):
            return None
        return tuple(sorted(els + (tuple(param),)))
    if kind == "swap":
        a, b = param
        pa = [e[1] for e in els if e[0] == a]
        pb = [e[1] for e in els if e[0] == b]
        if len(pa) != 1 or len(pb) != 1:
            return None
        swap = {a: pb[0], b: pa[0]}
        return tuple(sorted((ty, swap.get(ty, p), s, f, o) for ty, p, s, f, o in els))
    raise ValueError(f"unknown transformation {kind!r}")


def apply_sequence(seq, els: tuple):
    for kind, param in seq:
        els = apply_transform(kind, param, els)
        if els is None:
            return None
    return els


# ---------------------------------------------------------------- set properties
#
# A property is an id string such as "count=3", "black>white" or "has:triangle".

SET_SHAPES = ("circle", "square", "triangle", "diamond", "pentagon")
CORNERS = {"circle": 0, "triangle": 3, "square": 4, "diamond": 4, "pentagon": 5,
           "bar": 4, "chevron": 6, "line": 0, "arrow": 0}
MIRRORS = {"sym_lr": "reflectLR", "sym_tb": "reflectTB", "sym_d1": "reflectD1", "sym_d2": "reflectD2"}
LINES = {"top row": ("TL", "T", "TR"), "bottom row": ("BL", "B", "BR"),
         "left column": ("TL", "L", "BL"), "right column": ("TR", "R", "BR")}


def _n_fill(fig, fill):
    return sum(e.count for e in fig.elements if e.fill == fill)


def mirror_axes(fig: Figure) -> tuple[str, ...]:
    """The lines along which a figure can be mirrored without changing."""
    els = as_tuples(fig)
    return tuple(name for name, reflect in MIRRORS.items() if apply_transform(reflect, None, els) == els)


def _n_corners(fig: Figure) -> int:
    return sum(CORNERS[e.type] * e.count for e in fig.elements)


def is_nested(fig: Figure) -> bool:
    return inner_shape(fig) is not None


def inner_shape(fig: Figure) -> Element | None:
    """The shape that sits inside another one, if there is one."""
    at = {}
    for e in fig.elements:
        if e.position in at:
            return min(e, at[e.position], key=lambda x: _SIZES.index(x.size))
        at[e.position] = e
    return None


def property_holds(pid: str, fig: Figure) -> bool:
    if pid.startswith("inner"):                           # both forms are about figures with a shape inside another
        inner, wanted = inner_shape(fig), pid.split("=")[1]
        return inner is not None and (wanted in (inner.type, inner.fill)) == ("!=" not in pid)
    if "!=" in pid:
        return not property_holds(pid.replace("!=", "="), fig)
    n = sum(e.count for e in fig.elements)
    for op in (">=", "<="):
        if op in pid:
            name, value = pid.split(op)
            have = n if name == "count" else _n_corners(fig) if name == "corners" else _n_fill(fig, name)
            return have >= int(value) if op == ">=" else have <= int(value)
    if "=" in pid and pid.split("=")[1].isdigit():
        name, value = pid.split("=")
        value = int(value)
        if name == "count":
            return n == value
        if name == "corners":
            return _n_corners(fig) == value
        return _n_fill(fig, name) == value
    if pid == "black=white":
        return _n_fill(fig, "black") == _n_fill(fig, "white")
    if pid == "black>white":
        return _n_fill(fig, "black") > _n_fill(fig, "white")
    if pid == "white>black":
        return _n_fill(fig, "white") > _n_fill(fig, "black")
    if pid.startswith("has:"):
        return any(e.type == pid[4:] for e in fig.elements)
    if pid.startswith("no:"):
        return not any(e.type == pid[3:] for e in fig.elements)
    if pid == "count_even":
        return n % 2 == 0
    if pid == "count_odd":
        return n % 2 == 1
    if pid == "corners_even":
        return _n_corners(fig) % 2 == 0
    if pid == "corners_odd":
        return _n_corners(fig) % 2 == 1
    if pid == "same_type":
        return len({e.type for e in fig.elements}) == 1
    if pid == "all_types_differ":
        return len({e.type for e in fig.elements}) == len(fig.elements)
    if pid == "same_fill":
        return len({e.fill for e in fig.elements}) == 1
    if pid == "same_size":
        return len({e.size for e in fig.elements}) == 1
    if pid.startswith("size:"):
        return any(e.size == pid[5:] for e in fig.elements)
    if pid.startswith("look:"):
        return any(f"{e.fill} {e.type}" == pid[5:] for e in fig.elements)
    if pid.startswith("nolook:"):
        return not any(f"{e.fill} {e.type}" == pid[7:] for e in fig.elements)
    if pid.startswith("at:"):
        return any(e.position == pid[3:] for e in fig.elements)
    if pid.startswith("empty:"):
        return not any(e.position == pid[6:] for e in fig.elements)
    if pid.startswith("line:"):
        return any(e.position in LINES[pid[5:]] for e in fig.elements)
    if pid.startswith("noline:"):
        return not any(e.position in LINES[pid[7:]] for e in fig.elements)
    if pid.startswith("centre:"):
        return any(e.position == "C" and e.fill == pid[7:] for e in fig.elements)
    if pid in MIRRORS:
        els = as_tuples(fig)
        return apply_transform(MIRRORS[pid], None, els) == els
    if pid == "nested":
        return is_nested(fig)
    raise ValueError(f"unknown set property {pid!r}")


@lru_cache(maxsize=1)
def property_library() -> tuple[str, ...]:
    """Every property the ambiguity check tries, thresholds such as "at least three shapes" included."""
    lib = [f"count={n}" for n in range(1, 7)]
    lib += [f"{f}={k}" for f in FILLS for k in range(7)]
    lib += [f"corners={c}" for c in range(31)]
    lib += ["black=white", "black>white", "white>black", "count_even", "count_odd", "corners_even",
            "corners_odd", "same_type", "all_types_differ", "same_fill", "same_size",
            *MIRRORS, "nested"]
    lib += [f"inner={x}" for x in (*FILLS, *SET_SHAPES)]
    lib += [f"{q}:{f} {t}" for q in ("look", "nolook") for f in FILLS for t in SET_SHAPES]
    lib += [f"{q}:{p}" for q in ("at", "empty") for p in _GRID] + [f"centre:{f}" for f in FILLS]
    lib += [f"{q}:{x}" for q in ("line", "noline") for x in LINES]
    lib += [f"size:{s}" for s in _SIZES]
    lib += [f"has:{t}" for t in SET_SHAPES] + [f"no:{t}" for t in SET_SHAPES]
    lib += [f"{q}{op}{k}" for q in ("count", *FILLS) for op in (">=", "<=") for k in range(1, 6)]
    lib += [f"corners{op}{k}" for op in (">=", "<=") for k in range(1, 30)]
    return tuple(lib)
