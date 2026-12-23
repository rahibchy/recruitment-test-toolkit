"""Rhetorical synthesis: read each option against the printed notes and check that only the answer does the job.

The checks work on the text of the question, not on what the build code recorded about its options.
"""
import random
import re
from collections import Counter

import pytest
from english_engine.formats import rhetorical_synthesis as rs
from english_engine.formats._synthesis_scenarios import SCENARIOS

BY_NAME = {s.name: s for s in SCENARIOS}


def low(text):
    return text[0].lower() + text[1:]


class Notes:
    """What the printed notes say, found by matching them against the scenario."""

    def __init__(self, s, bullets):
        self.a, self.b, self.what = low(s.a) if s.a.startswith("the ") else s.a, s.b, s.what
        self.bullets = bullets
        self.text = " ".join(bullets)
        self.all = re.sub(r"\(\w+\|(\w+)\)", r"\1", s.both)
        self.each = re.sub(r"\((\w+)\|\w+\)", r"\1", s.both)
        self.effect, self.cause = s.why
        self.va, self.vb = self.find(s.va), self.find(s.vb)
        self.series = self.changes(s)
        self.drive = s.change[6]
        self.size = next((b for b in bullets for n in s.size[2] if b.lower() == s.size[1].replace("#", f"{n:,}").lower()), None)
        self.result = self.after(("Result: ", "It turned out that "))
        self.did = self.after(("Method: ", f"For this, {s.study[0]} ")) if s.study else None

    def after(self, leads):
        return next((b[len(lead):] for b in self.bullets for lead in leads if b.startswith(lead)), None)

    def changes(self, s):
        """[(year, figure), (year, figure)] as printed."""
        head = s.change[1].split("#")[0].lower()
        for b in self.bullets:
            if b.startswith(s.change[0] + ": ") or (head and b.lower().startswith(head) and len(re.findall(r"\bin 20\d\d", b)) == 2):
                numbers = re.findall(r"\d[\d,]*", b.replace(", ", " , "))
                return [(numbers[1], numbers[0]), (numbers[3], numbers[2])]

    def find(self, phrase):
        pattern = "".join(p if p.startswith("(?:") else re.escape(p)
                          for p in re.split(r"(\(\?:[^)]*\))", re.sub(r"\[([^\]]+)\]", r"(?:\1)", phrase)))
        found = re.search(pattern, self.text, re.I)
        return found and low(found[0])

    def said_of(self, phrase, option):
        """The name that a phrase is attached to: the last one before it."""
        at = option.find(phrase)
        if at < 0:
            return None
        before = option[:at].lower()
        places = {name: before.rfind(name.lower()) for name in (self.a, self.b)}
        return max(places, key=places.get)

    def forms(self, clause):
        """A clause about a, in full or as it may read after a mention of a."""
        name, clause = re.escape(self.a.lower()), clause.lower()
        return {clause, re.sub(rf"\b{name}\b", "it", clause), re.sub(rf"the (\w+) of {name}", r"its \1", clause),
                re.sub(rf" (of|from|in|on|at|to) {name}", "", clause)}

    # each returns True when the option does that job truly
    def contrast(self, o):
        return self.said_of(self.va, o) == self.a and self.said_of(self.vb, o) == self.b \
            and not o.startswith(f"Unlike {self.b}, {self.a} {self.each}")

    def similarity(self, o):
        named = self.a.lower() in o.lower() and self.b.lower() in o.lower()
        return named and (f"both {self.all}" in o or f"oth {self.a} and {self.b} {self.all}" in o
                          or (re.search(rf"[Ll]ike {re.escape(self.b)}, .*{re.escape(self.each)}", o) is not None and "nlike" not in o)
                          or re.search(rf"{re.escape(self.each)}, and so (is|was|does|can) {re.escape(self.b)}", o) is not None)

    def introduced(self, o):
        return any(re.search(re.escape(self.a + link + self.what), o, re.I) for link in (" is ", ", ", ", which is "))

    def reason(self, o):
        effects = {self.effect, re.sub(rf"^{re.escape(self.a)} ", "it ", self.effect)}
        return any(form.lower() in o.lower() for e in effects
                   for form in (f"{e} because {self.cause}", f"because {self.cause}, {e}", f"since {self.cause}, {e}"))

    def changed(self, o):
        """Both years with their own figures, whichever order the sentence puts them in, and the right direction."""
        (y0, v0), (y1, v1) = self.series
        figures = [f.rstrip(",") for f in re.findall(r"\d[\d,]*", o)]
        up = int(v1.replace(",", "")) > int(v0.replace(",", ""))
        return figures in ([v0, y0, v1, y1], [y0, y1, v0, v1], [y0, v0, y1, v1]) and (" fell " if up else " rose ") not in o

    def change_explained(self, o):
        return self.changed(o) and any(f"because {form}" in o.lower() for form in self.forms(self.drive))

    def amount(self, o):
        if self.a.lower() in self.size.lower() and self.a.lower() not in o.lower():     # said of something else
            return False
        return any(form in o.lower() for form in self.forms(self.size))

    def latest(self, o, s):
        y1, v1 = self.series[1]
        return any(f"in {y1} {form}" in o.lower() for form in self.forms(s.change[1].replace("#", v1)))

    def found(self, o):
        return self.result in o

    def recommended(self, o, advice):
        lead = f"{advice[0]} should {advice[1]} {self.a}".lower()
        return o.lower().startswith(lead) and self.said_of(self.va, o) == self.a


