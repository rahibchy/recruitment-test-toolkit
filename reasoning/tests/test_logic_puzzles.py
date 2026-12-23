"""Solves the logic puzzles a second time from their printed text alone.

Nothing here comes from the puzzle modules. The setup, the conditions, the question and the options are read back
from English, all arrangements are listed again, and the answer has to come out the same. A sentence that this
reader does not know is a failure, so a change of wording must be made in both places.
"""
import os
import random
import re
import subprocess
import sys
from collections import Counter
from itertools import permutations, product
from pathlib import Path

import pytest

import reasoning_engine as engine

FORM = engine.FORMATS["logic-puzzles"]
WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight".split())}
RANKS = "first second third fourth fifth sixth seventh".split()
PER_TEMPLATE = int(os.environ.get("PUZZLES_PER_TEMPLATE", 12))
SEED = os.environ.get("PUZZLE_SEED", "check")


def text(runs):
    return "".join(r["text"] for r in runs)


def names_in(piece):
    return re.split(r", | and ", piece)


class Reader:
    """The world of one puzzle: every arrangement the setup allows, and what sentences mean in it."""

    def __new__(cls, setup):
        if cls is Reader:
            for sign, kind in (("evenly spaced", Circle), ("positions are numbered", Line), ("rows are called", Rows), (" chosen ", Chosen),
                               ("has a different", Matched), (" used are ", Shared), ("Of the ", Featured), ("exactly one", Divided),
                               ("one after another", Ordered)):
                if sign in setup:
                    return object.__new__(kind)
            raise AssertionError(f"unknown setup: {setup}")
        return object.__new__(cls)

    def __init__(self, setup):
        self.setup = setup
        self.names = names_in(re.search(r": ([^:.]+)\.", setup)[1])
        self.read_setup(setup)
        assert len(set(self.names)) == len(self.names) and all(re.fullmatch(r"[A-Z][a-z]+", n) for n in self.names), self.names
        self.worlds = list(self.arrangements())

    def read_setup(self, setup):
        assert f"{WORDS_FOR[len(self.names)]} " in setup.lower()

    def meaning(self, sentence):
        """A sentence as a function of an arrangement."""
        sentence = sentence[0].upper() + sentence[1:]
        if m := re.fullmatch(r"If (.+?), then (.+)", sentence):
            a, b = self.meaning(m[1]), self.meaning(re.sub(r" (also) chosen$", " chosen", re.sub(r" either$", "", m[2])))
            self.together(a, b, sentence)
            return lambda w: not a(w) or b(w)
        if m := re.fullmatch(r"Either (.+), but not both", sentence):
            for cut in re.finditer(" or ", m[1]):
                try:
                    a, b = self.meaning(m[1][: cut.start()]), self.meaning(m[1][cut.end():])
                except AssertionError:
                    continue
                self.together(a, b, sentence)
                return lambda w: a(w) != b(w)
        found = self.simple(sentence)
        assert found, f"cannot read: {sentence}"
        return found

    def together(self, a, b, sentence):
        assert any(a(w) and b(w) for w in self.worlds), f"the two parts can never both hold: {sentence}"

    def the(self, *names):
        assert all(n in self.names for n in names), names
        return names


WORDS_FOR = {i: w for w, i in WORDS.items()}
NAME = r"([A-Z][a-z]+)"


