"""Checks for reading comprehension. The settings of a passage are read back from its text, sentence by sentence, and the
options are then judged against the facts that hold under those settings, without looking at what the engine drew."""
import itertools
import random
import re
from collections import Counter, defaultdict

import pytest
from english_engine.core import plain
from english_engine.formats import reading_comprehension as reading
from english_engine.formats._reading_model import CLOSE, STRUCTURES, fill, world_of

SUBJECTS = {s.id: s for s in reading.SUBJECTS}
SMALL = set("a an and any are as at be been but by can could did do does for from had has have he her his how if in into is it its "
            "many more most no nobody not of on one or other out own she so some than that the their them then there they this to "
            "up was were what when which who will with would".split())


# American spellings of words that a passage or an option might use. "Program" is right for a computer; "practice" is a noun.
AMERICAN = re.compile(r"""\b(
    \w*(col|flav|hon|harb|hum|lab|neighb|rum|fav|vap|behavi|od|sav)or(s|ed|ing|ful|ite|ites|less|able|hood|ly)?
    | (kilo|centi|milli)?meters? | liters? | theaters? | centers? | fibers? | gray(er|ish)? | mold(s|y)? | plow(s|ed)? | tires(?=\s+on)
    | (travel|quarrel|cancel|label|model|signal|marvel)(ed|ing|er|ers) | jewelry | skeptic\w* | catalogs? | dialogs? | judgments?
    | \w+(critic|recogn|real|organ|apolog|special|surpr|emphas|advert|minim|maxim)ize[sd]? | (critic|recogn|real|organ|apolog|emphas)iz\w+
    | analyz\w+ | defense | offense | toward | afterward | practic(ed|ing) | to\ practice | fertilizers? | enroll?ment | aluminum | pajamas
    | program(?=\ of\ (events|concerts)) | airplanes? | gotten | sidewalks? | trash )\b""", re.X | re.I)


def stems(text):
    return {re.sub(r"(ing|ed|es|s|e|ly)$", "", w) for w in re.findall(r"[a-z]+", text.lower()) if w not in SMALL}


def shared(text, passage):
    """Share of the content words of `text` that the passage uses too."""
    own = stems(text)
    return len(own & stems(passage)) / max(1, len(own))


def all_settings(subject):
    axes = list(subject.axes)
    return [dict(zip(axes, draw)) for draw in itertools.product(*(range(len(subject.axes[a])) for a in axes))]


def read_back(subject, passage):
    """Every (settings, keys of the sentences present) under which the subject could have produced this passage."""
    found = []
    for settings in all_settings(subject):
        world = world_of(subject, settings)
        ways = [("", frozenset())]
        for key, *wordings in subject.text:
            longer = []
            for text, keys in ways:
                if key.endswith("?"):
                    longer.append((text, keys))
                for wording in {fill(w, world) for w in wordings}:
                    new = f"{text} {wording}".strip()
                    if passage.startswith(new):
                        longer.append((new, keys | {key.rstrip("?")}))
            ways = longer
        found += [(settings, keys) for text, keys in ways if text == passage]
    return found


def judge(subject, settings, keys):
    """(statements that hold, statements that do not) among those that can be offered as true or false."""
    world = world_of(subject, settings)
    present = [f for f in subject.facts if f.at in keys]
    true = {fill(f.claim, world) for f in present}
    false = {fill(text, world) for f in present for text, _ in f.false} | {fill(text, world) for text, _ in subject.unsaid}
    for f in present:
        if f.flip:
            for n in range(len(subject.axes[f.flip])):
                false.add(fill(f.claim, world_of(subject, {**settings, f.flip: n})))
    return true, false - true


@pytest.fixture(scope="module")
def items():
    made = []
    for t in reading.TEMPLATES:
        rng = random.Random(t.id)
        made += [(t, t.build(rng, n % 5)) for n in range(25)]
    return made


def by_topic(items, topic):
    return [(t, item) for t, item in items if t.topic == topic]


# ------------------------------------------------------------------ the written material
def test_there_are_enough_subjects_and_templates():
    assert len(SUBJECTS) == len(reading.SUBJECTS) >= 40
    assert all(n >= 6 for n in Counter(s.structure for s in reading.SUBJECTS).values())
    assert {s.structure for s in reading.SUBJECTS} == set(STRUCTURES)
    for level in ("Easy", "Medium", "Hard"):
        assert len({t.topic for t in reading.TEMPLATES if t.difficulty == level}) == 7


