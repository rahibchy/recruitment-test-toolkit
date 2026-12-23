"""Links between two shapes, and the two rules that go beyond a plain step or switch."""
import pytest

from abstract_engine.builders import series
from abstract_engine.checks import check_item
from abstract_engine.model import Element, Figure
from abstract_engine.rules import Rule, series_frames
from abstract_engine.solvers import broken_links, by_type, pointing, solve

RING = ("TL", "T", "TR", "R", "BR", "B", "BL", "L")


def test_pointing():
    arrow = Element("arrow", "C", orientation=45)
    assert pointing(arrow, Element("circle", "TR")) == "at" and pointing(arrow, Element("circle", "BL")) == "away"
    assert pointing(arrow, Element("circle", "T")) is None
    assert pointing(Element("circle", "C"), Element("arrow", "TR")) is None


def test_an_answer_that_breaks_a_link_between_shapes_is_noticed():
    frames = [{"arrow": Element("arrow", "C", orientation=45 * i), "circle": Element("circle", RING[(i + 1) % 8])}
              for i in range(5)]
    after = {"arrow": Element("arrow", "C", orientation=225), "circle": Element("circle", RING[6])}
    assert broken_links(frames, after) == []
    turned = {**after, "arrow": Element("arrow", "C", orientation=180)}
    assert any("points at" in text for text in broken_links(frames, turned))


def test_a_look_that_always_goes_with_another_look():
    looks = [("black", "small"), ("white", "large"), ("black", "small"), ("white", "large"), ("black", "small")]
    frames = [{"circle": Element("circle", "TL", fill=f), "square": Element("square", "BR", s)} for f, s in looks]
    good = {"circle": Element("circle", "TL", fill="white"), "square": Element("square", "BR", "large")}
    assert broken_links(frames, good) == []
    assert broken_links(frames, {**good, "square": Element("square", "BR", "small")})


def test_solver_follows_growing_steps_and_cycles():
    els = (Element("arrow", "C"), Element("circle", "TL", "small", "white"))
    rules = (Rule("rotate", 0, "orientation", -45, grow=True), Rule("move", 1, "position", 1, "ring8", grow=True),
             Rule("alternate", 1, "fill", values=("white", "black", "grey")))
    frames = series_frames(els, rules, 6)
    assert solve(frames[:5])["prediction"] == frames[5]
    assert solve(frames[:4])["prediction"] is None                  # four figures do not show enough
    assert by_type(Figure((els[1], Element("circle", "BR")))) is None


@pytest.mark.parametrize("level", ["Medium", "Hard"])
@pytest.mark.parametrize("special", ["growing", "cycle"])
def test_questions_with_growing_steps_or_a_cycle(monkeypatch, level, special):
    monkeypatch.setitem(series.SPECIAL, level, {special: 1})
    for seed in range(5):
        rec = series.build_series(seed, level, "B")
        assert check_item(rec)["passed"]
        assert special in rec["family"]
        rules = rec["model"]["rules"]
        assert sum(r.get("grow", False) or len(r.get("values", ())) == 3 for r in rules) == 1
        text = "five places come next" in rec["explanation"] or "so 225° comes next" in rec["explanation"]
        assert text if special == "growing" else "and back to" in rec["explanation"]