class Ordered(Reader):
    """An arrangement is {name: place}."""

    def arrangements(self):
        n = len(self.names)
        for places in product(range(1, n + 1), repeat=n):
            if len(set(places)) == n:
                yield dict(zip(self.names, places))

    def rank(self, word):
        return len(self.names) if word == "last" else RANKS.index(word) + 1

    def simple(self, s):
        rank = rf"({'|'.join(RANKS)}|last)"
        if m := re.fullmatch(rf"{NAME} .+ at some time after {NAME} and at some time before {NAME}", s):
            a, b, c = self.the(*m.groups())
            return lambda w: w[b] < w[a] < w[c]
        if m := re.fullmatch(rf"{NAME} .+ at some time before {NAME}", s):
            a, b = self.the(*m.groups())
            return lambda w: w[a] < w[b]
        if m := re.fullmatch(rf"{NAME} (.+) immediately before or immediately after {NAME}", s):
            a, b = self.the(m[1], m[3])
            no = " not " in s
            return lambda w: (abs(w[a] - w[b]) == 1) != no
        if m := re.fullmatch(rf"{NAME} [a-z ]+ immediately before {NAME}", s):
            a, b = self.the(*m.groups())
            assert " not " not in s
            return lambda w: w[a] + 1 == w[b]
        if m := re.fullmatch(rf"{NAME} [a-z ]+ either {rank} or {rank}", s):
            a, places = self.the(m[1])[0], {self.rank(m[2]), self.rank(m[3])}
            return lambda w: w[a] in places
        if m := re.fullmatch(rf"{NAME} [a-z ]+ {rank}", s):
            a, place, no = self.the(m[1])[0], self.rank(m[2]), " not " in s
            return lambda w: (w[a] == place) != no
        return self.between(s)

    def between(self, s):
        if m := re.fullmatch(rf"Exactly (one|two) [a-z ]+ between {NAME} and {NAME}", s):
            a, b = self.the(m[2], m[3])
            return lambda w: abs(w[a] - w[b]) == WORDS[m[1]] + 1

    def show(self, w):
        return ", ".join(sorted(w, key=w.get))


class Line(Ordered):
    def simple(self, s):
        if m := re.fullmatch(rf"{NAME} (?:is|be) (not )?in position (\d)", s):
            a = self.the(m[1])[0]
            return lambda w: (w[a] == int(m[3])) != bool(m[2])
        if m := re.fullmatch(rf"{NAME} is in either position (\d) or position (\d)", s):
            a = self.the(m[1])[0]
            return lambda w: w[a] in (int(m[2]), int(m[3]))
        if m := re.fullmatch(rf"{NAME} is at one end of the line", s):
            a = self.the(m[1])[0]
            return lambda w: w[a] in (1, len(self.names))
        if m := re.fullmatch(rf"{NAME} is somewhere to the right of {NAME} and somewhere to the left of {NAME}", s):
            a, b, c = self.the(*m.groups())
            return lambda w: w[b] < w[a] < w[c]
        if m := re.fullmatch(rf"{NAME} is (somewhere to the left of|immediately to the left of|next to|not next to) {NAME}", s):
            a, b = self.the(m[1], m[3])
            return {"somewhere to the left of": lambda w: w[a] < w[b], "immediately to the left of": lambda w: w[b] - w[a] == 1,
                    "next to": lambda w: abs(w[a] - w[b]) == 1, "not next to": lambda w: abs(w[a] - w[b]) > 1}[m[2]]
        return self.between(s)


class Circle(Ordered):
    """Places are counted clockwise from the first name."""

    def arrangements(self):
        return (w for w in super().arrangements() if w[self.names[0]] == 1)

    def simple(self, s):
        n = len(self.names)
        assert n == 6 and "directly opposite the place three further round" in self.setup

        def beside(w, a, b):
            return abs(w[a] - w[b]) in (1, n - 1)

        if m := re.fullmatch(rf"{NAME} [a-z ]+ in the next place clockwise from {NAME}", s):
            a, b = self.the(*m.groups())
            return lambda w: w[a] == w[b] % n + 1
        if m := re.fullmatch(rf"{NAME} [a-z]+ next to either {NAME} or {NAME}, but not next to both", s):
            a, b, c = self.the(*m.groups())
            return lambda w: beside(w, a, b) + beside(w, a, c) == 1
        if m := re.fullmatch(rf"{NAME} [a-z]+ next to both {NAME} and {NAME}", s):
            a, b, c = self.the(*m.groups())
            return lambda w: beside(w, a, b) and beside(w, a, c)
        if m := re.fullmatch(rf"{NAME} [a-z ]*?(not )?(?:[a-z]+ )?(next to|directly opposite) {NAME}", s):
            a, b = self.the(m[1], m[4])
            no = " not " in s
            return (lambda w: beside(w, a, b) != no) if m[3] == "next to" else lambda w: (abs(w[a] - w[b]) == 3) != no


