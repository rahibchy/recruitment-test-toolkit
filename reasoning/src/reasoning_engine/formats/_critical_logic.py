"""Statements about the members of one group, what follows from them, and how to say them in English.

A literal is (property number, True or False). A statement is one of
    ("all", xs, ys)   every member with all of the literals xs has at least one of the literals ys
    ("some", xs)      at least one member has all of the literals xs
    ("one", states)   every member has exactly one of the properties in states
A member is described by its cell: a tuple saying of each property whether the member has it.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product


def no(literal):
    return literal[0], not literal[1]


def rule(x, y):
    return "all", (x,), (y,)


def _has(cell, literal) -> bool:
    return cell[literal[0]] == literal[1]


def _allowed(statement, cell) -> bool:
    """Whether a statement about all members lets a member with this cell exist."""
    if statement[0] == "all":
        return not all(_has(cell, x) for x in statement[1]) or any(_has(cell, y) for y in statement[2])
    if statement[0] == "one":
        return sum(cell[i] for i in statement[1]) == 1
    return True


@lru_cache(maxsize=None)
def follows(premises: tuple, claim: tuple, size: int, no_empty_class: bool = False) -> bool:
    """Whether the claim is true in every group in which the premises are true.

    A statement about all members removes cells, and a "some" statement needs one of the cells that are left. The more
    cells are in use, the easier it is to satisfy the "some" statements. So it is enough to look at one group: the one that
    uses every allowed cell or, for a "some" claim, every allowed cell that does not make the claim true.
    With no_empty_class, only groups in which each property is found in some members and missing in others are looked at.
    """
    cells = [c for c in product((True, False), repeat=size) if all(_allowed(p, c) for p in premises)]
    needs = [p[1] for p in premises if p[0] == "some"]
    if no_empty_class:
        needs += [((i, value),) for i in range(size) for value in (True, False)]

    def possible(group):
        return all(any(all(_has(c, x) for x in xs) for c in group) for xs in needs)

    if not possible(cells):
        raise ValueError(f"the premises cannot all be true: {premises}")
    if claim[0] == "all":
        return all(_allowed(claim, c) for c in cells)
    return not possible([c for c in cells if not all(_has(c, x) for x in claim[1])])


@lru_cache(maxsize=None)
def is_safe_distractor(premises: tuple, claim: tuple, size: int, two_way: tuple = ()) -> bool:
    """Whether the claim fails to follow even when the premises are given their everyday reading: no group is empty,
    "some" hints at "not all", and the rules in two_way ("unless") are taken to work in both directions."""
    everyday = list(premises) + [("all", p[2], p[1]) for p in two_way]
    everyday += [("some", p[1][:-1] + (no(p[1][-1]),)) for p in premises if p[0] == "some"]
    try:
        return not follows(tuple(everyday), claim, size, True) and not follows(premises, claim, size)
    except ValueError:
        return False


# ------------------------------------------------------------------ in English
def _third_person(verb: str) -> str:
    irregular = {"be": "is", "have": "has", "do": "does", "go": "goes"}
    if verb in irregular:
        return irregular[verb]
    if verb.endswith(("s", "sh", "ch", "x", "o")):
        return verb + "es"
    if verb.endswith("y") and verb[-2] not in "aeiou":
        return verb[:-1] + "ies"
    return verb + "s"


@dataclass(frozen=True)
class Group:
    """What the statements are about, such as parcels, and the properties that its members may have."""

    id: str
    intro: str
    one: str            # "parcel"
    many: str           # "parcels"
    who: str            # "that" or "who"
    properties: tuple   # verb phrases that start with the plain form: "be insured", "carry a red label"

    def verb(self, literal, plural=False) -> str:
        """"carries a red label", "do not carry a red label" and so on."""
        base, _, rest = self.properties[literal[0]].partition(" ")
        if base == "be":
            start = ("are" if plural else "is") + ("" if literal[1] else " not")
        elif literal[1]:
            start = base if plural else _third_person(base)
        else:
            start = f"{'do' if plural else 'does'} not {base}"
        return f"{start} {rest}".rstrip()

    def verbs(self, literals, plural=False, word="and") -> str:
        return f" {word} ".join(self.verb(x, plural) for x in literals)

    def say(self, statement, style="plain") -> str:
        """The statement as a sentence. The styles that are not plain only suit rules with one literal on each side."""
        kind, xs, *rest = statement
        if kind == "some":
            return f"Some {self.many} {self.who} {self.verbs(xs[:-1], True)} {self.verb(xs[-1], True)}."
        ys = rest[0]
        x, y = xs[0], ys[0]
        it = "they" if self.who == "who" else "it"
        people = self.who == "who"
        if not x[1] and not y[1] and len(xs) == len(ys) == 1:     # "no parcel that is not" is hard to read
            style = "if"
        if style == "if":
            article = "an" if self.one[0] in "aeio" else "a"
            return f"If {article} {self.one} {self.verb(x)}, {it} {self.verb(y, people)}."
        if style == "unless":     # x -> y, with x said of nobody unless y
            return f"No {self.one} {self.verb(x)} unless {it} {self.verb(y, people)}."
        if style == "only":       # x -> y, said as "only those with y have x"
            return f"Only {self.many} {self.who} {self.verb(y, True)} {self.verb(x, True)}."
        if style == "plural" and y[1]:
            return f"All {self.many} {self.who} {self.verb(x, True)} {self.verb(y, True)}."
        if len(ys) == 1 and not y[1]:
            return f"No {self.one} {self.who} {self.verbs(xs)} {self.verb(no(y))}."
        return f"Every {self.one} {self.who} {self.verbs(xs)} {self.verbs(ys, word='or')}."


def example(group: Group, premises: tuple, claim: tuple, size: int) -> str:
    """Why the claim does not follow: the case that the premises leave open."""
    if claim[0] == "all":
        cells = [c for c in product((True, False), repeat=size)
                 if all(_allowed(p, c) for p in premises) and not _allowed(claim, c)]
        assert cells
        against = claim[1] + tuple(no(y) for y in claim[2])
        return f"The statements leave room for {'an' if group.one[0] in 'aeio' else 'a'} {group.one} {group.who} {group.verbs(against)}."
    xs = claim[1]
    denial = group.say(("all", xs[:-1], (no(xs[-1]),)))
    return f"All of the statements could be true even if this were the case: {denial[0].lower()}{denial[1:]}"
