"""The kinds of puzzle: what an arrangement is, what can be said about it, and how that is put into words."""
from __future__ import annotations

from itertools import combinations, permutations, product

from . import _puzzle_words as W
from ._puzzle_engine import NUMBERS, Game, cap, join

ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh"]


def pairs(n: int) -> list:
    return list(combinations(range(n), 2))


def both_ways(n: int) -> list:
    return list(permutations(range(n), 2))


class Named(Game):
    """Shared by all games in which every statement starts with the people or things themselves."""

    once = ("at", "in", "out", "either", "if", "xor", "end")

    def about(self, fact) -> list:
        return list(fact[1:1 + self.width.get(fact[0], 2)])

    def two(self, rng) -> tuple:
        return tuple(rng.sample(range(self.n), 2))

    @property
    def number(self) -> dict:
        return {"N": cap(NUMBERS[self.n]), "n": NUMBERS[self.n], "names": join(self.names)}

    def opening(self) -> str:
        return f"{self.theme['setup'].format(**self.number)}: {join(self.names)}."

    def whom(self, tail: str) -> str:
        """For a list of all who could take a place, each looked at alone: several may not fit there together."""
        return f"the {self.theme['units']} any one of {'whom' if self.theme['who'] == 'who' else 'which'} could {tail}"

    def which(self, tail: str, others: bool = False) -> str:
        number = f"other {NUMBERS[self.n - 1]}" if others else NUMBERS[self.n]
        return f"Taken one at a time, how many of the {number} {self.theme['units']} could {tail}?"

    def scales(self) -> list:
        return []


# ------------------------------------------------------------------ one after another, or side by side
class Order(Named):
    """n people or things in n places; an arrangement gives the place of each."""

    themes = W.ORDER
    width = {"at": 1, "not": 1, "either": 1, "between": 3}
    kinds = {
        "Easy": ["at", "next", "before", "before", "apart", "either", "not"],
        "Medium": ["next", "before", "before", "beside", "apart", "either", "gap", "between", "not"],
        "Hard": ["before", "beside", "apart", "either", "gap", "between", "if", "xor", "gap"],
    }
    simple = ("at", "before")
    premises = ("at", "next")
    claim_kinds = ("at", "not", "before", "next", "apart")

    @staticmethod
    def arrangements(n):
        return permutations(range(n))

    @staticmethod
    def holds(s, f):
        kind, a, b = f[0], f[1], f[2]
        if kind == "at":
            return s[a] == b
        if kind == "not":
            return s[a] != b
        if kind == "before":
            return s[a] < s[b]
        if kind == "next":
            return s[b] - s[a] == 1
        if kind == "beside":
            return abs(s[a] - s[b]) == 1
        if kind == "apart":
            return abs(s[a] - s[b]) != 1
        if kind == "either":
            return s[a] in (b, f[3])
        if kind == "gap":
            return abs(s[a] - s[b]) - 1 == f[3]
        if kind == "between":
            return s[b] < s[a] < s[f[3]]
        raise ValueError(kind)

    def rule(self, rng, kind):
        n = self.n
        if kind in ("at", "not"):
            return kind, rng.randrange(n), rng.randrange(n)
        if kind == "either":
            return (kind, rng.randrange(n), *(rng.choice([(0, n - 1), *pairs(n)])))
        if kind == "gap":
            return (kind, *sorted(self.two(rng)), rng.choice([1, 2]))
        if kind == "between":
            return (kind, *rng.sample(range(n), 3))
        a, b = self.two(rng)
        return (kind, a, b) if kind in ("before", "next") else (kind, min(a, b), max(a, b))

    def claims(self):
        n = self.n
        places = [(k, a, p) for k in ("at", "not") for a in range(n) for p in range(n)]
        return places + [(k, a, b) for k in ("before", "next") for a, b in both_ways(n)] + [("apart", a, b) for a, b in pairs(n)]

    def steps(self):
        return [("either", a, p, q) for a in range(self.n) for p, q in pairs(self.n)]

    def rank(self, p: int) -> str:
        return "last" if p == self.n - 1 else ORDINALS[p]

    def setup(self):
        return [self.opening()]

    def say(self, f):
        kind, a, v = f[0], self.names[f[1]], self.theme["verb"]
        if kind == "at":
            return f"{a} {v['is']} {self.rank(f[2])}"
        if kind == "not":
            return f"{a} {v['not']} {self.rank(f[2])}"
        if kind == "either":
            return f"{a} {v['is']} either {self.rank(f[2])} or {self.rank(f[3])}"
        b = self.names[f[2]]
        if kind == "before":
            return f"{a} {v['is']} at some time before {b}"
        if kind == "next":
            return f"{a} {v['is']} immediately before {b}"
        if kind == "beside":
            return f"{a} {v['is']} immediately before or immediately after {b}"
        if kind == "apart":
            return f"{a} {v['not']} immediately before or immediately after {b}"
        if kind == "between":
            return f"{a} {v['is']} at some time after {b} and at some time before {self.names[f[3]]}"
        one = f[3] == 1
        return f"Exactly {NUMBERS[f[3]]} {self.theme['unit' if one else 'units']} {v['is' if one else 'are']} between {a} and {b}"

    def place(self, s, who):
        return self.say(("at", who, s[who]))

    def show(self, s):
        return ", ".join(self.names[a] for a in sorted(range(self.n), key=s.__getitem__))

    def pools(self):
        be, n = self.theme["verb"]["be"], self.n
        found = [(self.whom(f"{be} {self.rank(p)}"), self.which(f"{be} {self.rank(p)}"), [(self.names[a], ("at", a, p)) for a in range(n)])
                 for p in range(n)]
        return found + [(f"the positions in which {self.names[a]} could {be}", f"In how many different positions could {self.names[a]} {be}?",
                         [(self.rank(p), ("at", a, p)) for p in range(n)]) for a in range(n)]

    def scales(self):
        """Questions about the first or last, or the most or fewest: (question, [(label, set)], whether the largest is wanted)."""
        be, are, n = self.theme["verb"]["be"], self.theme["verb"]["are"], self.n
        found = []
        for a in range(n):
            values = [(self.rank(p), self.mask(("at", a, p))) for p in range(n)]
            found += [(f"What is the {word} position in which {self.names[a]} could {be}?", values, word == "latest")
                      for word in ("earliest", "latest")]
        return found + self.gaps(f"could {be}")

    def gaps(self, verb: str) -> list:
        found = []
        for a, b in pairs(self.n):
            values = [(str(g), self.mask(("gap", a, b, g))) for g in range(self.n - 1)]
            found += [(f"What is the {word} number of {self.theme['units']} that {verb} between {self.names[a]} and {self.names[b]}?", values,
                       word == "greatest")
                      for word in ("greatest", "smallest")]
        return found