class Rows(Reader):
    """An arrangement is {name: (row, column)}, the row being 1 for the upper or back row."""

    def read_setup(self, setup):
        super().read_setup(setup)
        m = re.search(r"called the (\w+) row and the (\w+) row, .* a left, a middle and a right column", setup)
        self.rows = [m[1], m[2]]
        over = re.search(rf"the place in the {m[1]} row is directly (\w+) the place in the {m[2]} row", setup)
        self.over = over[1]
        assert self.over in ("above", "behind")

    def arrangements(self):
        spots = [(r, c) for r in (1, 2) for c in (1, 2, 3)]
        return (dict(zip(self.names, p)) for p in permutations(spots))

    def simple(self, s):
        if m := re.fullmatch(rf"{NAME} is in the same row as {NAME} and immediately to the left of \2", s):
            a, b = self.the(*m.groups())
            return lambda w: w[a][0] == w[b][0] and w[a][1] + 1 == w[b][1]
        if m := re.fullmatch(rf"{NAME} is (not )?in the same (row|column) as {NAME}", s):
            (a, b), part = self.the(m[1], m[4]), ("row", "column").index(m[3])
            return lambda w: (w[a][part] == w[b][part]) != bool(m[2])
        if m := re.fullmatch(rf"{NAME} (?:is|be) (not )?in the (left|middle|right) column", s):
            a, c = self.the(m[1])[0], ("left", "middle", "right").index(m[3]) + 1
            return lambda w: (w[a][1] == c) != bool(m[2])
        if m := re.fullmatch(rf"{NAME} is in the (\w+) row", s):
            a, r = self.the(m[1])[0], self.rows.index(m[2]) + 1
            return lambda w: w[a][0] == r
        if m := re.fullmatch(rf"{NAME} (?:is|be) directly (\w+) {NAME}", s):
            a, b = self.the(m[1], m[3])
            assert m[2] == self.over
            return lambda w: w[a] == (1, w[b][1]) and w[b][0] == 2

    def show(self, w):
        at = {spot: name for name, spot in w.items()}
        return "; ".join(f"{row} row: " + ", ".join(at[r, c] for c in (1, 2, 3)) for r, row in enumerate(self.rows, 1))


class Chosen(Reader):
    """An arrangement is the set of names chosen."""

    def __init__(self, setup):
        self.setup = setup
        m = re.search(r"The (\w+) are ([^.]+)\.", setup)
        self.names = names_in(m[2])
        assert len(self.names) == WORDS[m[1]]
        first = re.match(r"(Exactly (\w+)|One or more) of (\w+) ", setup)
        assert WORDS[first[3]] == len(self.names)
        sizes = {WORDS[first[2]]} if first[2] else set(range(1, len(self.names) + 1))
        assert bool(first[2]) != ("Any number" in setup)
        every = (frozenset(n for n, x in zip(self.names, bits) if x) for bits in product((0, 1), repeat=len(self.names)))
        self.worlds = [w for w in every if len(w) in sizes]

    def simple(self, s):
        if m := re.fullmatch(rf"{NAME} be chosen together with {NAME}", s):
            pair = set(self.the(*m.groups()))
            return lambda w: pair <= w
        if m := re.fullmatch(rf"{NAME} is (not )?chosen", s):
            a = self.the(m[1])[0]
            return lambda w: (a in w) != bool(m[2])
        if m := re.fullmatch(r"(Exactly|At least) (one|two) of (.+) (?:is|are) chosen(, and possibly both)?", s):
            group, k = set(self.the(*names_in(m[3]))), WORDS[m[2]]
            return (lambda w: len(group & w) == k) if m[1] == "Exactly" else lambda w: len(group & w) >= k
        if m := re.fullmatch(rf"{NAME} and {NAME} are (.+)", s):
            pair = set(self.the(m[1], m[2]))
            allowed = {"not both chosen": (0, 1), "either both chosen or both left out": (0, 2), "both chosen": (2,), "both left out": (0,)}[m[3]]
            return lambda w: len(pair & w) in allowed

    def show(self, w):
        return ", ".join(n for n in self.names if n in w)