def does_job(n, topic, level, s, o):
    hard = level == "Hard"
    return {
        "Contrast two things": lambda: n.contrast(o) and (not hard or n.introduced(o)),
        "Show a similarity": lambda: n.similarity(o) and (not hard or n.contrast(o)),
        "Explain a reason": lambda: n.reason(o) and (not hard or n.introduced(o)),
        "Show a change over time": lambda: n.change_explained(o) if hard else n.changed(o),
        "Specify a detail or amount": lambda: n.amount(o) and (not hard or n.latest(o, s)),
        "Introduce something new": lambda: n.introduced(o) and (not hard or n.amount(o)),
        "Present a finding": lambda: n.found(o) and (not hard or n.did in o),
        "Make a recommendation": lambda: n.recommended(o, s.advice) and (not hard or n.introduced(o)),
    }[topic]()


@pytest.fixture(scope="module", params=rs.TEMPLATES, ids=[t.id for t in rs.TEMPLATES])
def drawn(request):
    rng = random.Random(request.param.id)
    return request.param, [item for _ in range(250) if (item := request.param.build(rng, 0))]


def test_only_the_answer_does_the_job(drawn):
    t, items = drawn
    assert len(items) > 200
    for item in items:
        s = BY_NAME[item.scenario]
        n = Notes(s, item.stem[1].items)
        assert does_job(n, t.topic, t.difficulty, s, item.answer), (item.answer, item.stem)
        for text, _ in item.wrong:
            assert not does_job(n, t.topic, t.difficulty, s, text), (item.stem[2], text, item.answer)


def test_figures_come_from_the_notes(drawn):
    """The answer uses only figures in the notes; when Easy, so does every option, and none misreports anything."""
    t, items = drawn
    for item in items:
        s, notes = BY_NAME[item.scenario], " ".join(item.stem[1].items)
        figures = set(re.findall(r"\d[\d,]*\d|\d", notes))
        for text in [item.answer] + [w for w, _ in item.wrong if t.difficulty == "Easy"]:
            assert set(re.findall(r"\d[\d,]*\d|\d", text)) <= figures, text
            assert s.false_what not in text and not (s.study and s.study[4] in text)


def test_the_notes(drawn):
    t, items = drawn
    for item in items:
        bullets = item.stem[1].items
        assert len(bullets) == (6 if t.difficulty == "Hard" else 5) and len(set(bullets)) == len(bullets), bullets
        assert re.match(r"An? \w", item.stem[0]) and not re.match(r"A [aeiou]|An [^aeiou]", item.stem[0])


def test_kinds_of_wrong_option(drawn):
    """Medium and Hard misreport the notes in one or two options, Easy in none."""
    t, items = drawn
    signs = re.compile(r"^It (exchanges|presents a diff|presents a back|turns|reverses|gives the wrong|gives the figure to|gives the desc|misreports"
                       r"|reports the opp|reports no|gives the figure for|gets the first|gives two diff)"
                       r"|^This is (a difference|true of only)|figure is wrong")
    counts = Counter(sum(bool(signs.search(why)) for _, why in item.wrong) for item in items)
    if t.difficulty == "Easy":
        assert set(counts) == {0}
    else:
        assert counts[1] + counts[2] >= 0.9 * len(items), counts


def test_most_wrong_options_are_near_misses(drawn):
    """At Medium and Hard at least three of the four are about the goal itself and fail in part of it."""
    t, items = drawn
    for item in items:
        other_job = sum(why.startswith("It is true, but it") for _, why in item.wrong)
        assert other_job <= (1 if t.difficulty != "Easy" else 3), item.wrong
        assert len({why for _, why in item.wrong}) == 4


# verbs that may follow the name of a thing
VERBS = set("""
is has had can needs covers curves holds refuses flies takes works teaches broadcasts contains grows serves carries
collects plays must should waits seats uses does keeps closes stands moves practises knows cleans sinks produces reaches
bears weighs lasts
""".split())


def test_scenarios():
    assert len({s.name for s in SCENARIOS}) == len(SCENARIOS) >= 40
    assert min(Counter(t.difficulty for t in rs.TEMPLATES).values()) >= 8
    for s in SCENARIOS:
        texts = [s.what, s.false_what, s.va, s.vb, *s.why, *s.change[:3], s.change[6], *s.size[:2], s.size[3], *s.advice, *(s.study or ())]
        assert all(x == x.strip() and not x.endswith(".") for x in texts), s.name
        assert re.match(r"an? ", s.what) and re.match(r"an? ", s.false_what) and s.what != s.false_what, s.name
        assert "," not in s.what and "," not in s.va and "," not in s.vb, s.name
        assert re.search(r"\(\w+\|\w+\)", s.both), s.name
        starts, ends = s.change[4:6]
        assert max(starts) < min(ends) or min(starts) > max(ends), s.name
        assert s.change[1].count("#") == s.size[1].count("#") == 1
        assert s.change[3] in ("", " " + s.change[3].strip()) and len(set(s.size[2])) >= 3, s.name
        assert s.size[1].count(s.a) <= 1 and s.role == s.role.lower(), s.name
        for clause in (s.why[0], s.size[1], s.size[3]):   # after the name, "it" must be able to take its place
            if clause.startswith(s.a + " "):
                assert clause[len(s.a) + 1:].split()[0] in VERBS, clause
        assert s.b not in s.what and s.a not in s.what, s.name
