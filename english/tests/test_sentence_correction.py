"""Sentence correction: every version of every sentence, and the questions made from them."""
import random
import re
from collections import Counter

import pytest
from english_engine import generate
from english_engine.core import plain
from english_engine.formats import _grammar
from english_engine.formats import sentence_correction as sc
from test_error_identification import ALLOWED, CERTAIN, DISPUTED

FRAMES = [(group, sc.Frame(*frame)) for group in sc.GROUPS for frame in group.frames]
IDS = [f"{group.id}: {frame.name}" for group, frame in FRAMES]
# Forms that nobody who writes English fluently would produce: a wrong version must be a mistake that people make.
ABSURD = re.compile(
    r"\b(goodest|bestest|worser|lesser|quietlier|interestingest|fastly|theirselves|themself|hisself|own's|its')(?!\w)|"
    r"\b(at|of|in|for|from|by) (solve|take|reach|train|help|arrive|make|do|go|see|to \w+)\b|\b(has|have|had) (arrive|work|begin|warn|damage)\b|"
    r"\bto (has|have|had|be) (damaged|to)\b|\bcareful (considered|planned)\b", re.I)


def versions(frame):
    """Every filling of a sentence: the text before and after the gap, the right version, and the wrong ones with reasons and places."""
    for values, plural in _grammar.every_draw(frame.slots):
        fill = lambda text: _grammar.fill(text, values, plural)  # noqa: E731
        before, after = fill(frame.text).split(sc.GAP)
        yield before, after, fill(frame.right), [(fill(text), fill(why), places) for text, why, places in frame.wrong], fill(frame.rule)


def words(text):
    return len(text.split())


def test_there_are_many_sentences():
    assert len(FRAMES) >= 180 and len({f.name for _, f in FRAMES}) == len(FRAMES)
    levels = Counter(group.level for group in sc.GROUPS)
    assert min(levels.values()) >= 12 and len({group.topic for group in sc.GROUPS}) == 12
    assert all(len(group.frames) >= 5 for group in sc.GROUPS)


@pytest.mark.parametrize("group,frame", FRAMES, ids=IDS)
def test_frame(group, frame):
    assert frame.text.count(sc.GAP) == 1 and len(frame.wrong) >= 4
    for before, after, right, wrong, rule in versions(frame):
        full = before + right + after
        assert full[0].isupper() and full[-1] in ".?" and rule.endswith("."), full
        assert not re.search(r"[{}\[\]|~^`=_]|  | [,.;?](?!\.)|//", full + rule), full
        assert not re.search(r"\ba [aeiou]|\ban [^aeiouh]", full), full
        assert not [p.pattern for p in CERTAIN if p.search(full)], full
        found = {m[0].lower() for m in DISPUTED.finditer(full)} - ALLOWED
        assert not found, (found, full)
        options = [right, *(text for text, _, _ in wrong)]
        assert len({" ".join(o.split()).casefold() for o in options}) == len(options), options
        for text, why, _ in wrong:
            assert text == text.strip() and why.endswith(".") and why[0] in "“ABCDEFGHIJKLMNOPQRSTUVWXYZ", (text, why)
            assert not re.search(r"[{}\[\]|~^`=_]|  | [,.;?](?!\.)|//", before + text + after + why), (text, why)
            assert not re.search(r"\b(\w+) \1\b", before + text + after), text
            assert not ABSURD.search(text), text
            assert (text[0].isupper()) == (right[0].isupper()) or before, (text, right)


@pytest.mark.parametrize("group,frame", [f for f in FRAMES if f[0].level != "Easy"], ids=[i for i in IDS if "_easy" not in i])
def test_medium_and_hard_sentences_give_enough_to_think_about(group, frame):
    for before, after, right, wrong, _ in versions(frame):
        if group.level == "Hard":
            assert 18 <= words(before + right + after) <= 35 and 7 <= words(right) <= 15, before + right + after
        else:
            assert 5 <= words(right) <= 10, right
    if not frame.listed:  # whichever version is shown, two others mend its mistake and make another; the opening phrases have one place
        first = {min(places) for _, _, places in frame.wrong}
        assert len(first) >= 2 and len({p for _, _, places in frame.wrong for p in places}) >= 2


def test_most_medium_parts_have_five_to_nine_words():
    sizes = [words(right) for group, frame in FRAMES if group.level == "Medium" for _, _, right, _, _ in versions(frame)]
    assert sum(5 <= size <= 9 for size in sizes) >= 0.9 * len(sizes)


def test_no_other_version_equals_the_right_sentence_of_the_frame():
    """A wrong version must not turn up as the right one for the other number or another choice of words."""
    for _, frame in FRAMES:
        made = list(versions(frame))
        rights = {before + right + after for before, after, right, _, _ in made}
        for before, after, _, wrong, _ in made:
            assert not rights & {before + text + after for text, _, _ in wrong}, frame.name


def test_the_answer_is_not_the_version_with_the_most_in_common_with_the_others():
    """Someone who only compares the options, counting for each how many words it shares with the rest, should gain little."""
    hits, n = 0, 0
    for template in sc.TEMPLATES:
        if template.difficulty == "Easy" or template.id.startswith("modifiers"):
            continue
        rng = random.Random(template.id)
        for k in range(100):
            item = template.build(rng, k % 5)
            bags = [Counter(text.lower().split()) for text in (item.answer, *(text for text, _ in item.wrong))]
            common = [sum(sum((a & b).values()) - sum(((a | b) - (a & b)).values()) for b in bags) for a in bags]
            best = [i for i, value in enumerate(common) if value == max(common)]
            hits, n = hits + (0 in best) / len(best), n + 1
    assert hits / n < 0.45, hits / n


def test_questions():
    seen = Counter()
    for template in sc.TEMPLATES:
        rng = random.Random(template.id)
        for n in range(100):
            item = template.build(rng, n % 5)
            assert item.position == n % 5 and len(item.wrong) == 4
            options = [text for text, _ in item.wrong]
            options.insert(item.position, item.answer)
            (place,) = [i for i, r in enumerate(item.stem[0]) if r.get("underline")]
            assert item.stem[0][place]["text"] == options[0] and "".join(r["text"] for r in item.stem[0]) == plain(item.stem[0])
            before = "".join(r["text"] for r in item.stem[0][:place])
            if item.position:
                assert item.explanation.split(" Corrected: ")[1].startswith(before + item.answer)
            else:
                assert item.explanation.startswith("The sentence is correct as it stands.")
            seen[item.position] += 1
    assert max(seen.values()) == min(seen.values())


def test_about_one_in_five_is_correct_as_written_and_length_gives_nothing_away():
    papers = [q for s in range(12) for q in generate({"Easy": 10, "Medium": 10, "Hard": 10}, format="sentence-correction", seed=s)]
    assert 0.14 <= sum(q["key"] == "A" for q in papers) / len(papers) <= 0.26
    share = Counter()
    for q in papers:
        assert q["options_layout"] == "list" and q["fixed_order"]
        sizes = {o["label"]: len(plain(o["runs"])) for o in q["options"]}
        for name, bound in (("longest", max), ("shortest", min)):
            tied = [k for k, size in sizes.items() if size == bound(sizes.values())]
            share[name] += (q["key"] in tied) / len(tied) / len(papers)
    assert share["longest"] <= 0.36 and share["shortest"] <= 0.36, share