class Divided(Reader):
    """An arrangement is {name: group}."""

    def __init__(self, setup):
        self.setup = setup
        m = re.search(r": (the [^.]+)\. The \w+ are ([^.]+)\. (.+)", setup)
        self.groups = [g.removeprefix("the ") for g in names_in(m[1])]
        self.names = names_in(m[2])
        assert f"{WORDS_FOR[len(self.names)]} " in setup.lower() and f"{WORDS_FOR[len(self.groups)]} " in setup
        assert re.match(r"Each \w+ is .+ exactly one \w+", m[3])
        n = len(self.names)
        if "at least one" in m[3]:
            fits = lambda counts: min(counts) >= 1
        elif each := re.search(r"and each \w+ has exactly (\w+) ", m[3]):
            fits = lambda counts: set(counts) == {WORDS[each[1]]}
        else:
            sizes = [WORDS[re.search(rf"[Tt]he {g} has exactly (\w+)", m[3])[1]] for g in self.groups]
            fits = lambda counts: list(counts) == sizes
        self.worlds = [dict(zip(self.names, p)) for p in product(self.groups, repeat=n) if fits([p.count(g) for g in self.groups])]

    def simple(self, s):
        group = rf"(?:in|on|at|by) the ({'|'.join(self.groups)})"
        if m := re.fullmatch(rf"Exactly one of {NAME} and {NAME} is .*?{group}", s):
            a, b = self.the(m[1], m[2])
            return lambda w: (w[a] == m[3]) + (w[b] == m[3]) == 1
        if m := re.fullmatch(rf"Exactly (one|two|three) [a-z]+ (?:is|are) .*?{group}", s):
            return lambda w: list(w.values()).count(m[2]) == WORDS[m[1]]
        if m := re.fullmatch(rf"{NAME} (?:is|be) (not )?(?:served )?{group}", s):
            a = self.the(m[1])[0]
            return lambda w: (w[a] == m[3]) != bool(m[2])
        if m := re.fullmatch(rf"{NAME} and {NAME} are .*?(the same|different) \w+", s):
            a, b = self.the(m[1], m[2])
            return lambda w: (w[a] == w[b]) == (m[3] == "the same")
        if m := re.fullmatch(rf"{NAME} be .*?the same \w+ as {NAME}", s):
            a, b = self.the(*m.groups())
            return lambda w: w[a] == w[b]

    def show(self, w):
        return "; ".join(f"{g}: " + ", ".join(n for n in self.names if w[n] == g) for g in self.groups)


class Matched(Reader):
    """An arrangement is {name: (value, ...)}, one value for each feature."""

    def read_setup(self, setup):
        super().read_setup(setup)
        self.features = []
        for m in re.finditer(r"has a different [a-z ]+: ([^.]+)\.", setup):
            phrases = [p.removeprefix("one ").split() for p in names_in(m[1])]
            differ = [i for i in range(len(phrases[0])) if len({p[i] for p in phrases}) > 1]
            assert len(phrases) == len(self.names) and len(differ) == 1
            self.features.append([p[differ[0]] for p in phrases])
        self.owner = {v: i for i, values in enumerate(self.features) for v in values}

    def arrangements(self):
        for values in product(*(permutations(f) for f in self.features)):
            yield dict(zip(self.names, zip(*values)))

    def value(self, phrase):
        found = [w for w in phrase.split() if w in self.owner]
        assert len(found) == 1, phrase
        return found[0]

    def simple(self, s):
        if m := re.fullmatch(r"The person who (.+?) (also|does not) (.+)", s):
            v, u, no = self.value(m[1]), self.value(m[3]), m[2] == "does not"
            return lambda w: any(v in x and u in x for x in w.values()) != no
        if m := re.fullmatch(rf"Either {NAME} or {NAME} (.+)", s):
            (a, b), v = self.the(m[1], m[2]), self.value(m[3])
            return lambda w: v in w[a] or v in w[b]
        if m := re.fullmatch(rf"{NAME} either (.+) or (.+)", s):
            a, v, u = self.the(m[1])[0], self.value(m[2]), self.value(m[3])
            return lambda w: v in w[a] or u in w[a]
        if m := re.fullmatch(rf"{NAME} (does not )?(.+)", s):
            a, v = self.the(m[1])[0], self.value(m[3])
            return lambda w: (v in w[a]) != bool(m[2])

    def show(self, w):
        return "; ".join(f"{n}: {' and '.join(w[n])}" for n in self.names)


