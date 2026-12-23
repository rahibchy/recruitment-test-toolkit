"""The series checks and solver, on one question written by hand."""
import copy

from abstract_engine.checks import LETTERS, check_series, isolated_attributes, mode_scores
from abstract_engine.model import Element, Figure
from abstract_engine.rules import Rule, frame, series_frames
from abstract_engine.solvers import solve


def example1():
    """Arrow turns 90° clockwise; circle alternates black/white. Key B."""
    els = (Element("arrow", "C", "large"), Element("circle", "TR", "small", "black"))
    rules = (Rule("rotate", 0, "orientation", 90), Rule("alternate", 1, "fill", values=("black", "white")))
    stem = series_frames(els, rules, 5)

    def opt(orient, fill):
        return Figure((Element("arrow", "C", "large", None, orient), Element("circle", "TR", "small", fill)))

    options = [opt(180, "black"), opt(90, "white"), opt(270, "black"), opt(90, "black"), opt(180, "white")]
    rec = {"id": "EX1", "format": "series", "difficulty": "Easy",
           "model": {"elements": [e.to_dict() for e in els], "rules": [r.to_dict() for r in rules]},
           "stem": [f.to_dict() for f in stem], "options": [f.to_dict() for f in options], "key": "B",
           "dcodes": {"A": "D02+D01", "C": "D03+D01", "D": "D01", "E": "D02"}, "why": {}}
    return rec, els, rules


def test_example1_key_follows_from_rules():
    rec, els, rules = example1()
    assert frame(els, rules, 5).canonical() == Figure.from_dict(rec["options"][1]).canonical()
    stem = [Figure.from_dict(d) for d in rec["stem"]]
    assert solve(stem)["prediction"].canonical() == Figure.from_dict(rec["options"][1]).canonical()


def test_example1_mode_scores():
    rec, _, _ = example1()
    scores = mode_scores([Figure.from_dict(d) for d in rec["options"]])
    assert dict(zip(LETTERS, scores)) == {"A": 3, "B": 2, "C": 2, "D": 3, "E": 2}


def test_example1_passes_every_check():
    rec, _, _ = example1()
    res = check_series(rec)
    assert res["passed"], res
    assert res["stem_copy"]["letters"] == ["A"]          # (A) repeats figure 3
    assert res["attr_diffs"] == {"A": 2, "C": 2, "D": 1, "E": 1}
    assert res["mode_margin"] == 1


def test_two_correct_options_fail_uniqueness():
    rec, _, _ = example1()
    rec["options"][3] = copy.deepcopy(rec["options"][1])
    res = check_series(rec)
    assert not res["unique"] and not res["distinct"] and not res["passed"]


def test_wrong_key_fails():
    rec, _, _ = example1()
    rec["key"] = "D"
    assert not check_series(rec)["passed"]


def test_solver_accepts_a_clear_stem():
    stem = [Figure((Element("arrow", orientation=o),)) for o in (0, 90, 0, 90, 0)]
    assert solve(stem)["prediction"].elements[0].orientation == 90


def test_ambiguous_stem_is_rejected_by_solver():
    # white, white, black, white, white: "repeats every 3" predicts black, "repeats every 4" white.
    stem = [Figure((Element("circle", fill=f),)) for f in ("white", "white", "black", "white", "white")]
    sol = solve(stem)
    assert sol["prediction"] is None
    (amb,) = sol["ambiguous"]
    assert amb["attr"] == "fill" and set(amb["predictions"].values()) == {"white", "black"}


def test_unexplained_stem_is_rejected_by_solver():
    stem = [Figure((Element("arrow", orientation=o),)) for o in (0, 0, 0, 0, 90)]
    sol = solve(stem)
    assert sol["prediction"] is None and sol["unexplained"]


def test_solver_needs_followable_elements():
    stem = [Figure((Element("circle", "TL"), Element("circle", "BR")))] * 5
    assert solve(stem)["prediction"] is None


def test_mode_check_flags_key_with_top_score():
    rec, _, _ = example1()
    # Replace the options with single-attribute variants of the key: the key gets the unique top score.
    key = Figure.from_dict(rec["options"][1])
    def opt(orient, fill):
        return Figure((Element("arrow", "C", "large", None, orient), Element("circle", "TR", "small", fill)))
    rec["options"] = [f.to_dict() for f in (opt(180, "white"), key, opt(270, "white"), opt(90, "black"),
                                            opt(0, "white"))]
    res = check_series(rec)
    assert not res["mode_pass"]


def test_odd_one_out_is_detected():
    def c(n, fill):
        return Figure((Element("circle", fill=fill, count=n),))
    key = c(2, "white")
    others = [c(4, f) for f in ("white", "grey", "black", "white")]
    assert isolated_attributes([key] + others, 0) == ["('circle', 'count')"]     # only the key has 2
    fine = [others[0], c(2, "black"), others[2], others[3]]
    assert isolated_attributes([key] + fine, 0) == []
    # On a defining attribute it is enough that another option is also unique.
    mixed = [c(n, f) for n, f in ((4, "white"), (4, "grey"), (3, "black"), (5, "white"))]
    assert isolated_attributes([key] + mixed, 0) == ["('circle', 'count')"]
    assert isolated_attributes([key] + mixed, 0, defining=[(("circle", "count"),)]) == []
