"""Error identification: every version of every sentence, checked without using the code that builds the questions."""
import random
import re
from collections import Counter

import pytest
from english_engine import core, generate
from english_engine.formats import _grammar, _grammar_errors_late
from english_engine.formats import error_identification as ei

GROUPS = ei.GROUPS
FRAMES = [(group, frame) for group in GROUPS for frame in ei.frames_of(group)]
IDS = [f"{group.id}: {frame.name}" for group, frame in FRAMES]

# Forms that standard British or American usage, or careful writers, disagree about: they must not turn up at all.
DISPUTED = re.compile(
    r"\b(data|none|whom them|different (to|than)|gotten|learnt|burnt|dreamt|spelt|irregardless|comprised of|try and|hopefully|"
    r"at the weekend|on the weekend|towards?|afterwards?|amongst|whilst|colou?r\w*|neighbou?r\w*|favou?r\w*|harbou?r\w*|theat(er|re)|"
    r"cent(er|re)|\w*(ise|ize|ised|ized|ising|izing)|program(me)?s?|judge?ment|travell?(ed|er|ing)\w*|practis(e|ed|ing)|licen[cs]e|"
    r"team|committee|police|staff (is|are|has|have|was|were|insist)|family (knows?|has|have|is|are)|half of)\b", re.I)
ALLOWED = {"exercise", "surprise", "surprised", "surprising", "noise", "otherwise", "raise", "rise", "advise", "precise", "wise", "likewise",
           "raised", "raising", "praised", "promised", "size", "prize", "promise", "revised", "unsupervised", "supervised"}
# Mistakes that a machine can recognise in any sentence: none may be in a sentence that is said to be correct.
PLAIN = "be|have|go|see|take|make|leave|arrive|wear|sign|work|need|rain"
CERTAIN = [re.compile(p, re.I) for p in (
    r"\bmore (?!other|either)\w{2,}er (than|as|the)\b", r"\bmost \w+est\b", r"\b(must|could|would|should|may|might|will) to\b",
    r"\b(must|could|would|should|may|might|will|can|did not|does not|do not) (not )?(\w+ed|went|took|saw|had|has|was|were|is|are)\b",
    r"\b(has|have|had) (went|took|wrote|began|saw|chose|drove|grew|stole|shook|broke)\b", r"\b(is|are|was|were) (went|took|wrote|stole|chose)\b",
    r"\bbetween (you|my \w+) and I\b", r"\b(as|so) \w+ than\b", r"\b\w+(ght|low|ick|ong)er as\b",
    r"\bless (customers|tourists|people|rooms|students)\b",
    r"\b(consists|afraid|capable) (from|in|to)\b", r"\blooking forward to [a-z]+(?<!ing)\b (the|you)\b",
    r"\bdespite (it|they|the \w+) (was|were|had|rained)\b",
    r"\balthough\b[^,.;]*, but\b", r"\bbecause\b[^,.;]*, so\b", r"\bif (it|we|they|the \w+) (will|would have)\b",
    r"\b(theirselves|themself|hisself|bestest|goodest)\b",
    r"\bneither\b[^,.;]* or\b", r"\bboth\b [^,.;]* or\b", rf"\b(everyone|everybody|nobody|each \w+) ({PLAIN})\b", r"\b(is|are) (depend|need|have)\b",
    r"\b(a|each|every|one) (\w+ )?(reports|keys|chairs|visitors)\b", r"\bsince (19|20)\d\d [^.;]*\bis working\b", r"\bis working [^.;]* since\b",
    r"\breturn(ed)? back\b", r"\brepeat [^.;]* again\b", r"\bprevented \w+ (\w+ )?to\b", r"\bprefer \w+ing [^.;,]* than\b",
    r"\bused to (sleep|wake)\b")]
BE = {"is": "are", "was": "were", "has": "have", "does": "do"}


def singular_to_plural(verb):
    return BE.get(verb) or verb.removesuffix("s")


def versions(frame):
    """Every filling of a sentence: its text with the parts marked, and the place of the mistake with its wrong forms."""
    for values, plural in _grammar.every_draw(frame.slots):
        pieces = frame.parts(values, plural)
        target = next(p for p in pieces if isinstance(p, ei.Part) and p.bad)
        yield values, plural, pieces, target


def joined(pieces, change=lambda p: p.text):
    return "".join(change(p) if isinstance(p, ei.Part) else p for p in pieces)


def test_there_are_many_sentences():
    names = [frame[0] for group in GROUPS for frame in group.frames]
    assert len(names) >= 100 and len(set(names)) == len(names) and set(_grammar_errors_late.LATE) <= set(names)
    levels = Counter(group.level for group in GROUPS)
    assert min(levels.values()) >= 8 and len({group.topic for group in GROUPS}) == 10