@pytest.mark.parametrize("subject", reading.SUBJECTS, ids=lambda s: s.id)
def test_subject_is_complete(subject):
    short, full = set(subject.keys(True)), set(subject.keys(False))
    assert len([f for f in subject.facts if f.at in short]) >= 5
    for easier, harder in (subject.asks, subject.words, subject.purposes):
        assert easier.at in short and harder.at in full
        assert len(easier.wrong) == len(harder.wrong) == 4
    assert subject.joint.at in full and len(subject.joint.wrong) == 4 and len(set(subject.tone.views)) == 5
    assert sum(kind in CLOSE for f in subject.facts if f.at in short for _, kind in f.false) >= 2
    assert len(subject.infer[0]) == 2 and len(subject.infer) == len(subject.main) == len(subject.unsaid) == 2
    for options in (subject.not_inferred, subject.not_main):
        assert len(options) == 5 and sum(len(o) > 2 for o in options) <= 1
    for depends in [o[2] for o in (*subject.infer, *subject.not_inferred, *subject.not_main) if len(o) > 2]:
        assert depends in full


@pytest.mark.parametrize("subject", reading.SUBJECTS, ids=lambda s: s.id)
def test_every_claim_rests_on_its_sentence(subject):
    """What a fact says the passage says is borne out by the words of its sentence, under every setting; and where the
    truth of a claim depends on an axis, the sentence itself changes with that axis."""
    sentences = {key.rstrip("?"): wordings for key, *wordings in subject.text}
    for settings in all_settings(subject):
        world = world_of(subject, settings)
        for fact in subject.facts:
            for wording in sentences[fact.at]:
                assert shared(fill(fact.says, world), fill(wording, world)) >= 0.5, (fact.claim, fill(fact.says, world))
        for word in subject.words:
            for key, wordings in sentences.items():
                for wording in wordings:
                    assert len(re.findall(rf"\b{word.word}\b", fill(wording, world))) == (key == word.at), (word.word, key)
    for fact in subject.facts:
        if fact.flip:
            texts = [{fill(w, world_of(subject, {**dict.fromkeys(subject.axes, 0), fact.flip: n})) for w in sentences[fact.at]}
                     for n in range(len(subject.axes[fact.flip]))]
            assert not set.intersection(*texts), fact.claim


# ------------------------------------------------------------------ questions against the facts
def test_the_facts_can_be_read_back_from_the_passage(items):
    for t, item in items:
        assert read_back(SUBJECTS[item.scenario], plain(item.stem[0])), (t.id, item.scenario)


def test_detail_and_except_agree_with_the_facts(items):
    general = 0
    for t, item in by_topic(items, "Detail") + by_topic(items, "Except"):
        subject = SUBJECTS[item.scenario]
        for settings, keys in read_back(subject, plain(item.stem[0])):
            true, false = judge(subject, settings, keys)
            world = world_of(subject, settings)
            answer, wrong = item.answer, [text for text, _ in item.wrong]
            asked = [a for a in (*subject.asks, subject.joint) if fill(a.question, world) == item.stem[1]]
            if t.topic == "Except":
                assert answer in false and answer not in true
                assert len(wrong) >= 4 and set(wrong) <= true
                if t.difficulty == "Hard":
                    assert answer in {fill(text, world) for f in subject.facts for text, kind in f.false if kind in CLOSE}
            elif asked:
                assert asked[0].at in keys and answer == fill(asked[0].answer, world)
            else:
                general += 1
                assert answer in true and set(wrong) <= false and not set(wrong) & true
            if t.topic == "Detail" and t.difficulty == "Hard":
                assert asked == [subject.joint]
    assert general > 50


def test_answers_change_with_the_facts():
    """For the same subject, some statement is the right answer in one passage and a wrong one in another."""
    for subject in reading.SUBJECTS:
        keys = set(subject.keys(False))
        verdicts = [judge(subject, settings, keys) for settings in all_settings(subject)]
        assert set.union(*(true for true, _ in verdicts)) & set.union(*(false for _, false in verdicts)), subject.id


def test_inference_main_idea_and_purpose_use_what_is_in_the_passage(items):
    for topic, right, wrong in (("Inference", "infer", "not_inferred"), ("Main idea", "main", "not_main")):
        for t, item in by_topic(items, topic):
            subject = SUBJECTS[item.scenario]
            for settings, keys in read_back(subject, plain(item.stem[0])):
                world = world_of(subject, settings)
                answers = {fill(o if isinstance(o, str) else o[0], world): (() if isinstance(o, str) else o[2:]) for o in getattr(subject, right)}
                others = {fill(o[0], world): o[2:] for o in getattr(subject, wrong)}
                assert set(answers[item.answer]) <= keys
                assert not set(answers) & {text for text, _ in item.wrong}
                assert all(set(others[text]) <= keys for text, _ in item.wrong)
    for t, item in by_topic(items, "Purpose"):
        subject = SUBJECTS[item.scenario]
        for settings, keys in read_back(subject, plain(item.stem[0])):
            world = world_of(subject, settings)
            assert any(fill(p.what, world) in item.stem[1] and fill(p.answer, world) == item.answer and p.at in keys
                       for p in subject.purposes)


