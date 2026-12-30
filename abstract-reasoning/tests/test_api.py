"""The public functions, against docs/QUESTION_FORMAT.md."""
import io
import json
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from PIL import Image

from abstract_engine import (
    TOPICS,
    catalogue,
    check_question,
    figure_parts,
    generate,
    generate_plan,
    question_png,
    question_svg,
)

COUNTS = {"Easy": 5, "Medium": 5, "Hard": 6}
CONTRACT_KEYS = {"id", "type", "topic", "template", "difficulty", "stem", "options", "options_layout", "key",
                 "explanation", "wrong_reasons", "images", "source"}


@pytest.fixture(scope="module")
def questions():
    return generate(COUNTS, seed=11)


def ids(qs):
    return [q["id"] for q in qs]


def test_shape_of_a_question(questions):
    for q in questions:
        assert CONTRACT_KEYS <= set(q)
        assert q["type"] == "abstract" and q["options_layout"] == "image" and q["source"] == "abstract-engine"
        assert [o["label"] for o in q["options"]] == list("ABCDE") and all(o["runs"] == [] for o in q["options"])
        assert [b["type"] for b in q["stem"]] == ["paragraph", "image"]
        assert q["stem"][0]["runs"][0]["text"]
        assert list(q["images"]) == [q["stem"][1]["name"]]
        assert q["key"] in "ABCDE" and sorted([q["key"], *q["wrong_reasons"]]) == list("ABCDE")
        json.dumps({**q, "images": {}})


def test_counts_topics_and_letters(questions):
    assert Counter(q["difficulty"] for q in questions) == COUNTS
    assert set(Counter(q["topic"] for q in questions).values()) == {4}
    letters = Counter(q["key"] for q in questions)
    assert max(letters.values()) - min(letters.values()) <= 1
    assert len(set(ids(questions))) == len(questions)


def test_templates_are_in_the_catalogue(questions):
    rows = catalogue()
    assert all(set(r) == {"template", "topic", "difficulty", "description"} and r["description"] for r in rows)
    assert len({r["template"] for r in rows}) == len(rows)
    assert {r["topic"] for r in rows} == set(TOPICS)
    known = {(r["template"], r["topic"], r["difficulty"]) for r in rows}
    assert all((q["template"], q["topic"], q["difficulty"]) in known for q in questions)


def test_png(questions):
    for q in questions:
        img = Image.open(io.BytesIO(next(iter(q["images"].values()))))
        img.load()
        assert img.format == "PNG" and img.width > 1000 and img.height > 400
        assert img.getextrema() == (0, 255)


def test_explanations_are_plain_english(questions):
    for q in questions:
        texts = [q["explanation"], *q["wrong_reasons"].values()]
        for t in texts:
            assert len(t) > 10 and t[0].isupper() and t.endswith(".") and ".." not in t
            assert not any(code in t for code in ("AR0", "AR1", "D0", "None", "xor", "XOR", "TL", "BR", "_"))


def test_same_seed_in_threads(questions):
    with ThreadPoolExecutor(4) as pool:
        for again in pool.map(lambda _: generate(COUNTS, seed=11), range(3)):
            assert again == questions


def test_same_seed_in_another_process():
    code = "from abstract_engine import generate; print([q['id'] for q in generate({'Easy': 4, 'Hard': 4}, seed='x')])"
    src = str(Path(__file__).parents[1] / "src")
    runs = [subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, check=True,
                           env={**os.environ, "PYTHONHASHSEED": h, "PYTHONPATH": src}).stdout for h in ("1", "2")]
    assert runs[0] == runs[1] and runs[0].count("ABS-") == 8


def test_no_seed_gives_new_questions():
    assert ids(generate({"Easy": 2})) != ids(generate({"Easy": 2}))


def test_exclude_replaces_only_the_excluded_question(questions):
    drop = questions[3]["id"]
    again = generate(COUNTS, seed=11, exclude=[drop])
    assert drop not in ids(again)
    assert [a == b for a, b in zip(ids(again), ids(questions), strict=True)].count(False) == 1


