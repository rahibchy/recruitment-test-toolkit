"""Plain-English descriptions of figures, rules and answers."""
from __future__ import annotations

from .model import ATTRS, FILLS, HARD_TO_READ_TURNED, POSITIONS, TYPE_SPECS, Element, Figure
from .rules import CORNERS, GEOMETRIC, MatrixRule, Rule, inner_shape, property_holds

PLACES = {"TL": "in the top-left corner", "T": "at the top", "TR": "in the top-right corner",
          "L": "on the left", "C": "in the centre", "R": "on the right",
          "BL": "in the bottom-left corner", "B": "at the bottom", "BR": "in the bottom-right corner"}
DIRECTIONS = {0: "up", 45: "up and right", 90: "right", 135: "down and right",
              180: "down", 225: "down and left", 270: "left", 315: "up and left"}
SLANTS = {0: "upright", 45: "slanting up to the right", 90: "lying flat", 135: "slanting down to the right"}
CHANGES = {"rotate90": "turned 90° clockwise", "rotate180": "turned 180°", "rotate270": "turned 90° anticlockwise",
           "reflectLR": "mirrored left to right", "reflectTB": "mirrored top to bottom",
           "reflectD1": "mirrored along a diagonal", "reflectD2": "mirrored along the other diagonal"}
NUMBERS = ("no", "one", "two", "three", "four", "five", "six")


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def join(parts: list[str], last: str = "and") -> str:
    return parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])} {last} {parts[-1]}"


def article(phrase: str) -> str:
    return f"{'an' if phrase[0] in 'aeiou' else 'a'} {phrase}"


def shapes(n: int, name: str = "shape") -> str:
    return f"{NUMBERS[n]} {name}{'' if n == 1 else 's'}"


# ---------------------------------------------------------------- figures

def name(e: Element) -> str:
    return f"the {e.type}s" if e.count > 1 else f"the {e.type}"


def value(e: Element, attr: str, v) -> str:
    if attr == "position":
        return PLACES[v]
    if attr == "orientation":
        return SLANTS[v] if TYPE_SPECS[e.type].period == 180 else f"pointing {DIRECTIONS[v]}"
    return str(v)


def describe_element(e: Element) -> str:
    """For example "a small black triangle pointing up in the top-left corner"."""
    look = " ".join(x for x in (e.size, e.fill, e.type) if x)
    turns = TYPE_SPECS[e.type].rotation_step and e.type not in HARD_TO_READ_TURNED
    turn = f" {value(e, 'orientation', e.orientation)}" if turns else ""
    if e.count > 1:
        return f"{NUMBERS[e.count]} {look}s{turn}"
    return f"{article(look)}{turn} {PLACES[e.position]}"


def describe_figure(fig: Figure) -> str:
    return join([describe_element(e) for e in fig.elements])


def differences(fig: Figure, key: Figure) -> str:
    """How a series option differs from the answer, element by element."""
    parts = []
    for e, k in zip(fig.elements, key.elements, strict=True):
        wrong = [attr for attr in ATTRS if getattr(e, attr) != getattr(k, attr)]
        if "count" in wrong:
            wrong.remove("count")
            parts.append(f"there should be {shapes(k.count, k.type)}")
        if wrong:
            parts.append(f"{name(k)} should be " + join([value(k, attr, getattr(k, attr)) for attr in wrong]))
    return " and ".join(parts)


# ---------------------------------------------------------------- series

def series_rule(rule: Rule, e: Element) -> str:
    many = e.count > 1
    when = "at every second step" if rule.every > 1 else "at each step"
    way = "clockwise" if rule.step > 0 else "anticlockwise"
    if rule.grow and rule.kind == "rotate":
        turns = [f"{n * abs(rule.step)}°" for n in range(1, 6)]
        return f"{name(e)} turns {way}, further each time: {join(turns[:4], 'and then')}, so {turns[4]} comes next"
    if rule.grow:
        return (f"{name(e)} moves {way} around the edge, one place further each time: {join(list(NUMBERS[1:5]), 'and then')} "
                f"places, so five places come next")
    if rule.kind == "rotate":
        return f"{name(e)} turn{'' if many else 's'} {abs(rule.step)}° {way} {when}"
    if rule.kind == "move":
        path = f"one corner {way}" if rule.track == "corners4" else f"one place {way} around the edge"
        return f"{name(e)} moves {path} {when}"
    if rule.kind == "alternate":
        if len(rule.values) == 3:
            a, b, c = rule.values
            return f"{name(e)} goes from {a} to {b} to {c} and back to {a}, one change {when}"
        first, second = (value(e, rule.attr, v) for v in rule.values)
        return f"{name(e)} switch{'' if many else 'es'} between {first} and {second} {when}"
    return f"the number of {e.type}s goes {'up' if rule.step > 0 else 'down'} by {NUMBERS[abs(rule.step)]} {when}"