def test_options_name_nobody_from_outside_the_passage(items):
    """A name that is not in the passage would give a wrong option away."""
    for t, item in items:
        passage = plain(item.stem[0])
        for text in (item.answer, *(text for text, _ in item.wrong)):
            assert all(name in passage for name in re.findall(r"(?<=[a-z,] )[A-Z][a-z]+", text)), (t.id, text)


def test_quotations_are_in_the_passage(items):
    """Explanations and reasons quote only what this version of the passage says."""
    for t, item in items:
        passage = plain(item.stem[0]).lower()
        for text in (item.explanation, *(reason for _, reason in item.wrong)):
            for quoted in re.findall("“([^”]+)”", text):
                assert quoted.lower().rstrip(".,") in passage, (t.id, item.scenario, quoted)


def test_spelling_is_british(items):
    assert all(AMERICAN.fullmatch(w) for w in ("color", "traveled", "criticized", "kilometers", "gray", "skepticism", "neighbors", "theater"))
    assert not any(AMERICAN.search(w) for w in ("colour", "doctor", "motor", "travelled", "the program", "a practice session", "towards", "size"))
    for t, item in items:
        for text in (plain(item.stem[0]), item.stem[1], item.answer, item.explanation, *(part for pair in item.wrong for part in pair)):
            assert not AMERICAN.search(text), (t.id, item.scenario, AMERICAN.search(text)[0])


def test_vocabulary_points_at_one_word(items):
    for t, item in by_topic(items, "Vocabulary in context"):
        marked = [run["text"] for run in item.stem[0] if run.get("underline")]
        assert len(marked) == 1 and f"“{marked[0]}”" in item.stem[1]
        assert len(re.findall(rf"\b{marked[0]}\b", plain(item.stem[0]))) == 1


def test_tone_has_one_answer(items):
    named = {phrase: attitude for attitude, (phrases, _) in reading.ATTITUDES.items() for phrase in phrases}
    for t, item in by_topic(items, "Tone and attitude"):
        subject = SUBJECTS[item.scenario]
        texts = [text for text, _ in item.wrong]
        if t.difficulty == "Easy":
            for settings, _ in read_back(subject, plain(item.stem[0])):
                stance = fill(subject.tone.stance, world_of(subject, settings))
                assert named[item.answer] == stance
                assert len({named[text] for text in texts} - {stance}) == 4
                assert len({named[text] for text in texts} & set(reading.STRONG)) == 1
        elif t.difficulty == "Medium":
            for settings, _ in read_back(subject, plain(item.stem[0])):
                views = [fill(view, world_of(subject, settings)) for view in subject.tone.views]
                assert item.answer == views[0] and set(texts) == set(views[1:])
        else:
            for settings, _ in read_back(subject, plain(item.stem[0])):
                world = world_of(subject, settings)
                parts = [(fill(subject.tone.first, world), subject.tone.accepts[0]), (fill(subject.tone.second, world), subject.tone.accepts[1])]
                verbs = [re.search(rf"(accepts|doubts)(?: both)? that {re.escape(part)}", item.answer) for part, _ in parts]
                if parts[0][1] != parts[1][1]:
                    assert [v[1] == "accepts" for v in verbs] == [yes for _, yes in parts]
            assert len(set(texts) | {item.answer}) == 5


# ------------------------------------------------------------------ what a test-taker could exploit
def test_length_of_passages(items):
    sizes = defaultdict(list)
    for t, item in items:
        sizes[t.difficulty].append(len(plain(item.stem[0]).split()))
    assert min(sizes["Easy"]) >= 100 and max(sizes["Easy"]) <= 195
    for level in ("Medium", "Hard"):
        assert min(sizes[level]) >= 120 and max(sizes[level]) <= 210
        assert sum(n > 190 for n in sizes[level]) <= 0.05 * len(sizes[level])
    assert sum(sizes["Easy"]) / len(sizes["Easy"]) < sum(sizes["Hard"]) / len(sizes["Hard"]) - 10


def test_answers_do_not_echo_the_passage(items):
    """On average the answer uses hardly more of the passage's words than the wrong options do, topic by topic. For Except the
    answer is a distortion of the passage, so there a slightly closer wording is what makes it a trap."""
    for topic in reading.TOPICS:
        right, wrong = [], []
        for _, item in by_topic(items, topic):
            passage = plain(item.stem[0])
            right.append(shared(item.answer, passage))
            wrong += [shared(text, passage) for text, _ in item.wrong]
        assert sum(right) / len(right) <= sum(wrong) / len(wrong) + (0.1 if topic == "Except" else 0.06), topic


def test_answers_are_not_the_longest_or_shortest(items):
    for topic in reading.TOPICS:
        longest = shortest = 0
        for _, item in (chosen := by_topic(items, topic)):
            sizes = [len(text) for text, _ in item.wrong]
            longest += len(item.answer) > max(sizes)
            shortest += len(item.answer) < min(sizes)
        assert longest <= 0.42 * len(chosen) and shortest <= 0.42 * len(chosen), (topic, longest / len(chosen), shortest / len(chosen))