class Shared(Reader):
    """An arrangement is {name: number of the day, week or floor}."""

    def read_setup(self, setup):
        super().read_setup(setup)
        m = re.search(r"The (day|week|floor)s used are ([^.]+?), (?:in that order|from lowest to highest)\. Each \w+ .+? (?:in|on) exactly one \1\.",
                      setup)
        self.slots = names_in(m[2])
        if exact := re.search(r"\. Exactly (\w+) [a-z ]+(?:each|on each) \w+\.", setup):
            self.low = self.high = WORDS[exact[1]]
        else:
            m = re.search(r"\. At least (\w+) and at most (\w+) ", setup)
            self.low, self.high = WORDS[m[1]], WORDS[m[2]]
        assert "same" in setup and "count as neither" in setup

    def arrangements(self):
        for p in product(range(len(self.slots)), repeat=len(self.names)):
            if all(self.low <= p.count(i) <= self.high for i in range(len(self.slots))):
                yield dict(zip(self.names, p))

    def simple(self, s):
        slot = rf"({'|'.join(self.slots)})"
        if m := re.fullmatch(rf"No other \w+ .+ (?:on|in) the same (?:day|week|floor) as {NAME}", s):
            a = self.the(m[1])[0]
            return lambda w: list(w.values()).count(w[a]) == 1
        if m := re.fullmatch(rf"{NAME} [a-z ]+ (?:on|in) {slot} or {slot}", s):
            a, two = self.the(m[1])[0], {self.slots.index(m[2]), self.slots.index(m[3])}
            return lambda w: w[a] in two
        if m := re.fullmatch(rf"{NAME} [a-z -]+ (?:on|in) {slot}", s):
            a, d, no = self.the(m[1])[0], self.slots.index(m[2]), " not " in s
            return lambda w: (w[a] == d) != no
        if m := re.fullmatch(rf"{NAME} [a-z ]+ (?:on|in) the same (?:day|week|floor) as {NAME}", s):
            a, b = self.the(*m.groups())
            no = " not " in s
            return lambda w: (w[a] == w[b]) != no
        if m := re.fullmatch(rf"{NAME} [a-z ]+ (?:on an earlier day|in an earlier week|on a lower floor) than {NAME}", s):
            a, b = self.the(*m.groups())
            return lambda w: w[a] < w[b]
        if m := re.fullmatch(rf"{NAME} [a-z ]+ exactly one (?:day before|week before|floor below) {NAME}", s):
            a, b = self.the(*m.groups())
            return lambda w: w[a] + 1 == w[b]

    def show(self, w):
        return "; ".join(f"{d[0].upper() + d[1:]}: " + ", ".join(n for n in self.names if w[n] == i) for i, d in enumerate(self.slots))


class Featured(Ordered):
    """An arrangement is {name: place, (name, "trait"): value}."""

    def read_setup(self, setup):
        super().read_setup(setup)
        m = re.search(r"Of the (\w+) \w+, exactly (\w+) (.+) and the other (\w+) (.+)\.$", setup)
        first, second = m[3].split(), m[5].split()
        [(v, u)] = [(a, b) for a, b in zip(first, second) if a != b]
        self.counts = {v: WORDS[m[2]], u: WORDS[m[4]]}
        assert sum(self.counts.values()) == len(self.names) == WORDS[m[1]] and len(first) == len(second)

    def arrangements(self):
        for w in super().arrangements():
            for traits in product(self.counts, repeat=len(self.names)):
                if all(traits.count(v) == k for v, k in self.counts.items()):
                    yield {**w, **{(n, "trait"): t for n, t in zip(self.names, traits)}}

    def value(self, phrase):
        found = {v for w in phrase.split() if len(w) > 2 for v in self.counts if v == w or v == w + "s" or v == w + "es"}
        assert len(found) == 1, phrase
        return found.pop()

    def at(self, w, place):
        return next(w[n, "trait"] for n in self.names if w[n] == place)

    def simple(self, s):
        rank = rf"({'|'.join(RANKS)}|last)"
        if m := re.fullmatch(rf"The (\w+) (?:who|that) [a-z ]+? {rank} and the \1 (?:who|that) [a-z ]+? {rank} .*the same .+", s):
            p, r = self.rank(m[2]), self.rank(m[3])
            return lambda w: self.at(w, p) == self.at(w, r)
        if m := re.fullmatch(rf"The \w+ (?:who|that) [a-z ]+? {rank} (.+)", s):
            p, v = self.rank(m[1]), self.value(m[2])
            return lambda w: self.at(w, p) == v
        if m := re.fullmatch(r"No (.+?) (?:is [a-z]+|[a-z]+) immediately before another \1", s):
            v, n = self.value(m[1]), len(self.names)
            return lambda w: not any(self.at(w, p) == v == self.at(w, p + 1) for p in range(1, n))
        if m := re.fullmatch(rf"{NAME} and {NAME} .*(same|different).*", s):
            a, b = self.the(m[1], m[2])
            return lambda w: (w[a, "trait"] == w[b, "trait"]) == (m[3] == "same")
        if found := super().simple(s):
            return found
        if " and " not in s and (m := re.fullmatch(rf"{NAME} (.+)", s)):
            a, v = self.the(m[1])[0], self.value(m[2])
            return lambda w: w[a, "trait"] == v

    def show(self, w):
        short = {v: next((s for s in ("waltz", "march") if v.startswith(s)), v) for v in self.counts}
        return ", ".join(f"{n} ({short[w[n, 'trait']]})" for n in sorted(self.names, key=w.get))


