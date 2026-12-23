"""Sentence completion: each clue must leave one answer, whatever words are drawn."""
import random
import re
from collections import Counter

import pytest
from english_engine import generate
from english_engine.formats import sentence_completion as sc
from english_engine.formats._completion_words import ABOUT, NEAR, WORDS, opposite

FRAMES = [(key, frame) for key, frames in sc.FRAMES.items() for frame in frames]
MEANINGS = {}   # word -> the ends it belongs to
for end, words in WORDS.items():
    for w in words:
        MEANINGS.setdefault(w.text, set()).add(end)


def near(a, b):
    return a == b or frozenset((a, b)) in NEAR


def test_there_are_enough_sentences():
    names = [f.name for _, f in FRAMES]
    assert len(set(names)) == len(names) >= 100
    assert len({re.sub(r"\W", "", f.text) for _, f in FRAMES}) == len(names)
    levels = Counter(t.difficulty for t in sc.TEMPLATES)
    assert min(levels.values()) >= 8 and len({t.topic for t in sc.TEMPLATES}) >= 5


def test_the_lexicon_is_sound():
    for pair in NEAR:
        assert len(pair) == 2 and pair <= set(ABOUT), pair
    for name in ABOUT:
        ends = [{w.text for w in WORDS[name + sign]} for sign in "+-"]
        assert not ends[0] & ends[1], name
        assert all(ends) and all(w.meaning for sign in "+-" for w in WORDS[name + sign])


@pytest.mark.parametrize("key,frame", FRAMES, ids=[f.name for _, f in FRAMES])
def test_wrong_words_cannot_share_the_meaning_of_the_answer(key, frame):
    text = re.sub(r"\{(?:\d?\^)?([^}]+)\}", r"\1", frame.text)
    assert text.count("@") == len(frame.blanks) >= text.count("<") == text.count(">") >= 1
    assert not re.search(r"\b(an?|the most|more a) @", text, re.I), "article straight before a blank"
    for blank in frame.blanks:
        ends = [e for e in MEANINGS[blank.right[0]] if all(e in MEANINGS[w] for w in blank.right)
                and all(opposite(e) in MEANINGS[w] for w in blank.against)]
        assert ends == [blank.end], (blank.right, blank.against)
        assert len(set(blank.right)) == len(blank.right) and len(set(blank.against)) == len(blank.against)
        for a, b in blank.pairs:
            assert sum(opposite(e) in MEANINGS[b] for e in MEANINGS[a]) == 1, (a, b)
        others = [blank.meaning[w] for pair in blank.pairs for w in pair] + [blank.meaning[w] for w in blank.single]
        assert len(blank.pairs or blank.single) >= 2 and len({w.group for w in others}) >= 2
        for w in others:
            assert not near(w.group, blank.end[:-1]), (w.text, blank.end)


def test_questions_read_back_from_their_text():
    """Look each option up in the lexicon and compare it with the frame, without the build code's own notes."""
    by_name = {f.name: f for _, f in FRAMES}
    for t in sc.TEMPLATES:
        rng = random.Random(t.id)
        for _ in range(120):
            item = t.build(rng, 0)
            blanks = by_name[item.scenario].blanks
            stem = item.stem[0]
            assert stem.count(sc.BLANK) == len(blanks) and not re.search(r"[<>@%{}\[\]^|]", stem)
            options = [item.answer.split(" … ")] + [text.split(" … ") for text, _ in item.wrong]
            right = [[word in blank.right for word, blank in zip(option, blanks)] for option in options]
            for option in options:
                assert all(word in blank.meaning for word, blank in zip(option, blanks)), option
            assert len(options) == 5 and all(len(o) == len(blanks) for o in options)
            assert all(right[0]) and not any(all(r) for r in right[1:]), (stem, options)
            if len(blanks) == 2:
                assert sum(any(r) for r in right[1:]) >= 2
            for clue in re.findall(r'clue (?:is )?"([^"]+)"', item.explanation):
                assert clue in stem
            for option in options:
                assert not any(re.search(rf"\b{re.escape(w)}\b", stem, re.I) for w in option), (stem, option)


def guess(options):
    """Chance of picking options[0] without the sentence: keep the options made of words that have an opposite among
    the rest, then those whose words face the most opposites, then those whose words are used most."""
    columns = list(zip(*options))

    def facing(word, column):
        return sum(any(opposite(e) in MEANINGS[other] for e in MEANINGS[word]) for other in set(column))

    def best(scores):
        top = max(scores)
        return (scores[0] == top) / scores.count(top)

    paired = [sum(facing(w, c) > 0 for w, c in zip(o, columns)) for o in options]
    faced = [(p, sum(facing(w, c) for w, c in zip(o, columns))) for p, o in zip(paired, options)]
    used = [(p, sum(c.count(w) for w, c in zip(o, columns))) for p, o in zip(paired, options)]
    return [best(paired), best(faced), best(used)]


@pytest.mark.parametrize("t", sc.TEMPLATES, ids=[t.id for t in sc.TEMPLATES])
def test_the_options_alone_do_not_give_the_answer_away(t):
    rng = random.Random(t.id)
    items = [item for _ in range(400) if (item := t.build(rng, 0))]
    chances = [guess([item.answer.split(" … ")] + [text.split(" … ") for text, _ in item.wrong]) for item in items]
    for one_way in zip(*chances):
        assert sum(one_way) / len(items) <= 0.35, t.id


def test_a_paper_uses_each_sentence_once():
    for seed in range(5):
        paper = generate({"Easy": 10, "Medium": 10, "Hard": 10}, format="sentence-completion", seed=seed)
        stems = [re.sub(r"\W", "", q["stem"][0]["runs"][0]["text"]) for q in paper]
        assert len(set(stems)) == 30
