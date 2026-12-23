"""Every template, many times, against a separate solution that reads only the printed question."""
import random
import re

import pytest
import solvers
from reading import check_working, numbers, option_value, table_of, text_of

from numerical_engine.engine import build
from numerical_engine.templates import TEMPLATES
from numerical_engine.text import Money

WANTED = 60
MONEY = Money("$")


def questions(template, wanted=WANTED, seed=90817):
    rng = random.Random(f"{seed}-{template.id}")
    found = {}
    for _ in range(30_000):
        q = build(template, rng, MONEY)
        if q:
            found[q["id"]] = q
            if len(found) == wanted:
                break
    return list(found.values())


def solve(q):
    solver, table, text = getattr(solvers, q["template"]), table_of(q), text_of(q)
    if q["template"] == "table_share_points":
        names = [row[0] for block in q["stem"] if block["type"] == "table" for row in block["rows"][1:]]
        return solver(numbers(text), table, text, names)
    return solver(numbers(text), table, text)


@pytest.mark.parametrize("template", TEMPLATES, ids=lambda t: t.id)
def test_template(template):
    made = questions(template)
    assert len(made) == WANTED, "too few different questions"
    for q in made:
        texts = {o["label"]: o["runs"][0]["text"] for o in q["options"]}
        values = {label: option_value(text) for label, text in texts.items()}
        expected = solve(q)
        where = f"{q['id']}: {text_of(q)} {texts}"
        assert [label for label, v in values.items() if v == expected] == [q["key"]], where
        assert list(texts) == list("ABCDE") and len(set(texts.values())) == len(set(values.values())) == 5, where
        assert set(q["wrong_reasons"]) == set("ABCDE") - {q["key"]} and all(q["wrong_reasons"].values()), where
        if not isinstance(expected, tuple):
            assert list(values.values()) == sorted(values.values()), where

        # the working is right, and it ends at the answer that is marked correct
        assert check_working(q["explanation"]) >= 1, f"nothing to check: {q['explanation']}"
        number = re.sub(r"^(Profit|Loss|Increase|Decrease) of ", "", texts[q["key"]])
        assert number in q["explanation"], (number, q["explanation"])

        # wording and typography
        everything = " ".join([text_of(q), q["explanation"], *texts.values(), *q["wrong_reasons"].values()])
        assert "  " not in everything and text_of(q).endswith("?"), where
        assert not re.search(r"-\d|(?<![\d,.])1[xy](?!\w)|\b0 [−+] \d*[xy]|\+ −|− −|None|Fraction|\{|\}", everything), everything
        assert not re.search(r"\b(taka|lakh|Tk|Dhaka)\b", everything), everything
        assert not re.search(r"(?<![\d.,])1 (days|hours|litres|minutes|percentage points)\b", everything), everything
        assert not re.search(r"\.\d{5,}", everything), everything
        assert len(text_of(q).split()) <= 75, where


def test_every_template_has_a_solver():
    ids = [t.id for t in TEMPLATES]
    assert len(ids) == len(set(ids))
    assert all(hasattr(solvers, i) for i in ids)


def test_the_check_on_workings_notices_a_mistake():
    assert check_working("Total = 2 × 30 = 60. Half = $60 ÷ 2 = $30.") == 2
    with pytest.raises(AssertionError):
        check_working("Total = 2 × 30 = 61.")
