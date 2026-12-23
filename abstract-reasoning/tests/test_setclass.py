from abstract_engine.checks import set_diff
from abstract_engine.model import Element, Figure
from abstract_engine.render import figure_problems
from abstract_engine.rules import property_holds, property_library
from abstract_engine.solvers import common_properties, separating_properties


def fig(*specs):
    """specs: (type, position, fill[, size])"""
    return Figure(tuple(Element(t, p, s[0] if s else "small", f) for t, p, f, *s in specs))


def test_properties_classify_options():
    # Set A has as many black as white shapes; Set B more black than white.
    a = fig(("circle", "TL", "black"), ("triangle", "TR", "black"), ("square", "C", "white"))
    b = fig(("square", "TL", "black"), ("circle", "TR", "white"),
            ("circle", "BL", "white"), ("triangle", "BR", "white"))
    c = fig(("diamond", "TL", "black"), ("circle", "TR", "black"),
            ("triangle", "BL", "white"), ("square", "BR", "white"))
    d = fig(("circle", "TL", "white"), ("triangle", "BR", "white"))
    e = fig(("triangle", "TL", "black"), ("square", "TR", "black"),
            ("circle", "BL", "black"), ("diamond", "BR", "white"))
    assert [property_holds("black=white", x) for x in (a, b, c, d, e)] == [False, False, True, False, False]
    assert [property_holds("black>white", x) for x in (a, b, c, d, e)] == [True, False, False, False, True]


def test_properties():
    f = fig(("triangle", "TL", "grey"), ("square", "TR", "grey"), ("pentagon", "C", "black"))
    assert property_holds("count=3", f) and property_holds("count_odd", f)
    assert property_holds("corners=12", f) and property_holds("grey=2", f)
    assert property_holds("has:pentagon", f) and property_holds("no:circle", f)
    sym = fig(("triangle", "TL", "grey"), ("triangle", "TR", "grey"), ("circle", "B", "black"))
    assert property_holds("sym_lr", sym) and not property_holds("sym_lr", f)


def test_nesting_is_allowed_only_with_clearance_and_contrast():
    ok = Figure((Element("circle", "C", "large", "white"), Element("circle", "C", "small", "black")))
    assert figure_problems(ok) == [] and property_holds("nested", ok)
    same = Figure((Element("square", "C", "large", "grey"), Element("circle", "C", "small", "grey")))
    assert any("same fill" in p for p in figure_problems(same))
    too_big = Figure((Element("circle", "C", "large", "white"), Element("square", "C", "medium", "black")))
    assert figure_problems(too_big)


def test_set_diff_uses_best_matching():
    a = fig(("circle", "TL", "white"), ("circle", "BR", "black"))
    b = fig(("circle", "BR", "black"), ("circle", "TL", "grey"))
    assert set_diff(a, b) == 1
    assert set_diff(a, fig(("circle", "TL", "white"))) == 1


def test_separating_properties():
    set_a = [fig(("circle", p, "black"), ("square", q, "white")) for p, q in (("TL", "BR"), ("T", "B"), ("L", "R"))]
    set_b = [fig(("circle", p, "black")) for p in ("TL", "C", "BR")]
    sep = separating_properties(set_a, set_b)
    assert "count=2" in sep and "has:square" in sep and "white=1" in sep and "count>=2" in sep


def test_thresholds():
    assert {"count>=3", "black<=2", "corners>=9"} <= set(property_library())
    f = fig(("circle", "TL", "black"), ("square", "BR", "black"))
    assert property_holds("black>=2", f) and property_holds("count<=2", f) and not property_holds("white>=1", f)
    assert "black>=2" in common_properties([f])
    assert property_holds("count!=3", f) and not property_holds("black!=2", f)
