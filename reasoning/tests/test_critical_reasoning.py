"""Checks for critical reasoning that do not rely on the code that builds the questions.

The inference questions are read back from their English and tried out on groups of people or things. The written
scenarios are checked for the rules that make one option right and the others wrong.
"""
import random
import re
from collections import Counter
from itertools import product

import pytest

import reasoning_engine as engine
from reasoning_engine.formats import _critical_flaws as flaws
from reasoning_engine.formats import _critical_groups as data
from reasoning_engine.formats import _critical_parallel as parallel
from reasoning_engine.formats import critical_reasoning as cr

BY_ID = {t.id: t for t in cr.TEMPLATES}
SCENARIOS = {s.id: s for s in cr.SCENARIOS}


def draws(name, n):
    rng = random.Random(name)
    return [item for i in range(n) if (item := BY_ID[name].build(rng, i % 5))]


def words(text):
    return len(text.split())


# ------------------------------------------------------------------ the offer
def test_enough_templates_and_topics():
    for level in ("Easy", "Medium", "Hard"):
        here = [t for t in cr.TEMPLATES if t.difficulty == level]
        assert len(here) >= 15 and len({t.topic for t in here}) == 9


def test_length_of_the_text():
    for name in BY_ID:
        low = 14 if name.startswith("parallel") else 30 if name.startswith("inference") else 40
        for item in draws(name, 40):
            assert low <= words(item.stem[0]) <= 95, (name, words(item.stem[0]), item.stem[0])


# ------------------------------------------------------------------ inference: rules, read back from the English
def reader(group):
    """Every way of saying that a member has, or lacks, one of the properties: phrase -> literal."""
    phrases = {}
    for i, phrase in enumerate(group.properties):
        base, _, rest = phrase.partition(" ")
        if base == "be":
            forms = {("is", True), ("are", True), ("is not", False), ("are not", False)}
        else:
            single = {"have": "has", "go": "goes", "carry": "carries", "pay": "pays", "cross": "crosses", "coach": "coaches"}.get(base, base + "s")
            forms = {(single, True), (base, True), (f"does not {base}", False), (f"do not {base}", False)}
        for start, value in forms:
            phrases[f"{start} {rest}"] = (i, value)
    return phrases


def split_pair(text, phrases, joint=" "):
    """The two literals in "X joint Y", which must fit in exactly one way."""
    fits = [(phrases[a], phrases[b]) for a in phrases for b in phrases if text == a + joint + b]
    assert len(fits) == 1, text
    return fits[0]


def read(sentence, group, phrases):
    """A test of a list of cells: does the sentence hold in a group with these members?"""
    one, many, who = group.one, group.many, group.who
    s = sentence.rstrip(".")

    def rule(x, y):
        return lambda cells: all(c[y[0]] == y[1] for c in cells if c[x[0]] == x[1])

    def opposite(x):
        return x[0], not x[1]

    if m := re.fullmatch(rf"If an? {one} (.+), (?:it|they) (.+)", s):
        return rule(phrases[m[1]], phrases[m[2]])
    if m := re.fullmatch(rf"No {one} (.+) unless (?:it|they) (.+)", s):
        return rule(phrases[m[1]], phrases[m[2]])
    if m := re.fullmatch(rf"Only {many} {who} (.+)", s):
        y, x = split_pair(m[1], phrases)
        return rule(x, y)
    if m := re.fullmatch(rf"All {many} {who} (.+)", s):
        return rule(*split_pair(m[1], phrases))
    if m := re.fullmatch(rf"(Some|Most) {many} {who} (.+)", s):
        x, y = split_pair(m[2], phrases)

        def share(cells):
            having = [c for c in cells if c[x[0]] == x[1]]
            hits = sum(c[y[0]] == y[1] for c in having)
            return hits > 0 if m[1] == "Some" else 2 * hits > len(having)

        return share
    if m := re.fullmatch(rf"(Every|No) {one} {who} (.+)", s):
        text, denied = m[2], m[1] == "No"
        for a, x in phrases.items():
            if text == a:
                continue
            if text.startswith(a + " and "):
                x2, y = split_pair(text[len(a) + 5:], phrases)
                y = opposite(y) if denied else y
                return lambda cells: all(c[y[0]] == y[1] for c in cells if c[x[0]] == x[1] and c[x2[0]] == x2[1])
            if text.startswith(a + " ") and " or " in text and not denied:
                for b, y1 in phrases.items():
                    for d, y2 in phrases.items():
                        if text == f"{a} {b} or {d}":
                            return lambda cells: all(c[y1[0]] == y1[1] or c[y2[0]] == y2[1] for c in cells if c[x[0]] == x[1])
        x, y = split_pair(text, phrases)
        return rule(x, opposite(y) if denied else y)
    raise AssertionError(f"not understood: {sentence}")


