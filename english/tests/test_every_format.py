"""Checks that hold for every type of question. This file is the same in both packages apart from the import."""
import io
import random
import re
from collections import Counter

import english_engine as engine
import pytest
from docx import Document
from english_engine import core
from english_engine.word import DIRECTIONS

FORMATS = [name for name, form in engine.FORMATS.items() if form.templates]
SEEDS = range(6)
COUNTS = {"Easy": 10, "Medium": 10, "Hard": 10}


@pytest.fixture(scope="module", params=FORMATS)
def made(request):
    return request.param, [engine.generate(COUNTS, format=request.param, seed=s) for s in SEEDS]


def text(runs):
    return "".join(r["text"] for r in runs)


def pieces(q):
    for block in q["stem"]:
        if block["type"] == "paragraph":
            yield text(block["runs"])
        elif block["type"] == "bullets":
            yield from (text(i) for i in block["items"])
    yield from (text(o["runs"]) for o in q["options"])
    yield q["explanation"]
    yield from q["wrong_reasons"].values()


def test_shape(made):
    name, papers = made
    for q in (q for paper in papers for q in paper):
        assert q["type"] == name and [o["label"] for o in q["options"]] == list("ABCDE") and q["key"] in "ABCDE"
        assert set(q["wrong_reasons"]) == set("ABCDE") - {q["key"]} and all(q["wrong_reasons"].values())
        assert q["explanation"].strip()
        if q["options_layout"] == "list":
            assert len({text(o["runs"]).strip().casefold() for o in q["options"]}) == 5
        assert (q["options_layout"] == "inline") <= q.get("fixed_order", False)


def test_a_paper_has_no_repeats_and_is_repeatable(made):
    name, papers = made
    for paper in papers:
        assert Counter(q["difficulty"] for q in paper) == COUNTS
        assert len({q["id"] for q in paper}) == 30
        assert len({tuple(pieces(q))[: len(q["stem"])] for q in paper}) == 30
    assert engine.generate(COUNTS, format=name, seed=0) == papers[0]
    ids = [q["id"] for q in papers[0]]
    assert not set(ids) & {q["id"] for q in engine.generate(COUNTS, format=name, seed=0, exclude=ids)}


@pytest.mark.parametrize("name", FORMATS)
def test_a_paper_of_twenty_never_reuses_a_scenario(name, monkeypatch):
    """The same passage with other names in it still counts as the same passage."""
    scenario, finish = {}, core._finish

    def noted(form, source, template, item, place, rng):
        question = finish(form, source, template, item, place, rng)
        if question:
            scenario[question["id"]] = item.scenario
        return question

    monkeypatch.setattr(core, "_finish", noted)
    for seed in range(12):
        paper = engine.generate({"Easy": 6, "Medium": 10, "Hard": 4}, format=name, seed=seed)
        used = Counter(s for q in paper if (s := scenario[q["id"]]))
        assert not [s for s, n in used.items() if n > 1], seed


def test_answer_letters_are_even(made):
    _, papers = made
    for paper in papers:
        assert max(Counter(q["key"] for q in paper).values()) <= 10


def test_the_answer_is_not_given_away_by_its_length(made):
    """By chance the answer is the longest, or the shortest, of the five in 20% of questions."""
    _, papers = made
    listed = [q for paper in papers for q in paper if q["options_layout"] == "list" and not q.get("fixed_order")]
    if not listed:
        return
    longest = shortest = 0.0
    for q in listed:
        sizes = {o["label"]: len(text(o["runs"])) for o in q["options"]}
        for bound in (max, min):
            tied = [k for k, n in sizes.items() if n == bound(sizes.values())]
            share = (q["key"] in tied) / len(tied)
            if bound is max:
                longest += share
            else:
                shortest += share
    assert longest / len(listed) <= 0.36 and shortest / len(listed) <= 0.36, (longest / len(listed), shortest / len(listed))


def test_text_is_clean(made):
    _, papers = made
    faults = []
    for q in (q for paper in papers for q in paper):
        for piece in pieces(q):
            for name, pattern in {
                "double space": r"  (?!$)", "space before mark": r"\w [,.;:?!](?!\.)", "doubled word": r"\b(?!had\b|that\b)(\w+) \1\b(?!-)",
                "unfilled slot": r"[{}]|\bNone\b", "a before vowel": r"\b[Aa] [aei]\w", "an before consonant": r"\b[Aa]n (?!hour|heir|honest|honou?r|M|S|F|H|L|N|R|X)[bcdfghjklmnpqrstvwxyz]\w",
                "doubled mark": r"[,;:]{2}|(?<!\.)\.\.(?!\.)", "refers to a letter": r"\b[Oo]ption [A-E]\b|\([A-E]\) (is|was|has)",
            }.items():  # fmt: skip
                if found := re.search(pattern, piece):
                    faults.append((name, found[0], piece[:120]))
        if q["type"] not in ("error-identification", "sentence-correction"):
            for block in q["stem"]:
                if block["type"] == "paragraph" and re.match(r"[a-z]", text(block["runs"])):
                    faults.append(("small first letter", "", text(block["runs"])[:80]))
    assert not faults, faults[:8]


def test_every_template_varies(made):
    """Each template gives at least 12 different questions about at least 5 different things."""
    name, _ = made
    form = engine.FORMATS[name]
    assert len({t.id for t in form.templates}) == len(form.templates)
    for t in form.templates:
        rng = random.Random(t.id)
        items = [item for n in range(150) if (item := t.build(rng, n % 5))]
        assert len({engine.core.plain(item.answer) + str(item.stem) for item in items}) >= 12, t.id
        assert len({item.scenario for item in items}) >= 5, t.id


def test_requests_that_cannot_be_met():
    for bad in ({"Easy": -1}, {"easy": 1}, {"Easy": 1.5}, 7):
        with pytest.raises(ValueError):
            engine.generate(bad, format=next(iter(engine.FORMATS)))
    with pytest.raises(ValueError, match="Unknown format"):
        engine.generate({"Easy": 1}, format="nothing")


def test_word_and_csv_keep_the_task_clear():
    """The Word file says what to do, and the CSV still shows which part is underlined."""
    paper = engine.generate({"Easy": 2}, format=FORMATS[0], seed=3)
    word, sheet = io.BytesIO(), io.StringIO()
    engine.to_docx(paper, word)
    assert sum(p.text == DIRECTIONS[FORMATS[0]] for p in Document(word).paragraphs) == 1
    assert set(FORMATS) <= set(DIRECTIONS)
    question = {**paper[0], "stem": [{"type": "paragraph", "runs": [{"text": "He "}, {"text": "go", "underline": True}]}]}
    engine.to_csv([question], sheet)
    assert "He <u>go</u>" in sheet.getvalue()