def explain_series(elements: list[Element], rules: list[Rule], key: Figure) -> str:
    lines = [cap(series_rule(r, elements[r.element])) + "." for r in rules]
    ruled = {r.element for r in rules}
    still = [name(e) for i, e in enumerate(elements) if i not in ruled]
    if still:
        lines.append(f"{cap(join(still))} {'does' if len(still) == 1 else 'do'} not change.")
    parts = []
    for i in sorted(ruled):
        e = key.elements[i]
        states = [value(e, r.attr, getattr(e, r.attr)) for r in rules if r.element == i and r.attr != "count"]
        if any(r.element == i and r.attr == "count" for r in rules):
            verb = "is" if e.count == 1 else "are"
            parts.append(f"there {verb} {shapes(e.count, e.type)}" + (f", {join(states)}" if states else ""))
        else:
            parts.append(f"{name(e)} {'are' if e.count > 1 else 'is'} {join(states)}")
    return " ".join(lines) + f" So in the next figure {join(parts)}."


# ---------------------------------------------------------------- matrices

FEATURES = {"type": "kind of shape", "size": "size", "fill": "shading", "count": "number of shapes",
            "positions": "places that are filled"}


def matrix_rule(r: MatrixRule) -> str:
    f = r.feature
    if r.kind == "row_constant":
        return f"each row has its own {FEATURES[f]}"
    if r.kind == "progression":
        up = r.params[0] > 0
        return "from left to right, " + {
            "count": f"each cell has one shape {'more' if up else 'fewer'} than the cell before it",
            "size": f"the shapes get one size {'larger' if up else 'smaller'}",
            "fill": "the shading gets " + ("darker, from white to grey to black" if up
                                           else "lighter, from black to grey to white"),
        }[f]
    if r.kind == "distribution":
        x, y, z = r.params[0]
        what = f"one cell of {x}s, one of {y}s and one of {z}s" if f == "type" else f"one {x}, one {y} and one {z} cell"
        return f"every row and every column has {what}"
    if r.kind == "arithmetic":
        return ("in each row, the number of shapes in the third cell is the first number "
                + ("plus" if r.params[0] == "+" else "minus") + " the second")
    if r.kind == "union":
        return "in each row, the third cell fills every place that is filled in the first or the second cell"
    if r.kind == "xor":
        return ("in each row, the third cell fills the places that are filled in only one of the first two cells; "
                "places filled in both are left empty")
    return f"the {FEATURES[f]} is the same in every cell"


def describe_cell(layout: str, feats: dict) -> str:
    look = f"{feats['size']} {feats['fill']} {feats['type']}"
    if layout == "cluster":
        return shapes(feats["count"], look)
    places = [PLACES[p] for p in POSITIONS if p in feats["positions"]]
    return f"{shapes(len(places), look)}, {join(places)}"


def explain_matrix(layout: str, rules: list[MatrixRule], missing: int, cells: list[dict]) -> str:
    order = {"arithmetic": 0, "union": 0, "xor": 0, "distribution": 1, "progression": 2, "row_constant": 3}
    active = sorted((r for r in rules if r.kind != "constant"), key=lambda r: order[r.kind])
    lines = [cap(matrix_rule(r)) + "." for r in active]
    fixed = [FEATURES[r.feature] for r in rules if r.kind == "constant"]
    if fixed:
        lines.append(f"The {join(fixed)} {'is' if len(fixed) == 1 else 'are'} the same in every cell.")
    row, col = divmod(missing, 3)
    for r in active:
        if r.kind == "arithmetic":
            nums = ["?" if j == col else str(cells[row * 3 + j]["count"]) for j in range(3)]
            lines.append(f"In row {row + 1}, {nums[0]} {'+' if r.params[0] == '+' else '−'} {nums[1]} = {nums[2]}, "
                         f"so the gap needs {shapes(cells[missing]['count'])}.")
    return " ".join(lines) + (f" The gap is in row {row + 1}, column {col + 1}, so it needs "
                              f"{describe_cell(layout, cells[missing])}.")


# ---------------------------------------------------------------- analogies

def change(kind: str, param) -> str:
    if kind in GEOMETRIC:
        return f"the whole figure is {CHANGES[kind]}"
    if kind == "invert":
        return "black and white swap"
    if kind == "size":
        return f"every shape gets one size {'larger' if param > 0 else 'smaller'}"
    if kind == "remove":
        return f"the {param[1]} is removed"
    if kind == "add":
        ty, position, size, fill, orientation = param
        return f"{describe_element(Element(ty, position, size, fill, orientation))} is added"
    return f"the {param[0]} and the {param[1]} swap places"


def explain_analogy(transforms, key: Figure) -> str:
    changes = [change(k, p) for k, p in transforms]
    return (f"From the first figure to the second, {join(changes, 'and then')}. "
            f"The same change{'' if len(changes) == 1 else 's'} to the third figure "
            f"give{'s' if len(changes) == 1 else ''} {describe_figure(key)}.")


# ---------------------------------------------------------------- set classification