RULES = ["inference_chain_easy", "inference_chain_medium", "inference_chain_hard", "inference_some_easy", "inference_some_medium",
         "inference_outcomes_easy", "inference_outcomes_medium", "inference_most_hard"]


@pytest.mark.parametrize("name", RULES)
def test_rules_give_exactly_one_answer(name):
    outcomes = "outcomes" in name
    groups = {g.id: g for g in (data.OUTCOMES if outcomes else data.GROUPS)}
    rng = random.Random(name)
    for item in draws(name, 60):
        group = groups[item.scenario]
        phrases = reader(group)
        assert item.stem[0].startswith(group.intro)
        sentences = re.findall(r"[A-Z][^.]*\.", item.stem[0][len(group.intro):])
        premises = [read(s, group, phrases) for s in sentences]
        assert len(premises) >= 2
        kinds = [c for c in product((True, False), repeat=5) if not outcomes or sum(c[:3]) == 1]
        # kinds of member that break none of the rules; "some" and "most" are about the whole group and are tested later
        general = [p for s, p in zip(sentences, premises) if not s.startswith(("Some", "Most"))]
        kinds = [c for c in kinds if all(p([c]) for p in general)]
        answer, wrong = read(item.answer, group, phrases), [read(text, group, phrases) for text, _ in item.wrong]
        refuted = [False] * 4
        tried = 0
        for _ in range(4000):
            cells = rng.choices(kinds, k=rng.randint(1, 9))
            if not all(p(cells) for p in premises):
                continue
            if "most" in name and not all(any(c[i] == v for c in cells) for i in range(5) for v in (True, False)):
                continue     # "most" says nothing about a class without members
            tried += 1
            assert answer(cells), (item.stem[0], item.answer, cells)
            refuted = [r or not w(cells) for r, w in zip(refuted, wrong)]
            if tried > 150 and all(refuted):
                break
        assert all(refuted), (item.stem[0], item.wrong, refuted, tried)


# ------------------------------------------------------------------ inference: figures
@pytest.mark.parametrize("name", ["inference_shares_easy", "inference_shares_medium"])
def test_shares(name):
    contexts = {c[0]: c for c in data.COUNTS}
    for item in draws(name, 400):
        _, _, _, _, part, rest = contexts[item.scenario]
        text = item.stem[0]
        periods = next(p for p in data.PERIODS if p[0].lower() in text.lower() and p[1].lower() in text.lower())
        if name.endswith("easy"):
            t1, t2 = (int(n.replace(",", "")) for n in re.findall(r"(?:it|\w+) (?:\w+ )?(\d[\d,]*) \w+, and", text))
            s1, s2 = map(int, re.findall(r"(\d+)% of them", text))
        else:
            t1, m = 100, re.search(r"(\d+)% (more|fewer)|(twice) as many", text)
            t2 = 200 if m[3] else 100 + int(m[1]) * (1 if m[2] == "more" else -1)
            s1, s2 = int(re.search(r"(\d+)% of them", text)[1]), int(re.search(r"the share was (\d+)%", text)[1])
        amount = {(part, 0): t1 * s1, (part, 1): t2 * s2, (rest, 0): t1 * (100 - s1), (rest, 1): t2 * (100 - s2)}

        def holds(claim):
            if m := re.fullmatch(rf"More ({part}) than ({rest}) were .+ {periods[1]}\.", claim):
                return amount[part, 1] > amount[rest, 1]
            m = re.fullmatch(rf"(More|Fewer|As many|At least twice as many) ({part}|{rest}) were .+ {periods[1]} (?:than|as) {periods[0]}\.", claim)
            old, new = amount[m[2], 0], amount[m[2], 1]
            return {"More": new > old, "Fewer": new < old, "As many": new == old, "At least twice as many": new >= 2 * old}[m[1]]

        assert holds(item.answer) and not any(holds(text) for text, _ in item.wrong), (text, item.answer, item.wrong)