class Line(Order):
    """The same logic as Order, side by side."""

    noun, nouns = "arrangement", "arrangements"
    pick = "Which one of the following could be the {noun}, from left to right?"
    themes = W.LINE
    kinds = {**Order.kinds, "Easy": ["at", "next", "before", "apart", "end", "beside", "not"]}

    def rule(self, rng, kind):
        return ("either", rng.randrange(self.n), 0, self.n - 1) if kind == "end" else super().rule(rng, kind)

    def setup(self):
        return [self.opening(), f"The positions are numbered 1 to {self.n} from left to right, {self.theme['seen']}."]

    def rank(self, p):
        return f"position {p + 1}"

    def say(self, f):
        kind, a = f[0], self.names[f[1]]
        if kind == "at":
            return f"{a} is in {self.rank(f[2])}"
        if kind == "not":
            return f"{a} is not in {self.rank(f[2])}"
        if kind == "either":
            return f"{a} is at one end of the line" if f[2:] == (0, self.n - 1) else f"{a} is in either {self.rank(f[2])} or {self.rank(f[3])}"
        b = self.names[f[2]]
        if kind == "between":
            return f"{a} is somewhere to the right of {b} and somewhere to the left of {self.names[f[3]]}"
        if kind == "gap":
            some = f"one {self.theme['unit']} is" if f[3] == 1 else f"{NUMBERS[f[3]]} {self.theme['units']} are"
            return f"Exactly {some} between {a} and {b}"
        return f"{a} is " + {"before": "somewhere to the left of", "next": "immediately to the left of", "beside": "next to",
                             "apart": "not next to"}[kind] + f" {b}"

    def pools(self):
        n = self.n
        found = [(self.whom(f"be in {self.rank(p)}"), self.which(f"be in {self.rank(p)}"), [(self.names[a], ("at", a, p)) for a in range(n)])
                 for p in range(n)]
        return found + [(f"the positions that {self.names[a]} could be in", f"In how many different positions could {self.names[a]} be?",
                         [(str(p + 1), ("at", a, p)) for p in range(n)]) for a in range(n)]

    def scales(self):
        found = []
        for a in range(self.n):
            values = [(str(p + 1), self.mask(("at", a, p))) for p in range(self.n)]
            found += [(f"What is the {word} position number that {self.names[a]} could have?", values, word == "highest")
                      for word in ("lowest", "highest")]
        return found + self.gaps("could be")