@pytest.mark.parametrize("group,frame", FRAMES, ids=IDS)
def test_frame(group, frame):
    before, after = ei.places(frame)
    assert (before + after >= 3) and frame.text.count("[!") == 1
    for values, plural, pieces, target in versions(frame):
        right = joined(pieces)
        assert not re.search(r"[{}\[\]|~^`=]|  | [,.;?](?!\.)|//", right + target.reason), right
        assert right[-1] in ".?" and right[:1] not in " ,"
        assert not [p.pattern for p in CERTAIN if p.search(right)], right
        found = {m[0].lower() for m in DISPUTED.finditer(right)} - ALLOWED
        assert not found, (found, right)
        # The words that prove the mistake are in the sentence and can never be underlined.
        fixed = joined(pieces, lambda p: "\0")
        anchor = _grammar.fill(frame.anchor, values, plural)
        assert anchor and anchor.lower() in fixed.lower(), (anchor, right)
        texts = [p for p in pieces if isinstance(p, ei.Part)]
        assert all(p.text.strip() == p.text and p.reason.endswith(".") for p in texts), texts
        assert len({p.text for p in texts}) >= len(texts) - 1
        for bad in target.bad:
            assert bad.strip() == bad != target.text and bad


@pytest.mark.parametrize("group,frame", [(g, f) for g, f in FRAMES if g.topic == "agreement"], ids=lambda x: getattr(x, "name", ""))
def test_agreement_mistakes_change_only_the_number(group, frame):
    """Worked out from the subject here, not from the frame's own number forms."""
    for values, plural, pieces, target in versions(frame):
        (bad,) = target.bad
        assert singular_to_plural(target.text) == bad or singular_to_plural(bad) == target.text, (target.text, bad)
        anchor = _grammar.fill(frame.anchor, values, plural)
        words = anchor.lower().split()
        if words[:3] == ["a", "number", "of"] or words[0] in ("two", "three", "several"):
            many = True
        elif words[0] in ("a", "each", "everyone", "learning", "one") or "cost" in words or "number" in words:
            many = False
        else:
            noun = next(w for w in words if w not in ("the", "a")).strip(",")
            many = noun.endswith("s")
        verb_is_plural = singular_to_plural(target.text) != bad
        assert verb_is_plural == many, (anchor, target.text)


def test_the_check_for_certain_mistakes_works():
    wrong = [joined(pieces, lambda p: p.bad[0] if p.bad else p.text) for _, frame in FRAMES for *_, pieces, _ in list(versions(frame))[:1]]
    assert sum(any(p.search(text) for p in CERTAIN) for text in wrong) >= 45


def test_questions_against_their_sentences():
    """The printed sentence differs from the corrected one at the answer only, and not at all for "No error"."""
    seen = Counter()
    for template in ei.TEMPLATES:
        rng = random.Random(template.id)
        for n in range(150):
            item = template.build(rng, n % 5)
            assert len(item.wrong) == 4 and len(item.stem) == 1
            runs = item.stem[0]
            parts = [r["text"] for r in runs if r.get("underline")]
            assert [r["text"] for r in runs if r.get("bold")] == [f"({x})\u00a0" for x in "ABCDE"]
            order = [text for text, _ in item.wrong]
            order.insert(item.position, item.answer)
            assert order == parts and parts[4] == "No error"
            seen[item.position] += 1
            if item.position == 4:
                assert item.answer == "No error" and "correct as it stands" in item.explanation
                continue
            corrected = item.explanation.split(" Corrected: ")[1]
            printed = [r["text"] for r in runs if not r.get("bold")][:-2]
            answer = [i for i, r in enumerate([r for r in runs if not r.get("bold")]) if r.get("underline")][item.position]
            start, end = "".join(printed[:answer]), "".join(printed[answer + 1:])
            assert corrected.startswith(start) and corrected.endswith(end), (corrected, printed)
            assert "".join(printed) != corrected and corrected[len(start):len(corrected) - len(end)] != item.answer
    assert 0.15 <= seen[4] / sum(seen.values()) <= 0.25 and min(seen.values()) >= 0.12 * sum(seen.values()), seen


def test_no_error_is_about_one_in_five():
    papers = [q for s in range(10) for q in generate({"Easy": 7, "Medium": 7, "Hard": 6}, format="error-identification", seed=s)]
    assert 0.12 <= sum(q["key"] == "E" for q in papers) / len(papers) <= 0.25
    assert all(q["options_layout"] == "inline" and q["fixed_order"] for q in papers)
    assert core.plain(papers[0]["options"][4]["runs"]) == "No error"