def test_seed_can_be_a_number_or_text():
    assert ids(generate({"Easy": 2}, seed=7)) == ids(generate({"Easy": 2}, seed="7"))


def test_answer_letters_differ_between_topics():
    """Sections made one topic at a time with one seed must not share an answer pattern."""
    keys = {"".join(q["key"] for q in generate({"Easy": 10}, topics=[t], seed=5)) for t in TOPICS}
    assert len(keys) == len(TOPICS)


def test_topics_and_plan():
    qs = generate({"Medium": 4}, topics=["Matrix", "Analogy"], seed=3)
    assert Counter(q["topic"] for q in qs) == {"Matrix": 2, "Analogy": 2}
    qs = generate_plan([("Series", "Hard"), ("Matrix", "Easy")], seed=3)
    assert [(q["topic"], q["difficulty"]) for q in qs] == [("Series", "Hard"), ("Matrix", "Easy")]


def test_progress_and_silence(capsys):
    calls = []
    generate({"Easy": 3}, topics=["Matrix"], seed=1, on_progress=lambda *a: calls.append(a))
    assert calls == [(1, 3), (2, 3), (3, 3)]
    assert capsys.readouterr() == ("", "")
    assert generate({}) == [] and generate({"Easy": 0}) == []


@pytest.mark.parametrize("args, kwargs, word", [
    (({"Extreme": 1},), {}, "difficulty"),
    (({"Easy": -1},), {}, "whole number"),
    (({"Easy": 1.5},), {}, "whole number"),
    ((5,), {}, "counts"),
    (({"Easy": 1},), {"topics": ["Sudoku"]}, "topic"),
    (({"Easy": 1},), {"topics": []}, "topic"),
    (({"Easy": 1},), {"exclude": "ABS-00000000"}, "exclude"),
])
def test_bad_requests(args, kwargs, word):
    with pytest.raises(ValueError, match=word):
        generate(*args, **kwargs)


def test_request_that_cannot_be_met(monkeypatch):
    from abstract_engine import api
    one = api.build("matrix", 1, "Easy", "A", 8)
    monkeypatch.setattr(api, "build", lambda *a: one)
    with pytest.raises(ValueError, match="Could not make enough different Easy Matrix questions"):
        generate({"Easy": 2}, topics=["Matrix"], seed=1)


def test_drawing_again_from_json(questions):
    for q in questions[::3]:
        back = json.loads(json.dumps({**q, "images": {}}))
        assert question_png(back) == next(iter(q["images"].values()))
        assert question_svg(back).startswith("<svg ")
        assert check_question(back) == []
        parts = figure_parts(back)
        assert list(parts) == ["stem", *"ABCDE"] and all(p.startswith(b"\x89PNG") for p in parts.values())
    with pytest.raises(ValueError):
        question_svg({"id": "NUM-1"})


def test_check_question_notices_a_changed_key(questions):
    q = questions[0]
    assert check_question({**q, "key": next(x for x in "ABCDE" if x != q["key"])})


def test_answer_letters_are_not_dealt_in_fives():
    keys = [q["key"] for q in generate({"Easy": 20}, topics=["Series"], seed=0)]
    assert sorted(keys) == sorted("ABCDE" * 4)
    assert any(len(set(keys[i:i + 5])) < 5 for i in range(0, 20, 5))


def test_excluding_a_question_keeps_its_figures_out_whatever_the_options():
    first = generate({"Easy": 1}, topics=["Series"], seed=4)[0]
    same_figures = first["id"][:8] + ("0000" if first["id"][8:] != "0000" else "1111")
    again = generate({"Easy": 1}, topics=["Series"], seed=4, exclude=[same_figures])[0]
    assert again["figure"]["stem"] != first["figure"]["stem"]


def test_an_id_saved_by_version_1_1_still_keeps_its_question_out():
    saved = "ABS-9B2F48E4"  # the first Series question of seed 4, as version 1.1 named it
    plain = generate({"Easy": 1}, topics=["Series"], seed=4)[0]
    again = generate({"Easy": 1}, topics=["Series"], seed=4, exclude=[saved])[0]
    assert again["figure"]["stem"] != plain["figure"]["stem"]