def test_two_parts():
    for item in draws("inference_two_parts_medium", 200):
        a, b = map(int, re.search(r"is (\d+)% for .+? and (\d+)% for", item.stem[0]).groups())
        rates = [(a * i + b * (100 - i)) / 100 for i in range(1, 100)]
        tests = {"Exactly": lambda r, n: r == n[0], "At least": lambda r, n: r >= n[0], "At most": lambda r, n: r <= n[0],
             "Less than": lambda r, n: r < n[0],
                 "More than": lambda r, n: r > n[0] and (len(n) == 1 or r < n[1])}

        def certain(claim):
            start = next((s for s in tests if claim.startswith(s)), None)
            if start is None:
                assert " has more " in claim      # the sizes of the parts are not given
                return False
            numbers = [int(n) for n in re.findall(r"(\d+)%", claim)]
            return all(tests[start](r, numbers) for r in rates)

        assert "not known how they are divided" in item.stem[0]
        assert certain(item.answer) and not any(certain(text) for text, _ in item.wrong)


def test_overlap():
    for item in draws("inference_overlap_hard", 300):
        a, b = map(int, re.search(r"found that (\d+)% .+ and that (\d+)%", item.stem[0]).groups())
        groups = [(both, a - both, b - both, 100 - a - b + both) for both in range(101)
                  if 0 <= a - both and 0 <= b - both and 100 - a - b + both >= 0]

        def certain(claim):
            def holds(group):
                both, x, y, neither = group
                amount = neither if " neither " in claim else both
                if claim.startswith("More ") and "only one of them" in claim:
                    return both > x + y
                if claim.startswith("Some"):
                    return amount > 0
                if "half" in claim:
                    return amount < 50 if claim.startswith("Fewer") else amount > 50
                n = int(re.search(r"(\d+)%", claim)[1])
                return {"At least": amount >= n, "No more than": amount <= n, "Exactly": amount == n}[claim.split(f" {n}%")[0]]
            return all(map(holds, groups))

        assert certain(item.answer) and not any(certain(text) for text, _ in item.wrong), (item.stem, item.answer, item.wrong)


# ------------------------------------------------------------------ parallel reasoning
def form_of(argument):
    """The form of an argument, found from which clauses are repeated in it. Different wordings give the same letters."""
    letters = {}
    banks = ("forward", parallel.TRIPLES), ("either", parallel.PAIRS), ("all no", parallel.PEOPLE)
    clauses = [parallel._slots(name, content) for name, bank in banks for content in bank]
    text = argument[0].lower() + argument[1:]
    text = re.sub(r"([.] )([A-Z])", lambda m: m[1] + m[2].lower(), text)
    found = []
    for slots in clauses:
        for slot, clause in slots.items():
            if slot != "place" and re.search(rf"\b{re.escape(clause)}\b", text):
                found.append((clause, slot))
    for clause, slot in sorted(set(found), key=lambda f: -len(f[0])):
        name = slot.removeprefix("n")
        text = re.sub(rf"\b{re.escape(clause)}\b", ("NOT " if slot[0] == "n" else "") + "<" + name + ">", text)
    order = re.findall(r"<(\w)>", text)
    for x in order:
        letters.setdefault(x, str(len(letters) + 1))
    text = re.sub(r"<(\w)>", lambda m: letters[m[1]], text)
    return re.sub(r"^in [^,]+, ", "", text)


