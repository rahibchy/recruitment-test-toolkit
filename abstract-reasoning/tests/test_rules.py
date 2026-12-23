import pytest

from abstract_engine.model import Element
from abstract_engine.rules import Rule, check_start, frame, series_frames


def test_rotation_movement_alternation_progression():
    els = (Element("arrow", "C"), Element("circle", "TL", "small", "black"),
           Element("square", "C", count=1))
    rot = Rule("rotate", 0, "orientation", 90)
    alt = Rule("alternate", 1, "fill", values=("black", "white"))
    mv = Rule("move", 1, "position", 1, "corners4")
    frames = series_frames(els[:2], (rot, alt, mv), 5)
    assert [f.elements[0].orientation for f in frames] == [0, 90, 180, 270, 0]
    assert [f.elements[1].fill for f in frames] == ["black", "white", "black", "white", "black"]
    assert [f.elements[1].position for f in frames] == ["TL", "TR", "BR", "BL", "TL"]
    prog = Rule("progress", 0, "count", 1)
    assert [f.elements[0].count for f in series_frames((els[2],), (prog,), 6)] == [1, 2, 3, 4, 5, 6]


def test_slow_rule_changes_every_second_frame():
    r = Rule("rotate", 0, "orientation", 90, every=2, phase=1)
    seq = [frame((Element("arrow"),), (r,), i).elements[0].orientation for i in range(6)]
    assert seq == [0, 90, 90, 180, 180, 270]


def test_growing_steps_and_a_cycle_of_three():
    els = (Element("arrow", "C"), Element("circle", "TL", "small", "white"))
    rules = (Rule("rotate", 0, "orientation", 45, grow=True), Rule("move", 1, "position", -1, "ring8", grow=True),
             Rule("alternate", 1, "fill", values=("white", "grey", "black")))
    frames = series_frames(els, rules, 6)
    assert [f.elements[0].orientation for f in frames] == [0, 45, 135, 270, 90, 315]     # 45, 90, 135, 180, 225
    assert [f.elements[1].position for f in frames] == ["TL", "L", "B", "TR", "BL", "T"]
    assert [f.elements[1].fill for f in frames] == ["white", "grey", "black"] * 2


def test_rule_round_trip():
    rules = (Rule("rotate", 0, "orientation", -45), Rule("move", 1, "position", 1, "ring8", every=2),
             Rule("alternate", 0, "size", values=("small", "large")),
             Rule("rotate", 0, "orientation", 45, grow=True))
    for r in rules:
        assert Rule.from_dict(r.to_dict()) == r


@pytest.mark.parametrize("kwargs", [
    {"kind": "spin", "element": 0, "attr": "orientation", "step": 90},
    {"kind": "rotate", "element": 0, "attr": "fill", "step": 90},
    {"kind": "rotate", "element": 0, "attr": "orientation", "step": 0},
    {"kind": "alternate", "element": 0, "attr": "fill", "values": ("black", "black")},
    {"kind": "move", "element": 0, "attr": "position", "step": 1, "track": "zigzag"},
    {"kind": "rotate", "element": 0, "attr": "orientation", "step": 90, "every": 3},
    {"kind": "rotate", "element": 0, "attr": "orientation", "step": 45, "every": 2, "grow": True},
    {"kind": "alternate", "element": 0, "attr": "fill", "values": ("black", "white"), "grow": True},
    {"kind": "alternate", "element": 0, "attr": "fill", "values": ("black", "white", "black")},
])
def test_invalid_rules_rejected(kwargs):
    with pytest.raises(ValueError):
        Rule(**kwargs)


def test_check_start_catches_bad_models():
    els = (Element("circle", "TL", fill="white"),)
    assert check_start(els, (Rule("alternate", 0, "fill", values=("black", "white")),))
    assert check_start(els, (Rule("move", 0, "position", 1, "corners4"),
                             Rule("move", 0, "position", -1, "ring8")))
    assert not check_start(els, (Rule("alternate", 0, "fill", values=("white", "black")),))