def set_property(pid: str) -> str:
    """Reads after "every figure ..."."""
    if ">=" in pid or "<=" in pid:
        thing, k = pid.replace("<=", ">=").split(">=")
        limit = "least" if ">=" in pid else "most"
        return f"has at {limit} {k} {'' if thing == 'count' else thing + ' '}shapes"
    head, _, tail = pid.partition("=")
    if head == "count" and tail:
        return f"has exactly {shapes(int(tail))}"
    if head in ("black", "white", "grey") and tail.isdigit():
        return f"has no {head} shapes" if tail == "0" else f"has exactly {shapes(int(tail), head + ' shape')}"
    if head == "corners" and tail:
        return f"has {tail} corners in total, adding up all its shapes"
    if pid.startswith("size:"):
        return f"has a {pid[5:]} shape"
    if pid.startswith("inner"):
        look = pid.split("=")[1]
        if look in FILLS:
            return f"has a shape inside another, and the inner one is {'not ' if '!' in pid else ''}{look}"
        return f"has a {'shape other than a ' if '!' in pid else ''}{look} inside another shape"
    for start, text in (("look:", "has a {}"), ("nolook:", "has no {}"), ("line:", "has a shape in the {}"),
                        ("noline:", "has nothing in the {}"), ("centre:", "has a {} shape in the centre")):
        if pid.startswith(start):
            return text.format(pid[len(start):])
    if pid.startswith(("at:", "empty:")):
        what, place = pid.split(":")
        return f"has {'a shape' if what == 'at' else 'nothing'} {PLACES[place]}"
    return {"black=white": "has as many black shapes as white shapes",
            "black>white": "has more black shapes than white shapes",
            "white>black": "has more white shapes than black shapes",
            "count_even": "has an even number of shapes", "count_odd": "has an odd number of shapes",
            "corners_even": "has an even number of corners", "corners_odd": "has an odd number of corners",
            "same_type": "has shapes of one kind only", "all_types_differ": "has no two shapes of the same kind",
            "same_fill": "has all its shapes in the same shade", "same_size": "has all its shapes in one size",
            "sym_lr": "has matching left and right halves, like a mirror image",
            "sym_tb": "has matching top and bottom halves, like a mirror image",
            "sym_d1": "can be mirrored along the diagonal from the top left",
            "sym_d2": "can be mirrored along the diagonal from the top right",
            "nested": "has one shape inside another",
            }.get(pid) or ("contains " + article(pid[4:]) if pid.startswith("has:") else f"has no {pid[3:]}")


def _evidence(pid: str, fig: Figure) -> str:
    """What to look at in one figure to decide whether it has the property."""
    if pid.startswith("corners"):
        parts = [f"{e.type} {CORNERS[e.type]}" for e in fig.elements]
        return f"has {sum(CORNERS[e.type] for e in fig.elements)} corners ({', '.join(parts)})"
    fills = [e.fill for e in fig.elements]
    if pid in ("black=white", "black>white", "white>black"):
        return f"has {fills.count('black')} black and {fills.count('white')} white"
    if pid.startswith("black="):
        return f"has {shapes(fills.count('black'), 'black shape')}"
    if pid.startswith("count="):
        return f"has {shapes(len(fills))}"
    if pid.startswith("has:"):
        n = sum(e.type == pid[4:] for e in fig.elements)
        return f"has {shapes(n, pid[4:])}"
    if pid.startswith("inner"):
        inner = inner_shape(fig)
        return f"has a {inner.fill} {inner.type} inside another shape" if inner else "has no shape inside another"
    if pid in ("sym_lr", "sym_tb"):
        halves = "left and right" if pid == "sym_lr" else "top and bottom"
        return (f"has matching {halves} halves" if property_holds(pid, fig)
                else f"has {halves} halves that do not match")
    raise ValueError(f"no evidence text for {pid!r}")


def explain_set(prop_a: str, prop_b: str, key: Figure) -> str:
    b = f"Every figure in Set B {set_property(prop_b)}." if prop_b.startswith("inner") else \
        "No figure in Set B does." if "!=" in prop_b else f"Every figure in Set B {set_property(prop_b)}."
    if prop_a == "black=0":
        b = "Every figure in Set B has at least one."
    return (f"Every figure in Set A {set_property(prop_a)}. {b} "
            f"The answer {_evidence(prop_a, key)}, so it belongs to Set A.")


def explain_set_option(prop_a: str, prop_b: str, fig: Figure, fits_b: bool) -> str:
    seen = _evidence(prop_a, fig)
    if "!=" in prop_b:
        return f"It {seen}, so it is not in Set A."
    other = _evidence(prop_b, fig)
    if fits_b:
        return f"It {seen}, so it is not in Set A. " + ("It fits Set B." if other == seen else
                                                        f"It {other}, so it fits Set B.")
    return f"It {seen}, so it is not in Set A. " + ("It does not fit Set B either." if other == seen else
                                                    f"It {other}, so it does not fit Set B either.")