@pytest.mark.parametrize("name", ["parallel_easy", "parallel_medium", "parallel_groups", "parallel_chain"])
def test_parallel_has_one_option_of_the_same_form(name):
    for item in draws(name, 150):
        form = form_of(item.stem[0])
        assert "<" not in form and re.search(r"\b1\b", form)
        assert form_of(item.answer) == form, (item.stem[0], item.answer)
        assert all(form_of(text) != form for text, _ in item.wrong)
        # nobody appears twice, so the contents give no hint
        assert len({text.split(".")[0] for text, _ in item.wrong} | {item.stem[0].split(".")[0], item.answer.split(".")[0]}) == 6


def holds_always(name):
    """Whether a form of argument is sound, tried out on all cases."""
    _, _, premises, conclusion, _ = parallel.FORMS[name]
    if name in parallel.GROUP_FORMS:
        def value(text, cells):
            text = text.removeprefix("In {place}, ").rstrip(".")
            m = re.fullmatch(r"(all|no|some) \{(\w)\} are (not )?\{(\w)\}", text[0].lower() + text[1:])
            x, y = "ABC".index(m[2]), "ABC".index(m[4])
            both, only = any(c[x] and c[y] for c in cells), any(c[x] and not c[y] for c in cells)
            return {"all": not only, "no": not both, "some": only if m[3] else both}[m[1]]
        kinds = list(product((True, False), repeat=3))
        cases = [[k for k, used in zip(kinds, pick) if used] for pick in product((True, False), repeat=8)]
    else:
        def value(text, case):
            text = text.rstrip(".")
            if m := re.fullmatch(r"[Ii]f \{(\w+)\}, \{(\w+)\}", text):
                return not case[m[1]] or case[m[2]]
            if m := re.fullmatch(r"(?:Either )?\{(\w+)\} or \{(\w+)\}(?:, or both)?", text):
                return case[m[1]] or case[m[2]]
            return case[text.strip("{}")]
        cases = []
        for values in product((True, False), repeat=5):
            case = dict(zip("PQRXY", values))
            cases.append(case | {"n" + k: not v for k, v in case.items()})
    return all(value(conclusion, c) for c in cases if all(value(p, c) for p in premises))


def test_forms_are_labelled_correctly():
    for name, form in parallel.FORMS.items():
        assert holds_always(name) == form[1], name


# ------------------------------------------------------------------ written scenarios
def roles(s):
    return {"assume": s.assume, "strong": s.strong, "help": s.help, "hurt": s.hurt, "repeat": (s.repeat, "-"),
            **{f"neutral {i}": x for i, x in enumerate(s.neutral)}}


def test_scenarios_are_many_and_spread_evenly():
    assert len(SCENARIOS) == len(cr.SCENARIOS) >= 60
    count = Counter(s.schema for s in cr.SCENARIOS)
    assert set(count) == set(flaws.FLAWS) == set(flaws.NOT_FLAWS) and set(count.values()) == {5}
    texts = [t for s in cr.SCENARIOS for t, _ in roles(s).values()]
    assert len(texts) == len(set(texts))


@pytest.mark.parametrize("s", cr.SCENARIOS, ids=lambda s: s.id)
def test_scenario(s):
    assert len(s.neutral) == 4
    assert re.search(r"concludes?$", s.who) and s.gap.endswith(".") and not s.claim.endswith(".") and not s.ask.endswith((".", "?"))
    texts = [t for t, _ in roles(s).values()]
    sizes = [len(t) for t in texts]
    assert max(sizes) <= 120 and min(sizes) >= 60 and max(sizes) <= 1.8 * min(sizes)
    for text, why in roles(s).values():
        assert re.match(r"[A-Z]", text) and text.endswith(".") and text.count(".") == 1 and why
    for text, _ in [s.help, s.hurt] + s.neutral:      # these also follow "the possibility that" or "whether"
        assert text.split()[0] not in ("If", "When", "Where", "After", "This", "It", "So", "At", "Of", "On"), text
    # two statements must not be the same thing in other words
    bags = [set(re.findall(r"[a-z0-9]{4,}", t.lower())) for t in texts]
    for i in range(len(bags)):
        for j in range(i if i != 3 else 2):     # what helps and what harms may differ in one detail only
            assert len(bags[i] & bags[j]) / len(bags[i] | bags[j]) < 0.72, (texts[i], texts[j])
    # a name that starts a statement keeps its capital when the statement is built into a sentence
    names = set(re.findall(r"(?<=[a-z,] )[A-Z][a-z]+", s.facts + " " + s.claim + ". " + " ".join(texts)))
    for text in texts:
        assert (text.split()[0] in names) <= (cr.low(text)[0].isupper()), text