# ------------------------------------------------------------------ the question
def parse(q):
    lines = [text(b["runs"]) for b in q["stem"]]
    assert lines[1] == "The following conditions apply:"
    conditions = [re.fullmatch(r"\((\d)\) (.+)\.", line) for line in lines[2:-1]]
    assert [int(m[1]) for m in conditions] == list(range(1, len(conditions) + 1))
    return Reader(lines[0]), [m[2] for m in conditions], lines[-1]


def judge(world, left, question, options):
    """For each option, whether it answers the question, worked out from the arrangements that are left."""
    extra = ""
    if m := re.fullmatch(r"If (.+), which one of the following (must|could) be true\?", question):
        extra = world.meaning(m[1])
        left = [w for w in left if extra(w)]
        question = f"Which one of the following {m[2]} be true?"
        assert left
    if m := re.fullmatch(r"Which one of the following (must|could|cannot) be true\?", question):
        truths = [[world.meaning(o.removesuffix("."))(w) for w in left] for o in options]
        return [{"must": all, "could": any, "cannot": lambda t: not any(t)}[m[1]](t) for t in truths], left
    if question.startswith("Which one of the following could be the "):
        shown = {world.show(w) for w in left}
        every = {world.show(w) for w in world.worlds}
        assert all(o in every for o in options)
        if m := re.search(r"clockwise from (\w+)\?", question):
            assert all(o.startswith(m[1]) for o in options)
        return [o in shown for o in options], left
    if question.startswith("Which one of the following, if added as an extra condition, would leave only one possible"):
        counts = [sum(map(world.meaning(o.removesuffix(".")), left)) for o in options]
        assert min(counts) >= 1
        return [c == 1 for c in counts], left
    if m := re.search(r"complete and accurate list of (.+)\?", question):
        true = able(world, left, m[1])
        return [names_in(o.removesuffix(" only")) == true for o in options], left
    if re.match(r"How many different \w+ are possible\?", question):
        if isinstance(world, Featured):  # "orders" must give the same number with or without the features
            assert len({tuple(sorted(world.names, key=w.get)) for w in left}) == len(left)
        return [int(o) == len(left) for o in options], left
    if m := re.fullmatch(r"Taken one at a time, how many of the (other )?(\w+) ([a-z]+) could (.+)\?", question):
        rows = able(world, left, f"the {m[3]} any one of whom could {m[4]}")
        assert WORDS[m[2]] == len(world.names) - bool(m[1])
        return [int(o) == len(rows) for o in options], left
    if m := re.fullmatch(r"In how many different positions could (\w+) (.+)\?", question):
        return [int(o) == len({w[m[1]] for w in left}) for o in options], left
    if m := re.fullmatch(r"What is the (earliest|latest) position in which (\w+) could .+\?", question):
        best = (min if m[1] == "earliest" else max)(w[m[2]] for w in left)
        return [world.rank(o) == best for o in options], left
    if m := re.fullmatch(r"What is the (lowest|highest) position number that (\w+) could have\?", question):
        best = (min if m[1] == "lowest" else max)(w[m[2]] for w in left)
        return [int(o) == best for o in options], left
    m = re.fullmatch(r"What is the (greatest|smallest) number of [a-z]+ that (.+)\?", question)
    assert m, f"unknown question: {question}"
    if pair := re.search(rf"^could .* between {NAME} and {NAME}$", m[2]):
        values = [abs(w[pair[1]] - w[pair[2]]) - 1 for w in left]
    elif m[2] == "can be chosen":
        values = [len(w) for w in left]
    else:
        group = next(g for g in world.groups if m[2].endswith(f" the {g}"))
        values = [list(w.values()).count(group) for w in left]
    best = (max if m[1] == "greatest" else min)(values)
    return [int(o) == best for o in options], left