class Round(Named):
    """Six in a circle. Only the places relative to the first name count, so that turning the circle changes nothing."""

    noun, nouns = "arrangement", "arrangements"
    pick = "Which one of the following could be the {noun}, going clockwise from {first}?"
    note = " (Turning the whole circle does not give a different arrangement.)"
    themes = W.ROUND
    width = {"one": 3, "amid": 3}
    kinds = {
        "Easy": ["beside", "facing", "clock", "apart", "amid"],
        "Medium": ["beside", "facing", "clock", "apart", "unfacing", "one"],
        "Hard": ["one", "apart", "unfacing", "beside", "if", "xor", "one"],
    }
    simple = ("beside", "facing", "clock")
    premises = ("facing", "beside", "clock")

    @staticmethod
    def arrangements(n):
        return ((0, *rest) for rest in permutations(range(1, n)))

    @staticmethod
    def holds(s, f):
        kind, a, b, n = f[0], s[f[1]], s[f[2]], len(s)
        near = (a - b) % n in (1, n - 1)
        if kind == "beside":
            return near
        if kind == "apart":
            return not near
        if kind == "facing":
            return (a - b) % n == n // 2
        if kind == "unfacing":
            return (a - b) % n != n // 2
        if kind == "clock":
            return (a - b) % n == 1
        other = (a - s[f[3]]) % n in (1, n - 1)
        if kind == "one":
            return near != other
        if kind == "amid":
            return near and other
        raise ValueError(kind)

    def rule(self, rng, kind):
        if kind in ("one", "amid"):
            a, b, c = rng.sample(range(self.n), 3)
            return kind, a, min(b, c), max(b, c)
        a, b = self.two(rng)
        return (kind, a, b) if kind == "clock" else (kind, min(a, b), max(a, b))

    def claims(self):
        return ([(k, a, b) for k in ("beside", "facing", "apart", "unfacing") for a, b in pairs(self.n)]
                + [("clock", a, b) for a, b in both_ways(self.n)])

    def setup(self):
        half = NUMBERS[self.n // 2]
        return [self.opening(), f"The {NUMBERS[self.n]} places are evenly spaced, so each place is directly opposite the place {half} further round. "
                                "Clockwise means clockwise as seen from above."]

    def say(self, f):
        kind, a, b, v = f[0], self.names[f[1]], self.names[f[2]], self.theme["verb"]
        if kind == "clock":
            return f"{a} {v['is']} in the next place clockwise from {b}"
        if kind == "one":
            return f"{a} {v['is']} next to either {b} or {self.names[f[3]]}, but not next to both"
        if kind == "amid":
            return f"{a} {v['is']} next to both {b} and {self.names[f[3]]}"
        return f"{a} {v['is' if kind in ('beside', 'facing') else 'not']} {'next to' if kind in ('beside', 'apart') else 'directly opposite'} {b}"

    def place(self, s, who):
        n, at = self.n, {p: self.names[a] for a, p in enumerate(s)}
        return f"{self.names[who]} is between {at[(s[who] - 1) % n]} and {at[(s[who] + 1) % n]} and opposite {at[(s[who] + n // 2) % n]}"

    def parts(self, fact):
        return [("beside", *sorted((fact[1], b))) for b in fact[2:4]] if fact[0] == "one" else super().parts(fact)

    def where(self, s, fact):
        return self.place(s, self.subjects(fact)[0]) if fact[0] not in ("if", "xor") else join(self.place(s, w) for w in (fact[1][1], fact[2][1]))

    def show(self, s):
        return ", ".join(self.names[a] for a in sorted(range(self.n), key=s.__getitem__))

    def pools(self):
        be, found = self.theme["verb"]["be"], []
        for a in range(self.n):
            for kind, words in (("facing", "directly opposite"), ("beside", "next to")):
                tail = f"{be} {words} {self.names[a]}"
                found.append((self.whom(tail), self.which(tail, others=True),
                              [(self.names[b], (kind, min(a, b), max(a, b))) for b in range(self.n) if b != a]))
        return found


class Rows(Named):
    """Six in two rows of three. Places 0 to 2 are the upper or back row, 3 to 5 the lower or front row."""

    noun, nouns = "arrangement", "arrangements"
    pick = "Which one of the following could be the {noun}, with each row given from left to right?"
    themes = W.ROWS
    width = {"row": 1, "column": 1, "uncolumn": 1}
    once = ("row", "column", "if", "xor")
    kinds = {
        "Easy": ["row", "column", "over", "left", "rows", "unrows"],
        "Medium": ["over", "left", "rows", "unrows", "columns", "uncolumn", "uncolumns", "row"],
        "Hard": ["rows", "unrows", "uncolumn", "uncolumns", "left", "columns", "if", "xor"],
    }
    simple = ("row", "column", "over")
    premises = ("over", "column", "left")
    sides = ("left", "middle", "right")

    @staticmethod
    def arrangements(_):
        return permutations(range(6))

    @staticmethod
    def holds(s, f):
        kind, a, b = f[0], s[f[1]], f[2]
        if kind == "row":
            return a // 3 == b
        if kind == "column":
            return a % 3 == b
        if kind == "uncolumn":
            return a % 3 != b
        b = s[b]
        if kind == "over":
            return b - a == 3
        if kind == "left":
            return b - a == 1 and a // 3 == b // 3
        if kind == "rows":
            return a // 3 == b // 3
        if kind == "unrows":
            return a // 3 != b // 3
        if kind == "columns":
            return a % 3 == b % 3
        if kind == "uncolumns":
            return a % 3 != b % 3
        raise ValueError(kind)

    def rule(self, rng, kind):
        if kind in self.width:
            return kind, rng.randrange(6), rng.randrange(2 if kind == "row" else 3)
        a, b = self.two(rng)
        return (kind, a, b) if kind in ("over", "left") else (kind, min(a, b), max(a, b))

    def claims(self):
        return ([("row", a, r) for a in range(6) for r in range(2)] + [(k, a, c) for k in ("column", "uncolumn") for a in range(6) for c in range(3)]
                + [(k, a, b) for k in ("over", "left") for a, b in both_ways(6)] + [(k, a, b) for k in ("rows", "unrows", "columns", "uncolumns")
                                                                                    for a, b in pairs(6)])

    def setup(self):
        r = self.theme["rows"]
        return [self.opening(), f"The rows are called the {r[0]} row and the {r[1]} row, and the places also form a left, a middle and "
                                f"a right column, {self.theme['seen']}. "
                                f"In each column, the place in the {r[0]} row is {self.theme['over']} the place in the {r[1]} row."]

    def say(self, f):
        kind, a = f[0], self.names[f[1]]
        if kind == "row":
            return f"{a} is in the {self.theme['rows'][f[2]]} row"
        if kind in ("column", "uncolumn"):
            return f"{a} is {'not ' * (kind == 'uncolumn')}in the {self.sides[f[2]]} column"
        b = self.names[f[2]]
        if kind == "over":
            return f"{a} is {self.theme['over']} {b}"
        if kind == "left":
            return f"{a} is in the same row as {b} and immediately to the left of {b}"
        if kind == "rows":
            return f"{a} is in the same row as {b}"
        if kind == "unrows":
            return f"{a} is not in the same row as {b}"
        if kind == "columns":
            return f"{a} is in the same column as {b}"
        return f"{a} is not in the same column as {b}"

    def place(self, s, who):
        return f"{self.names[who]} is in the {self.theme['rows'][s[who] // 3]} row, {self.sides[s[who] % 3]} column"

    def show(self, s):
        at = {p: self.names[a] for a, p in enumerate(s)}
        r = self.theme["rows"]
        return f"{r[0]} row: {', '.join(at[p] for p in range(3))}; {r[1]} row: {', '.join(at[p] for p in range(3, 6))}"

    def pools(self):
        over, found = self.theme["over"], []
        for c in range(3):
            tail = f"be in the {self.sides[c]} column"
            found.append((self.whom(tail), self.which(tail), [(self.names[a], ("column", a, c)) for a in range(6)]))
        for a in range(6):
            tail = f"be {over} {self.names[a]}"
            found.append((self.whom(tail), self.which(tail, others=True),
                          [(self.names[b], ("over", b, a)) for b in range(6) if b != a]))
        return found


# ------------------------------------------------------------------ choosing some
class Select(Named):
    """Some of n are chosen; an arrangement is a row of 0 and 1. The shape is (n, fewest, most)."""

    noun, nouns = "selection", "selections"
    strong = 0.6
    themes = W.SELECT
    width = {"in": 1, "out": 1, "two": 4, "some": 3}
    kinds = {
        "Easy": ["then", "never", "one", "in", "out", "together"],
        "Medium": ["then", "never", "one", "any", "nor", "together", "then"],
        "Hard": ["then", "never", "any", "nor", "two", "some", "then", "if"],
    }
    simple = ("both", "in", "neither")
    premises = ("in", "out")

    @staticmethod
    def arrangements(shape):
        n, low, high = shape
        return (s for s in product((1, 0), repeat=n) if low <= sum(s) <= high)

    @staticmethod
    def holds(s, f):
        kind, a = f[0], s[f[1]]
        if kind == "in":
            return a == 1
        if kind == "out":
            return a == 0
        if kind == "two":
            return sum(s[i] for i in f[1:5]) == 2
        if kind == "some":
            return sum(s[i] for i in f[1:4]) >= 2
        b = s[f[2]]
        if kind == "then":
            return not a or b == 1
        if kind == "nor":
            return a == 1 or b == 0
        if kind == "never":
            return a + b < 2
        if kind == "any":
            return a + b > 0
        if kind == "one":
            return a + b == 1
        if kind == "together":
            return a == b
        if kind == "both":
            return a + b == 2
        if kind == "neither":
            return a + b == 0
        raise ValueError(kind)

    def tangled(self, a, b):
        return bool(set(a) & set(b))

    def parts(self, fact):
        return [("in", a) for a in fact[1:3]] if fact[0] in ("then", "nor", "any", "one", "together", "never") else super().parts(fact)

    def rule(self, rng, kind):
        if kind in self.width:
            return (kind, *sorted(rng.sample(range(self.n), self.width[kind])))
        a, b = self.two(rng)
        return (kind, a, b) if kind in ("then", "nor") else (kind, min(a, b), max(a, b))

    def claims(self):
        return [(k, a) for k in ("in", "out") for a in range(self.n)] + [(k, a, b) for k in ("both", "neither", "one") for a, b in pairs(self.n)]

    def setup(self):
        n, low, high = self.shape
        t = self.theme
        if low == high:
            return [f"Exactly {NUMBERS[low]} of {NUMBERS[n]} {t['of']} are chosen {t['aim']}. The {NUMBERS[n]} are {join(self.names)}."]
        return [f"One or more of {NUMBERS[n]} {t['of']} are chosen {t['aim']}. The {NUMBERS[n]} are {join(self.names)}. "
                f"Any number of them may be chosen, as long as the conditions are met."]

    def say(self, f):
        kind, names = f[0], [self.names[i] for i in f[1:]]
        a, b = names[0], names[-1]
        return {
            "in": f"{a} is chosen",
            "out": f"{a} is not chosen",
            "then": f"If {a} is chosen, then {b} is also chosen",
            "nor": f"If {a} is not chosen, then {b} is not chosen either",
            "never": f"{a} and {b} are not both chosen",
            "any": f"At least one of {a} and {b} is chosen, and possibly both",
            "one": f"Exactly one of {a} and {b} is chosen",
            "together": f"{a} and {b} are either both chosen or both left out",
            "both": f"{a} and {b} are both chosen",
            "neither": f"{a} and {b} are both left out",
            "two": f"Exactly two of {join(names)} are chosen",
            "some": f"At least two of {join(names)} are chosen",
        }[kind]

    def place(self, s, who):
        return self.say(("in" if s[who] else "out", who))

    def show(self, s):
        return ", ".join(name for name, x in zip(self.names, s) if x)

    def pools(self):
        return [(self.whom(f"be chosen together with {self.names[a]}"), self.which(f"be chosen together with {self.names[a]}", others=True),
                 [(self.names[b], ("both", min(a, b), max(a, b))) for b in range(self.n) if b != a]) for a in range(self.n)]

    def scales(self):
        n, low, high = self.shape
        if low == high:
            return []
        values = [(str(k), self.count(k)) for k in range(1, n + 1)]
        return [(f"What is the {word} number of {self.theme['units']} that can be chosen?", values, word == "greatest")
                for word in ("greatest", "smallest")]

    def count(self, k: int) -> int:
        return sum(1 << i for i, s in enumerate(self.space) if sum(s) == k)


# ------------------------------------------------------------------ dividing everyone into groups
class Divide(Named):
    """Everyone goes into one group. The shape is (n, sizes), or (n, None) when each group just has at least one."""

    noun, nouns = "arrangement", "arrangements"
    themes = W.GROUP
    width = {"at": 1, "out": 1, "size": 0}
    once = ("at", "size", "if", "xor")
    kinds = {
        "Easy": ["at", "same", "apart", "out", "same"],
        "Medium": ["same", "apart", "out", "apart", "either", "at"],
        "Hard": ["same", "apart", "out", "if", "if", "xor", "size"],
    }
    simple = ("at",)
    premises = ("at", "same")

    @staticmethod
    def arrangements(shape):
        n, sizes = shape
        g = len(sizes) if sizes else 3
        return (s for s in product(range(g), repeat=n) if (all(s.count(i) == k for i, k in enumerate(sizes)) if sizes else len(set(s)) == g))

    @staticmethod
    def holds(s, f):
        kind = f[0]
        if kind == "at":
            return s[f[1]] == f[2]
        if kind == "out":
            return s[f[1]] != f[2]
        if kind == "same":
            return s[f[1]] == s[f[2]]
        if kind == "apart":
            return s[f[1]] != s[f[2]]
        if kind == "either":
            return (s[f[1]] == f[3]) != (s[f[2]] == f[3])
        if kind == "size":
            return s.count(f[1]) == f[2]
        raise ValueError(kind)

    def parts(self, fact):
        return [("at", a, fact[3]) for a in fact[1:3]] if fact[0] == "either" else super().parts(fact)

    @property
    def groups(self) -> list:
        return self.theme["groups"][: len(self.shape[1]) if self.shape[1] else 3]

    def about(self, fact):
        return [("size", fact[1])] if fact[0] == "size" else super().about(fact)

    def rule(self, rng, kind):
        g = len(self.groups)
        if kind in ("at", "out"):
            return None if kind == "out" and g == 2 else (kind, rng.randrange(self.n), rng.randrange(g))
        if kind == "size":
            return None if self.shape[1] else (kind, rng.randrange(g), rng.choice([1, 2, 3]))
        a, b = sorted(self.two(rng))
        return (kind, a, b, rng.randrange(g)) if kind == "either" else (kind, a, b)

    def claims(self):
        g = range(len(self.groups))
        return ([("at", a, i) for a in range(self.n) for i in g] + [("out", a, i) for a in range(self.n) for i in g if len(g) > 2]
                + [(k, a, b) for k in ("same", "apart") for a, b in pairs(self.n)])

    def setup(self):
        t, sizes, groups = self.theme, self.shape[1], [f"the {g}" for g in self.groups]
        one, many = t["kind"]
        group = groups[0].split()[-1]
        first = f"{t['setup'].format(k=NUMBERS[len(groups)], **self.number)}: {join(groups)}. The {many} are {join(self.names)}."
        rule = f"Each {one} {t['at'].replace('the {g}', f'exactly one {group}')}"
        if sizes is None:
            return [first, f"{rule}, and each {group} has at least one {one}."]
        if len(set(sizes)) == 1:
            return [first, f"{rule}, and each {group} has exactly {NUMBERS[sizes[0]]} {many}."]
        counts = join(f"{g} has exactly {NUMBERS[k]} {many if k > 1 else one}" for g, k in zip(groups, sizes))
        return [first, f"{rule}. {cap(counts)}."]

    def say(self, f):
        kind, t = f[0], self.theme
        if kind == "size":
            some, at = (t["unit"], t["at"]) if f[2] == 1 else (t["units"], t["at"].replace("is ", "are ", 1))
            return f"Exactly {NUMBERS[f[2]]} {some} {at.format(g=self.groups[f[1]])}"
        a = self.names[f[1]]
        if kind in ("at", "out"):
            return f"{a} {t[kind].format(g=self.groups[f[2]])}"
        b = self.names[f[2]]
        if kind == "either":
            return f"Exactly one of {a} and {b} {t['at'].format(g=self.groups[f[3]])}"
        return f"{a} and {b} {t[kind]}"

    def place(self, s, who):
        return self.say(("size", who[1], s.count(who[1]))) if isinstance(who, tuple) else self.say(("at", who, s[who]))

    def show(self, s):
        return "; ".join(f"{g}: {', '.join(self.names[a] for a in range(self.n) if s[a] == i)}" for i, g in enumerate(self.groups))

    def pools(self):
        found = []
        for i, g in enumerate(self.groups):
            tail = self.theme["be"].format(g=g)
            found.append((self.whom(tail), self.which(tail), [(self.names[a], ("at", a, i)) for a in range(self.n)]))
        for a in range(self.n):
            tail = f"{self.theme['be'].split('{')[0].replace('the ', 'the same ')}{self.groups[0].split()[-1]} as {self.names[a]}"
            found.append((self.whom(tail), self.which(tail, others=True),
                          [(self.names[b], ("same", min(a, b), max(a, b))) for b in range(self.n) if b != a]))
        return found

    def scales(self):
        if self.shape[1]:
            return []
        found = []
        for i, g in enumerate(self.groups):
            values = [(str(k), self.mask(("size", i, k))) for k in range(1, self.n)]
            found += [(f"What is the {word} number of {self.theme['units']} that could {self.theme['be'].format(g=g)}?", values, word == "greatest")
                      for word in ("greatest", "smallest")]
        return found


# ------------------------------------------------------------------ matching people with things
class Match(Named):
    """n people, each with a different value of one or two features. The shape is (n, number of features)."""

    noun, nouns = "matching", "matchings"
    themes = W.MATCH
    strong = 0.5
    width = {"has": 1, "not": 1, "either": 1}
    once = ("has", "either", "if", "xor")
    premises = ("has",)
    simple = ("has",)
    pick = "Which one of the following could be the complete {noun}?"

    @property
    def kinds(self):
        if self.shape[1] == 1:
            return {"Easy": ["has", "not", "either", "of", "not"], "Medium": ["not", "either", "of", "xor", "not"],
                    "Hard": ["not", "of", "xor", "if", "either"]}
        return {"Easy": ["has", "link", "not", "link"], "Medium": ["link", "link", "not", "either", "of", "unlink"],
                "Hard": ["link", "unlink", "not", "of", "xor", "if"]}

    @staticmethod
    def arrangements(shape):
        n, parts = shape
        return product(permutations(range(n)), repeat=parts)

    @staticmethod
    def holds(s, f):
        kind = f[0]
        if kind == "has":
            return s[f[2]][f[1]] == f[3]
        if kind == "not":
            return s[f[2]][f[1]] != f[3]
        if kind == "either":
            return s[f[2]][f[1]] in f[3:5]
        if kind == "of":
            return f[4] in (s[f[3]][f[1]], s[f[3]][f[2]])
        if kind == "link":
            return s[0].index(f[1]) == s[1].index(f[2])
        if kind == "unlink":
            return s[0].index(f[1]) != s[1].index(f[2])
        raise ValueError(kind)

    def __init__(self, theme, shape, names, rng=None):
        super().__init__(theme, shape, names)
        parts = theme["parts"]
        chosen = parts if shape[1] == 2 else [rng.choice(parts)]
        self.features = [{**p, "values": sorted(rng.sample(p["values"], self.n))} for p in chosen]

    def parts(self, f):
        return [("has", a, f[3], f[4]) for a in f[1:3]] if f[0] == "of" else super().parts(f)

    def about(self, f):
        if f[0] in ("has", "not", "either"):
            return [(f[1], f[2])]
        return [("value", f[3], f[4])] if f[0] == "of" else [("value", 0, f[1]), ("value", 1, f[2])]

    def rule(self, rng, kind):
        part = rng.randrange(self.shape[1])
        v, w = self.two(rng)
        if kind in ("has", "not"):
            return kind, rng.randrange(self.n), part, v
        if kind == "either":
            return kind, rng.randrange(self.n), part, min(v, w), max(v, w)
        if kind == "of":
            return kind, min(v, w), max(v, w), part, rng.randrange(self.n)
        return kind, rng.randrange(self.n), rng.randrange(self.n)

    def claims(self):
        n, two = range(self.n), self.shape[1] == 2
        return ([(k, a, p, v) for k in ("has", "not") for a in n for p in range(self.shape[1]) for v in n]
                + [(k, v, w) for k in ("link", "unlink") for v in n for w in n if two]
                + [("of", a, b, 0, v) for a, b in pairs(self.n) for v in n if not two])

    def steps(self):
        return [("either", a, p, v, w) for a in range(self.n) for p in range(self.shape[1]) for v, w in pairs(self.n)]

    def words(self, form: str, part: int, value: int) -> str:
        p = self.features[part]
        return p[form].format(v=p["values"][value])

    def setup(self):
        t = self.theme
        first = f"{t['setup'].format(**self.number)}: {join(self.names)}."
        lines = []
        for p in self.features:
            verb = p["is"].split(" {v}")[0]
            lines.append(f"Each of them has a different {p['noun']}: one {p['is'].format(v=p['values'][0])}, "
                         f"{', '.join('one ' + p['is'].format(v=v) for v in p['values'][1:-1])} and one {p['is'].format(v=p['values'][-1])}."
                         if verb else "")
        return [first, *lines]

    def say(self, f):
        kind = f[0]
        if kind in ("has", "not"):
            return f"{self.names[f[1]]} {self.words('is' if kind == 'has' else 'not', f[2], f[3])}"
        if kind == "either":
            return f"{self.names[f[1]]} either {self.words('is', f[2], f[3])} or {self.words('is', f[2], f[4])}"
        if kind == "of":
            return f"Either {self.names[f[1]]} or {self.names[f[2]]} {self.words('is', f[3], f[4])}"
        second = f"also {self.words('is', 1, f[2])}" if kind == "link" else self.words("not", 1, f[2])
        return f"The person who {self.words('is', 0, f[1])} {second}"

    def place(self, s, who):
        if who[0] == "value":
            return self.say(("has", s[who[1]].index(who[2]), who[1], who[2]))
        return self.say(("has", who[0], who[1], s[who[1]][who[0]]))

    def show(self, s):
        return "; ".join(f"{name}: {' and '.join(self.features[p]['values'][s[p][a]] for p in range(self.shape[1]))}" for a,
                         name in enumerate(self.names))

    def pools(self):
        found = []
        for p, part in enumerate(self.features):
            for v in range(self.n):
                tail = self.words("be", p, v)
                found.append((f"the people any one of whom could {tail}",
                              f"Taken one at a time, how many of the {NUMBERS[self.n]} people could {tail}?",
                              [(self.names[a], ("has", a, p, v)) for a in range(self.n)]))
        return found


# ------------------------------------------------------------------ days, weeks or floors that can be shared
class Schedule(Named):
    """Each of n goes to one of several days, and days can be shared. The shape is (n, days, fewest per day, most per day)."""

    noun, nouns = "schedule", "schedules"
    themes = W.SCHEDULE
    width = {"at": 1, "not": 1, "either": 1, "alone": 1}
    once = ("at", "either", "alone", "if", "xor")
    strong = 0.5
    kinds = {
        "Easy": ["at", "low", "same", "next", "low", "apart"],
        "Medium": ["low", "same", "next", "apart", "not", "either", "low"],
        "Hard": ["low", "next", "apart", "not", "if", "xor", "either", "alone"],
    }
    simple = ("at", "low", "same")
    premises = ("at", "same")

    def __init__(self, theme, shape, names):
        super().__init__(theme, shape, names)
        self.noun, self.nouns = ("schedule", "schedules") if theme["slot"] != "floor" else ("arrangement", "arrangements")

    @staticmethod
    def arrangements(shape):
        n, days, low, high = shape
        return (s for s in product(range(days), repeat=n) if all(low <= s.count(d) <= high for d in range(days)))

    @staticmethod
    def holds(s, f):
        kind, a = f[0], s[f[1]]
        if kind == "at":
            return a == f[2]
        if kind == "not":
            return a != f[2]
        if kind == "either":
            return a in f[2:4]
        if kind == "alone":
            return s.count(a) == 1
        b = s[f[2]]
        if kind == "low":
            return a < b
        if kind == "same":
            return a == b
        if kind == "apart":
            return a != b
        if kind == "next":
            return b - a == 1
        raise ValueError(kind)

    @property
    def slots(self) -> list:
        return self.theme["slots"][: self.shape[1]]

    def rule(self, rng, kind):
        a, d = rng.randrange(self.n), rng.randrange(self.shape[1])
        if kind == "alone":
            return None if self.shape[2] == self.shape[3] else (kind, a)
        if kind in ("at", "not"):
            return kind, a, d
        if kind == "either":
            return (kind, a, *sorted(rng.sample(range(self.shape[1]), 2)))
        a, b = self.two(rng)
        return (kind, a, b) if kind in ("low", "next") else (kind, min(a, b), max(a, b))

    def claims(self):
        days = range(self.shape[1])
        return ([(k, a, d) for k in ("at", "not") for a in range(self.n) for d in days] + [(k, a, b) for k in ("low",) for a, b in both_ways(self.n)]
                + [(k, a, b) for k in ("same", "apart") for a, b in pairs(self.n)])

    def setup(self):
        t, (n, days, low, high) = self.theme, self.shape
        way = "from lowest to highest" if t["slot"] == "floor" else "in that order"
        first = f"{t['setup'].format(**self.number)}: {join(self.names)}."
        many = (f"Exactly {NUMBERS[low]} {t['verb']['are']}" if low == high else
                f"At least {NUMBERS[low]} and at most {NUMBERS[high]} {t['verb']['are']}")
        ties = {"day": "Those on the same day count as neither earlier nor later than each other.",
                "week": "Those in the same week count as neither earlier nor later than each other.",
                "floor": "Those on the same floor count as neither lower nor higher than each other."}[t["slot"]]
        once = f"Each {t['unit']} {t['verb']['is']} {t['at'].format(s='exactly one ' + t['slot'])}."
        return [first, f"The {t['slot']}s used are {join(self.slots)}, {way}. {once} {many} {t['each']}. {ties}"]

    def say(self, f):
        kind, a, t = f[0], self.names[f[1]], self.theme
        v = t["verb"]
        if kind in ("at", "not"):
            return f"{a} {v['is' if kind == 'at' else 'not']} {t['at'].format(s=self.slots[f[2]])}"
        if kind == "either":
            return f"{a} {v['is']} {t['or_'].format(s=self.slots[f[2]], t=self.slots[f[3]])}"
        if kind == "alone":
            return f"No other {t['unit']} {v['is']} {t['same']} {a}"
        b = self.names[f[2]]
        if kind == "apart":
            return f"{a} {v['not']} {t['same']} {b}"
        return f"{a} {v['is']} {t['prev' if kind == 'next' else kind]} {b}"

    def about(self, fact):
        return list(range(self.n)) if fact[0] == "alone" else super().about(fact)

    def where(self, s, fact):
        if fact[0] == "alone":
            return join(self.place(s, a) for a in range(self.n) if s[a] == s[fact[1]])
        return super().where(s, fact)

    def place(self, s, who):
        return self.say(("at", who, s[who]))

    def show(self, s):
        return "; ".join(f"{cap(d)}: {', '.join(self.names[a] for a in range(self.n) if s[a] == i)}" for i, d in enumerate(self.slots))

    def pools(self):
        found = []
        for d, slot in enumerate(self.slots):
            tail = f"{self.theme['verb']['be']} {self.theme['at'].format(s=slot)}"
            found.append((self.whom(tail), self.which(tail), [(self.names[a], ("at", a, d)) for a in range(self.n)]))
        for a in range(self.n):
            tail = f"{self.theme['verb']['be']} {self.theme['same']} {self.names[a]}"
            found.append((self.whom(tail), self.which(tail, others=True),
                          [(self.names[b], ("same", min(a, b), max(a, b))) for b in range(self.n) if b != a]))
        return found


# ------------------------------------------------------------------ order together with a feature
class OrderTrait(Order):
    """An order in which each also has one of two features. An arrangement is (places, features); the shape is (n, how many have the first)."""

    themes = W.ORDER_TRAIT
    width = {**Order.width, "is": 1}
    once = ("at", "is", "either", "if", "xor", "placed")
    kinds = {
        "Easy": ["is", "next", "before", "placed", "at", "alike"],
        "Medium": ["before", "next", "placed", "alike", "unlike", "is", "unmixed", "apart"],
        "Hard": ["before", "gap", "placed", "alike", "unlike", "unmixed", "ends", "if", "beside"],
    }
    simple = ("at", "is", "before")
    premises = ("at", "is", "placed")
    pick = "Which one of the following could be the {noun}, from first to last?"

    @staticmethod
    def arrangements(shape):
        n, k = shape
        traits = [tuple(int(i not in first) for i in range(n)) for first in combinations(range(n), k)]
        return product(permutations(range(n)), traits)

    @staticmethod
    def holds(s, f):
        kind, (order, trait) = f[0], s
        if kind == "is":
            return trait[f[1]] == f[2]
        if kind == "alike":
            return trait[f[1]] == trait[f[2]]
        if kind == "unlike":
            return trait[f[1]] != trait[f[2]]
        if kind == "placed":
            return trait[order.index(f[1])] == f[2]
        if kind == "ends":
            return trait[order.index(0)] == trait[order.index(len(order) - 1)]
        if kind == "unmixed":
            row = [trait[order.index(p)] for p in range(len(order))]
            return not any(x == y == f[1] for x, y in zip(row, row[1:]))
        return Order.holds(order, f)

    def about(self, f):
        if f[0] == "placed":
            return [("place", f[1])]
        if f[0] == "ends":
            return [("place", 0), ("place", self.n - 1)]
        if f[0] == "unmixed":
            return [("all",)]
        return [(a, f[0] in ("is", "alike", "unlike")) for a in super().about(f)]

    def rule(self, rng, kind):
        if kind == "is":
            return kind, rng.randrange(self.n), rng.randrange(2)
        if kind == "placed":
            return kind, rng.randrange(self.n), rng.randrange(2)
        if kind == "ends":
            return kind, 0, 0
        if kind == "unmixed":
            return kind, rng.randrange(2), 0
        return super().rule(rng, kind)

    def claims(self):
        n = self.n
        return ([("at", a, p) for a in range(n) for p in range(n)] + [("before", a, b) for a,
                                                                      b in both_ways(n)] + [("not", a, p) for a in range(n) for p in range(n)]
                + [(k, a, v) for k in ("is", "placed") for a in range(n) for v in range(2)] + [(k, a, b) for k in ("alike", "unlike") for a,
                                                                                               b in pairs(n)])

    def setup(self):
        t, (n, k) = self.theme["trait"], self.shape
        first, second = (t["is"].format(v=v) for v in t["values"])
        return [self.opening(), f"Of the {NUMBERS[n]} {self.theme['kind'][1]}, exactly {NUMBERS[k]} {self.many(first)} "
                                f"and the other {NUMBERS[n - k]} {self.many(second)}."]

    @staticmethod
    def many(text: str) -> str:
        """The plural of a trait: "is from the Lake club" becomes "are from the Lake club"."""
        for one, more in (("is a ", "are "), ("is ", "are "), ("speaks ", "speak "), ("gets a ", "get "), ("wears a ", "wear ")):
            if text.startswith(one):
                rest = text[len(one):]
                if one in ("is a ", "gets a ", "wears a "):
                    rest = {"waltz": "waltzes", "march": "marches", "mild dish": "mild dishes", "spicy dish": "spicy dishes"}.get(rest, rest + "s")
                return more + rest
        raise ValueError(text)

    def the_one(self, p: int) -> str:
        t = self.theme
        return f"{t['unit']} {t['who']} {t['verb']['is']} {self.rank(p)}"

    def say(self, f):
        kind, t = f[0], self.theme["trait"]
        if kind == "is":
            return f"{self.names[f[1]]} {t['is'].format(v=t['values'][f[2]])}"
        if kind in ("alike", "unlike"):
            return f"{self.names[f[1]]} and {self.names[f[2]]} {t['same' if kind == 'alike' else 'apart']}"
        if kind == "placed":
            return f"The {self.the_one(f[1])} {t['is'].format(v=t['values'][f[2]])}"
        if kind == "ends":
            return f"The {self.the_one(0)} and the {self.the_one(self.n - 1)} {t['same']}"
        if kind == "unmixed":
            v = self.theme["verb"]
            is_ = t["is"].format(v=t["values"][f[1]])
            one = is_.removeprefix("is a ") if is_.startswith("is a ") else f"{self.theme['unit']} {self.theme['who']} {is_}"
            return f"No {one} {v['is']} immediately before another {one}"
        return super().say(f)

    def place(self, s, who):
        order, trait = s
        if who[0] == "all":
            t = self.theme["trait"]
            return f"the {t['noun']} from first to last are {join(t['values'][trait[order.index(p)]] for p in range(self.n))}"
        if who[0] == "place":
            return self.say(("placed", who[1], trait[order.index(who[1])])).replace("The ", "the ", 1)
        return self.say(("is", who[0], trait[who[0]]) if who[1] is True else ("at", who[0], order[who[0]]))

    def show(self, s):
        order, trait = s
        return ", ".join(f"{self.names[a]} ({self.theme['trait']['values'][trait[a]]})" for a in sorted(range(self.n), key=order.__getitem__))

    def pools(self):
        t, found = self.theme["trait"], super().pools()
        for v, value in enumerate(t["values"]):
            tail = t["be"].format(v=value)
            found.append((self.whom(tail), self.which(tail), [(self.names[a], ("is", a, v)) for a in range(self.n)]))
        return found