def role_of(text, s):
    text = text.rstrip(".").removeprefix("Whether ").casefold()
    if text == s.ask.casefold():
        return "ask"
    return next(r.split()[0] for r, (t, _) in roles(s).items() if t.rstrip(".").casefold() == text)


RIGHT = {"strengthen": "help", "weaken": "hurt", "assumption": "assume", "evaluate": "ask", "doubt": "hurt", "flaw_overlooked": "hurt"}
# roles that would give a second right answer, or an arguable one
FORBIDDEN = {"strengthen": {"assume", "strong", "ask"}, "weaken": {"ask"}, "assumption": {"repeat", "ask"},
             "evaluate": {"help", "hurt", "assume", "strong"},
             "doubt": {"assume", "strong"}, "flaw_overlooked": {"assume", "strong"}}


@pytest.mark.parametrize("kind", RIGHT)
def test_options_are_chosen_by_role(kind):
    for name in (n for n in BY_ID if n.startswith(kind)):
        level = BY_ID[name].difficulty
        for item in draws(name, 150):
            s = SCENARIOS[item.scenario]
            assert role_of(item.answer, s) == RIGHT[kind]
            others = [role_of(text, s) for text, _ in item.wrong]
            assert not set(others) & (FORBIDDEN[kind] | {RIGHT[kind]}) and len(others) == 4
            if kind in ("strengthen", "weaken", "doubt", "flaw_overlooked"):
                assert {{"strengthen": "hurt"}.get(kind, "help"), "repeat"} <= set(others)  # at least two real traps
            if kind == "evaluate":
                assert "repeat" in others
            assert others.count("neutral") <= (3 if kind == "evaluate" else 2)
            if kind == "assumption" and level == "Hard":
                assert {"strong", "help"} <= set(others)


def test_named_flaws():
    kind_of = {text: k for k, (texts, _) in flaws.FLAWS.items() for text in texts}
    general = {text for text, _ in flaws.GENERAL}
    for name in (n for n in BY_ID if n.startswith("flaw_named")):
        for item in draws(name, 150):
            schema = SCENARIOS[item.scenario].schema
            assert kind_of[item.answer] == schema
            for text, _ in item.wrong:
                assert (text in general and BY_ID[name].difficulty == "Easy") or kind_of[text] in flaws.NOT_FLAWS[schema]
    for schema, others in flaws.NOT_FLAWS.items():
        assert len(others) >= 4 and schema not in others and set(others) <= set(flaws.FLAWS)


@pytest.mark.parametrize("entries", [cr.PUZZLES, cr.COMPLETIONS], ids=["puzzles", "completions"])
def test_puzzles_and_completions(entries):
    assert set(Counter(e.level for e in entries).values()) == {6} and len({e.id for e in entries}) == len(entries)
    for e in entries:
        keys = e.keys if hasattr(e, "keys") else [e.answer]
        texts = [t for t, _ in keys + e.wrong]
        assert len(e.wrong) == 5 and len(set(texts)) == len(texts) and all(why.endswith(".") for _, why in keys + e.wrong)
        assert max(map(len, texts)) <= 1.6 * min(map(len, texts)), e.id
        assert all(t.endswith(".") and not t.endswith("..") for t in texts)


def test_the_length_of_the_answer_gives_nothing_away_in_any_topic():
    places = {}
    for name, t in BY_ID.items():
        for item in draws(name, 60):
            longer = sum(len(text) > len(item.answer) for text, _ in item.wrong)
            places.setdefault(t.topic, []).append(longer)
    for topic, found in places.items():
        for extreme in (0, 4):
            assert found.count(extreme) / len(found) <= 0.35, (topic, Counter(found))


def test_a_possessive_name_keeps_its_capital():
    assert cr.low("Aldergate's win was luck.") == "Aldergate's win was luck"
    assert cr.low("The win was luck.") == "the win was luck"
