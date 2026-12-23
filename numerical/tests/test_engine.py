import json
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from numerical_engine import catalogue, generate

MIX = {"Easy": 6, "Medium": 10, "Hard": 4}
SRC = Path(__file__).resolve().parents[1] / "src"
TOPICS = list(dict.fromkeys(t["topic"] for t in catalogue()))


def test_catalogue():
    entries = catalogue()
    assert len(entries) == 59 and len(TOPICS) == 17
    assert all(set(e) == {"template", "topic", "difficulty", "description"} and all(e.values()) for e in entries)
    # every topic can be asked for at every difficulty
    assert len({(e["topic"], e["difficulty"]) for e in entries}) == 17 * 3


def test_question_format():
    for q in generate(MIX, seed=31):
        assert set(q) == {"id", "type", "topic", "template", "difficulty", "stem", "options", "options_layout",
                          "key", "explanation", "wrong_reasons", "images", "source"}
        assert q["id"].startswith("NUM-") and len(q["id"]) == 12
        assert q["type"] == "numerical" and q["options_layout"] == "list" and q["images"] == {}
        json.dumps(q)
        for block in q["stem"]:
            if block["type"] == "table":
                assert set(block) == {"type", "rows", "header_rows"}
                assert all(isinstance(cell, str) for row in block["rows"] for cell in row)
            else:
                assert block["type"] == "paragraph" and block["indent"] is False


def test_counts_order_and_ids():
    made = generate(MIX, seed=5)
    assert [q["difficulty"] for q in made] == ["Easy"] * 6 + ["Medium"] * 10 + ["Hard"] * 4
    assert len({q["id"] for q in made}) == 20
    assert len({q["topic"] for q in made}) == 17
    assert generate({}) == generate({"Easy": 0}) == []


def test_same_seed_same_questions():
    assert generate(MIX, seed=12) == generate(MIX, seed=12)
    assert generate(MIX, seed=12) != generate(MIX, seed=13)
    assert generate(MIX) != generate(MIX)


def test_same_questions_in_another_process():
    code = ("import sys, json; from numerical_engine import generate; "
            "sys.stdout.buffer.write(json.dumps(generate({'Easy': 6, 'Medium': 10, 'Hard': 4}, seed=12)).encode())")
    for hash_seed in ("1", "2"):
        env = {**os.environ, "PYTHONHASHSEED": hash_seed, "PYTHONPATH": str(SRC), "PYTHONDONTWRITEBYTECODE": "1"}
        out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, check=True).stdout
        assert json.loads(out) == generate(MIX, seed=12)


def test_threads_do_not_disturb_each_other():
    with ThreadPoolExecutor(8) as pool:
        together = list(pool.map(lambda s: generate(MIX, seed=s, currency="€" if s % 2 else "$"), range(8)))
    assert together == [generate(MIX, seed=s, currency="€" if s % 2 else "$") for s in range(8)]


def test_an_id_always_means_the_same_question():
    seen = {}
    for seed in range(15):
        for q in generate({"Easy": 8, "Medium": 8, "Hard": 8}, topics=["Percents", "Sets", "Functions"], seed=seed):
            assert seen.setdefault(q["id"], q) == q


def test_exclude():
    first = generate(MIX, seed=8)
    ids = [q["id"] for q in first]
    second = generate(MIX, seed=8, exclude=ids)
    assert not set(ids) & {q["id"] for q in second}
    assert ids[0] not in {q["id"] for q in generate(MIX, seed=8, exclude=ids[0])}


@pytest.mark.parametrize("topic", TOPICS)
def test_one_topic(topic):
    made = generate({"Easy": 3, "Medium": 3, "Hard": 3}, topics=[topic], seed=3)
    assert len(made) == 9 and {q["topic"] for q in made} == {topic}
    assert max(Counter(q["key"] for q in made).values()) <= 5


def test_topics_in_any_order():
    assert generate(MIX, topics={"Sets", "Percents"}, seed=2) == generate(MIX, topics=["Percents", "Sets"], seed=2)


def test_answer_letters_are_balanced():
    for seed in range(20):
        made = generate({"Easy": 20, "Medium": 20, "Hard": 20}, seed=seed)
        letters = Counter(q["key"] for q in made)
        assert max(letters.values()) - min(letters[c] for c in "ABCDE") <= 1
        keys = "".join(q["key"] for q in made)
        assert not any(c * 5 in keys for c in "ABCDE")


def test_progress():
    calls = []
    generate(MIX, seed=1, on_progress=lambda done, total: calls.append((done, total)))
    assert calls == [(i, 20) for i in range(1, 21)]


@pytest.mark.parametrize("counts, options, message", [
    ({"easy": 3}, {}, "Unknown difficulty"),
    ({"Easy": -1}, {}, "whole number"),
    ({"Easy": 2.5}, {}, "whole number"),
    (7, {}, "dictionary"),
    ({"Easy": 1}, {"topics": ["Astrology"]}, "Unknown topic"),
    ({"Easy": 1}, {"topics": []}, "at least one topic"),
    ({"Easy": 1}, {"currency": " "}, "currency"),
    ({"Hard": 5000}, {"topics": ["Coordinate geometry"]}, "different Hard questions could be made"),
])
def test_impossible_requests(counts, options, message):
    with pytest.raises(ValueError, match=message):
        generate(counts, seed=1, **options)


def test_nearly_every_question_of_a_small_template_can_be_used():
    # triangles have only a little over a hundred versions
    made = generate({"Hard": 95}, topics=["Coordinate geometry"], seed=1)
    assert len({q["id"] for q in made}) == 95


@pytest.mark.parametrize("currency, sample", [("$", "$1,200"), ("€", "€1,200"), ("US$", "US$1,200"), ("Tk", "Tk 1,200"),
                                              ("Rs.", "Rs. 1,200"), ("{} kr", "1,200 kr")])
def test_currency(currency, sample):
    from numerical_engine.text import Money
    assert Money(currency)(1200) == sample


def test_currency_changes_only_the_symbol():
    dollars, taka = generate(MIX, seed=4), generate(MIX, seed=4, currency="Tk")
    assert [(q["id"], q["key"]) for q in dollars] == [(q["id"], q["key"]) for q in taka]
    assert "$" in json.dumps(dollars) and "$" not in json.dumps(taka)
    assert json.loads(json.dumps(dollars).replace("$ ", "Tk ").replace("($)", "(Tk)").replace("$", "Tk ")) == taka


def test_nothing_is_printed_or_written(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    generate(MIX, seed=1)
    assert capsys.readouterr() == ("", "") and not list(tmp_path.iterdir())