def able(world, left, what):
    """The complete list that a phrase such as "the people any one of whom could speak third" stands for, in the printed order."""
    if m := re.fullmatch(r"the positions in which (\w+) could .+", what):
        places = sorted({w[m[1]] for w in left})
        return ["last" if p == len(world.names) else RANKS[p - 1] for p in places]
    if m := re.fullmatch(r"the positions that (\w+) could be in", what):
        return [str(p) for p in sorted({w[m[1]] for w in left})]
    tail = re.fullmatch(r"the [a-z]+ any one of (?:whom|which) could (.+)", what)[1]
    return [n for n in world.names if not tail.endswith(f" {n}") and any(map(world.meaning(f"{n} {tail}"), left))]


# ------------------------------------------------------------------ tests
@pytest.fixture(scope="module")
def questions():
    core, found = engine.core, []
    for t in FORM.templates:
        rng, made = random.Random(f"{SEED} {t.id}"), 0
        while made < PER_TEMPLATE:
            place = rng.randrange(5)
            item = t.build(rng, place)
            if item:
                q = core._finish(FORM, "test", t, item, place if item.position is None else item.position, rng)
                assert q, t.id
                found.append(q)
                made += 1
    return found


@pytest.fixture(scope="module")
def solved(questions):
    """(question, world, meanings of the conditions, arrangements left, those left with any extra condition)"""
    rows = []
    for q in questions:
        world, conditions, question = parse(q)
        meanings = [world.meaning(c) for c in conditions]
        left = [w for w in world.worlds if all(c(w) for c in meanings)]
        verdicts, narrowed = judge(world, left, question, [text(o["runs"]) for o in q["options"]])
        rows.append((q, world, meanings, left, narrowed, verdicts))
    return rows


def test_a_second_solver_finds_the_same_answer(solved):
    for q, *_, verdicts in solved:
        assert verdicts.count(True) == 1 and "ABCDE"[verdicts.index(True)] == q["key"], (q["template"], q["stem"], verdicts, q["key"])


def test_every_condition_is_needed_and_none_is_enough(solved):
    for q, world, meanings, left, *_ in solved:
        assert 3 <= len(meanings) <= 5 and len(left) >= 2
        for i, c in enumerate(meanings):
            assert sum(all(m(w) for j, m in enumerate(meanings) if j != i) for w in world.worlds) > len(left), q["stem"]
            assert sum(map(c, world.worlds)) > len(left), q["stem"]


def test_arrangements_in_the_reasons_are_real(solved):
    """Every arrangement quoted as meeting the conditions does so, and shows what it is meant to show."""
    checked = 0
    for q, world, meanings, left, narrowed, _ in solved:
        shown = {world.show(w): w for w in narrowed}
        options = {o["label"]: text(o["runs"]) for o in q["options"]}
        question = text(q["stem"][-1]["runs"])
        for label, why in q["wrong_reasons"].items():
            if m := re.search(r"meets every condition(?: and [a-z0-9 ]+)?: (.+?)\.(?: Here|$)", why):
                w = shown[m[1]]
                checked += 1
                if re.search(r"(must|cannot) be true\?$", question):
                    assert world.meaning(options[label].removesuffix("."))(w) == ("cannot" in question), why
            elif m := re.search(r"for example: (.+) / (.+)\.$", why):
                assert m[1] != m[2] and all(world.meaning(options[label].removesuffix("."))(shown[x]) for x in m.groups()), why
                checked += 1
            elif m := re.match(r"Breaks condition (\d): ", why):
                w = next(w for w in world.worlds if world.show(w) == options[label])
                assert [c(w) for c in meanings] == [i + 1 != int(m[1]) for i in range(len(meanings))], why
                checked += 1
        if m := re.search(r"meets? every condition(?: is| are)?: (.+?)\.(?: |$)", q["explanation"]):
            listed = m[1].split(" / ")
            assert all(x in shown for x in listed), q["explanation"]
            if "The other four" not in q["explanation"]:
                assert len(listed) == len(set(listed)) == len(narrowed), q["explanation"]
    assert checked > len(solved)


