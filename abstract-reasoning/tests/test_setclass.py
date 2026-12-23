import pytest

from abstract_engine.builders import setclass
from abstract_engine.checks import check_item, set_diff
from abstract_engine.model import Element, Figure
from abstract_engine.render import figure_problems
from abstract_engine.rules import inner_shape, mirror_axes, property_holds, property_library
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


def test_properties_of_the_inner_shape_and_of_places():
    f = Figure((Element("circle", "C", "large", "white"), Element("diamond", "C", "small", "black"), Element("square", "TL")))
    assert property_holds("inner=diamond", f) and property_holds("inner=black", f) and property_holds("inner!=circle", f)
    assert not property_holds("inner!=black", f) and not property_holds("inner=square", f)
    bare = fig(("circle", "TL", "grey"))
    assert not property_holds("inner=grey", bare) and not property_holds("inner!=black", bare)
    assert property_holds("look:grey circle", bare) and property_holds("nolook:black circle", bare)
    assert property_holds("at:TL", bare) and property_holds("empty:C", bare) and property_holds("line:top row", bare)
    assert property_holds("sym_d1", bare) and not property_holds("sym_lr", bare)


@pytest.mark.parametrize("pair", [("inner=black", "inner!=black"), ("inner=square", "inner!=square"),
                                  ("sym_lr", "sym_tb"), ("sym_tb", "sym_lr")])
def test_the_options_do_not_show_what_the_rule_is_about(monkeypatch, pair):
    """Every option has a shape inside another, or can be mirrored, so that alone does not pick the answer."""
    monkeypatch.setattr(setclass, "_pairs", lambda rng, level: pair)
    for seed in range(4):
        rec = setclass.build_setclass(seed, "Hard", "C")
        assert check_item(rec)["passed"]
        seen = inner_shape if pair[0].startswith("inner") else mirror_axes
        figs = [Figure.from_dict(d) for d in rec["stem"] + rec["options"]]
        assert all(seen(f) for f in figs)
        values = [seen(f) if pair[0] in ("sym_lr", "sym_tb") else (seen(f).type, seen(f).fill)[pair[0] == "inner=black"]
                  for f in figs[12:]]
        alone = [i for i, v in enumerate(values) if values.count(v) == 1]
        assert 2 not in alone or len(alone) > 1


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
