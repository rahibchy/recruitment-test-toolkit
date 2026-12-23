"""Questions from every builder: checks, rubric, reproducibility."""
import pytest

from abstract_engine.builders import FORMATS, build
from abstract_engine.checks import RUBRIC, check_item
from abstract_engine.model import HARD_TO_READ_TURNED, Figure
from abstract_engine.rules import property_holds

CASES = [(fmt, level, s) for fmt in FORMATS for level in ("Easy", "Medium", "Hard") for s in range(6)]


def make(case):
    fmt, level, s = case
    return build(fmt, 9000 + s, level, "ABCDE"[s % 5], (s * 2) % 9)


@pytest.fixture(scope="module")
def built():
    return {c: make(c) for c in CASES}


@pytest.mark.parametrize("case", CASES, ids=lambda c: "-".join(map(str, c)))
def test_question_passes_every_check(built, case):
    rec = built[case]
    res = check_item(rec)
    assert res["passed"], res
    assert rec["key"] == "ABCDE"[case[2] % 5]
    wrong = [x for x in "ABCDE" if x != rec["key"]]
    assert sorted(rec["why"]) == wrong and all(rec["why"].values())


def test_same_seed_same_question(built):
    for c in CASES[::7]:
        assert make(c) == built[c]


def test_a_second_correct_option_or_a_wrong_key_is_caught(built):
    for c in CASES[::5]:
        rec = built[c]
        k = "ABCDE".index(rec["key"])
        copied = list(rec["options"])
        copied[(k + 1) % 5] = copied[k]
        assert not check_item({**rec, "options": copied})["passed"]
        assert not check_item({**rec, "key": "ABCDE"[(k + 1) % 5]})["passed"]


def test_wrong_counts_stay_within_a_figure():
    """Hard sums of six shapes once offered a wrong option with seven."""
    for s in range(60):
        rec = build("matrix", s, "Hard", "A", 8)
        assert all(1 <= sum(e["count"] for e in f["elements"]) <= 6 for f in rec["options"])


def test_series_rubric(built):
    for (fmt, level, _), rec in built.items():
        if fmt == "series":
            lo, hi = RUBRIC[level]["rules"]
            assert lo <= len(rec["model"]["rules"]) <= hi
            if level == "Hard":
                assert all("+" not in c for c in rec["dcodes"].values())


def test_matrix_gap_is_where_it_was_asked(built):
    for (fmt, _, s), rec in built.items():
        if fmt == "matrix":
            gap = rec["model"]["missing_cell"]
            assert rec["stem"][gap] is None and sum(c is None for c in rec["stem"]) == 1
            combined = any(r["kind"] == "union" for r in rec["model"]["rules"])
            assert gap == (s * 2) % 9 or combined          # a combining rule fixes only the third column


def test_no_question_depends_on_a_turned_pentagon(built):
    for rec in built.values():
        for fig in rec["stem"] + rec["options"]:
            for e in fig["elements"] if fig else ():
                assert e["type"] not in HARD_TO_READ_TURNED or e["orientation"] == 0


def test_looser_readings_of_a_set_rule_never_pick_a_second_option(built):
    """If "more than two" or "an odd number" also separates the sets, it must point to the same option."""
    for (fmt, _, _), rec in built.items():
        if fmt != "setclass":
            continue
        figs = [Figure.from_dict(d) for d in rec["stem"]]
        options = [Figure.from_dict(d) for d in rec["options"]]
        for q in ("count", "black", "corners"):
            tests = [f"{q}{op}{k}" for op in (">=", "<=") for k in range(1, 30)]
            for p in tests + ["count_odd", "count_even", "corners_odd", "corners_even"]:
                if all(property_holds(p, f) for f in figs[:6]) and not any(property_holds(p, f) for f in figs[6:]):
                    assert ["ABCDE"[i] for i, o in enumerate(options) if property_holds(p, o)] == [rec["key"]]