def test_steps_of_the_deductions_hold(solved):
    """Each "condition 2 means that ..." follows from the conditions named so far and what was assumed."""
    steps = 0
    for q, world, meanings, *_ in solved:
        question = text(q["stem"][-1]["runs"])
        premise = re.match(r"If (.+), which", question)
        told = [(q["explanation"], None)]
        if re.search(r"could be true\?$", question):
            told += [(why, text(o["runs"]).removesuffix(".")) for o in q["options"] if (why := q["wrong_reasons"].get(o["label"]))]
        for story, option in told:
            now = world.worlds
            if premise:
                now = [w for w in now if world.meaning(premise[1])(w)]
            for sentence in re.split(r"(?<=\.) ", story):
                sentence = sentence.removesuffix(".")
                if m := re.fullmatch(r"Suppose that (.+)", sentence):
                    now = [w for w in now if world.meaning(m[1])(w)]
                elif sentence == "Suppose this is so":
                    now = [w for w in now if world.meaning(option)(w)]
                elif m := re.fullmatch(r"(?:Then c|C|With c)onditions? ([\d, and]+?) (?:together mean|means?|as well, it follows) that (.+)",
                                       sentence):
                    used = [int(d) - 1 for d in re.findall(r"\d", m[1])]
                    now = [w for w in now if all(meanings[i](w) for i in used)]
                    assert now
                    for claim in claims(world, m[2]):
                        assert all(map(claim, now)), (sentence, q["stem"])
                        steps += 1
                elif m := re.fullmatch(r"That conflicts with condition (\d)", sentence):
                    assert not any(map(meanings[int(m[1]) - 1], now)), (sentence, q["stem"])
                    steps += 1
                elif m := re.fullmatch(r"Conditions ([\d, and]+) cannot then (?:both|all) be met", sentence):
                    used = [int(d) - 1 for d in re.findall(r"\d", m[1])]
                    assert not any(all(meanings[i](w) for i in used) for w in now), (sentence, q["stem"])
                    steps += 1
                elif m := re.fullmatch(r"(?:(.+): this|This) conflicts with condition (\d)", sentence):
                    if option or m[1]:
                        claim = world.meaning(m[1] or option)
                        assert not any(claim(w) and meanings[int(m[2]) - 1](w) for w in now), (sentence, q["stem"])
    assert steps > 500


def claims(world, piece):
    """One or two statements joined by "and"."""
    for cut in [None, *re.finditer(" and ", piece)]:
        try:
            if cut is None:
                return [world.meaning(piece)]
            return [world.meaning(piece[: cut.start()]), world.meaning(piece[cut.end():])]
        except (AssertionError, KeyError):
            continue
    raise AssertionError(f"cannot read: {piece}")


def test_the_answer_is_not_given_away_by_its_wording(solved):
    """Within one question type, "not" and "different" are about as common in the answer as in the other options."""
    for ask in ("must", "could", "cannot"):
        right, wrong = [], []
        for q, *_ in solved:
            if text(q["stem"][-1]["runs"]).endswith(f"{ask} be true?"):
                for o in q["options"]:
                    (right if o["label"] == q["key"] else wrong).append(bool(re.search(r"\b(not|different|out)\b", text(o["runs"]))))
        assert abs(sum(right) / len(right) - sum(wrong) / len(wrong)) < 0.25, ask


def test_topics_and_levels():
    rows = Counter((t.topic, t.difficulty) for t in FORM.templates)
    topics = {topic for topic, _ in rows}
    assert len(topics) == 7 and all(rows[topic, level] >= 2 for topic in topics for level in ("Easy", "Medium", "Hard"))


def test_the_same_seed_gives_the_same_puzzles_in_a_new_process():
    code = ("import reasoning_engine as e; print([q['id'] for q in e.generate({'Easy': 7, 'Medium': 7, 'Hard': 7}, format='logic-puzzles', seed=4)])")
    source = str(Path(engine.__file__).parents[1])
    runs = {subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, check=True,
                           env={**os.environ, "PYTHONPATH": source, "PYTHONHASHSEED": seed}).stdout for seed in ("1", "2")}
    assert len(runs) == 1
