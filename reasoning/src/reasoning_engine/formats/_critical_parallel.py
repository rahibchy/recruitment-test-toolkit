"""Parallel reasoning: short arguments with a known form. Two arguments are parallel when they have the same form.

Forms that differ only in how a rule is read ("if P then Q" and "if not Q then not P") share a family, and two forms of
one family never meet in the same question.
"""
from __future__ import annotations

from ..core import Item
from ._critical_logic import Group
from ._critical_options import cap, pick_four

# name: (family, sound or not, premises and conclusion, what the form does)
FORMS = {
    "forward": ("one rule, sound", True, ["If {P}, {Q}.", "{P}."], "{Q}", "It applies a rule to a case that meets the rule's condition."),
    "backward": ("one rule, sound", True, ["If {P}, {Q}.", "{nQ}."], "{nP}", "It denies the result of a rule and so denies the rule's condition."),
    "from result": ("one rule, unsound", False, ["If {P}, {Q}.", "{Q}."], "{P}",
                    "It takes the result of a rule as proof of the condition, although the result could have come about in another way."),
    "no condition": ("one rule, unsound", False, ["If {P}, {Q}.", "{nP}."], "{nQ}",
                     "It denies the condition of a rule and so denies the result, although the result could come about in another way."),
    "joined": ("joined", True, ["If {P}, {Q}.", "If {Q}, {R}."], "if {P}, {R}", "It joins two rules into one longer rule."),
    "fork": ("fork", False, ["If {P}, {Q}.", "If {P}, {R}."], "if {Q}, {R}",
             "It has two rules with the same condition and wrongly makes one result the condition of the other."),
    "either": ("either", True, ["Either {X} or {Y}.", "{nX}."], "{Y}", "It has two possibilities, rules out one of them and settles on the other."),
    "or both": ("or both", False, ["{X} or {Y}, or both.", "{X}."], "{nY}",
                "It confirms one of two possibilities and wrongly rules out the other, although both could be the case."),
    "two back": ("two rules, sound", True, ["If {P}, {Q}.", "If {Q}, {R}.", "{nR}."], "{nP}",
                 "It denies the last result of two joined rules and so denies the first condition."),
    "two on": ("two rules, sound", True, ["If {P}, {Q}.", "If {Q}, {R}.", "{P}."], "{R}",
               "It applies two joined rules to a case that meets the first condition."),
    "two from result": ("two rules, unsound", False, ["If {P}, {Q}.", "If {Q}, {R}.", "{R}."], "{P}",
                        "It takes the last result of two joined rules as proof of the first condition."),
    "two no condition": ("two rules, unsound", False, ["If {P}, {Q}.", "If {Q}, {R}.", "{nP}."], "{nR}",
                         "It denies the first condition of two joined rules and so denies the last result."),
    "fork back": ("fork back", True, ["If {P}, {Q}.", "If {P}, {R}.", "{nR}."], "{nP}",
                  "It has two rules with the same condition and denies one of the results, and so denies the condition."),
    "all some": ("group, sound", True, ["In {place}, all {A} are {B}.", "Some {C} are {A}."], "some {C} are {B}",
                 "All of one group are in a second, so the members of a third that are in the first are in the second too."),
    "no some": ("group, sound", True, ["In {place}, no {A} are {B}.", "Some {C} are {A}."], "some {C} are not {B}",
                "One group is shut out of a second, so the members of a third that are in the first are shut out as well."),
    "all no": ("all no", True, ["In {place}, all {A} are {B}.", "No {B} are {C}."], "no {A} are {C}",
               "One group lies inside a second that is shut out of a third, so the first is shut out too."),
    "some some": ("some some", False, ["In {place}, some {A} are {B}.", "Some {B} are {C}."], "some {A} are {C}",
                  "It links two statements about some members, although these need not be the same members."),
    "shared group": ("shared group", False, ["In {place}, all {A} are {B}.", "Some {C} are {B}."], "some {C} are {A}",
                     "It puts some of a third group in the first only because both belong to the second."),
    "wrong no": ("wrong no", False, ["In {place}, all {A} are {B}.", "No {C} are {A}."], "no {C} are {B}",
                 "It shuts a third group out of the second, although the second may have members outside the first."),
}

# id, then three clauses as (subject, verb phrase); each is a condition that could lead to the next
TRIPLES = [
    ("kiln", ("the kiln", "be switched on"), ("the studio", "be warm"), ("the glaze", "dry quickly")),
    ("harbour", ("the harbour", "be closed"), ("the ferry", "stay in port"), ("the island shop", "run out of milk")),
    ("rehearsal", ("the conductor", "be ill"), ("the rehearsal", "take place on Friday"), ("the hall", "need heating on Friday")),
    ("printer", ("the printer", "need ink"), ("the red light", "flash"), ("the clerk", "call the supplier")),
    ("snow", ("the pass", "be blocked by snow"), ("the bus", "take the valley road"), ("the journey", "last two hours")),
    ("museum", ("the museum", "have a new exhibition"), ("the entrance hall", "be crowded"), ("the café", "open early")),
    ("oven", ("the oven", "reach 200 degrees"), ("the timer", "ring"), ("the baker", "put in the bread")),
    ("pump", ("the pump", "fail"), ("the cellar", "flood"), ("the alarm", "sound")),
    ("orchard", ("the frost", "come early"), ("the farm", "lose its plums"), ("the price of jam", "rise")),
    ("lecture", ("the lecture", "be filmed"), ("the front row", "stay empty"), ("the lecturer", "use a microphone")),
    ("lift", ("the lift", "be out of order"), ("the parcel", "remain in the lobby"), ("the porter", "lock the front door")),
    ("market", ("the square", "be under repair"), ("the market", "move to the park"), ("the car park", "fill up by nine")),
    ("telescope", ("the sky", "be clear"), ("the telescope", "be in use"), ("the observatory", "cancel its tour")),
    ("choir", ("the choir", "win the contest"), ("the choir", "travel to Lisbon"), ("the concert in May", "be postponed")),
]

# two things of which at least one is the case
PAIRS = [
    ("the fuse", "be broken", "the cable", "be loose"),
    ("the letter", "be in the drawer", "the key", "be on the hook"),
    ("the north gate", "be open", "the south gate", "be open"),
    ("the soup", "contain celery", "the sauce", "contain mustard"),
    ("the clock", "be slow", "the timetable", "be out of date"),
    ("the red team", "have a map", "the blue team", "have a map"),
    ("the filter", "be dirty", "the tank", "be too small"),
    ("the first witness", "be mistaken", "the second witness", "be mistaken"),
]

# id, place, three groups of people that may overlap in any way
PEOPLE = [
    ("orchestra", "the town orchestra", "violinists", "teachers", "cyclists"),
    ("ship", "the crew of the Petrel", "engineers", "swimmers", "chess players"),
    ("office", "the Lund Street office", "accountants", "coffee drinkers", "runners"),
    ("village", "the village of Tarn", "beekeepers", "gardeners", "photographers"),
    ("course", "the evening course", "nurses", "guitarists", "parents"),
    ("theatre", "the theatre company", "dancers", "vegetarians", "drivers"),
    ("street", "Mill Street", "dentists", "sailors", "singers"),
    ("hostel", "the mountain hostel", "climbers", "students", "early risers"),
    ("club", "the science club", "stargazers", "bakers", "painters"),
]


def _clause(subject: str, phrase: str, value=True) -> str:
    return f"{subject} {Group('', '', '', '', '', (phrase,)).verb((0, value))}"


def _slots(name: str, content) -> dict:
    if name in GROUP_FORMS:
        return dict(zip(("place", "A", "B", "C"), content[1:]))
    if name in PAIR_FORMS:
        x, y = content[:2], content[2:]
        return {"X": _clause(*x), "nX": _clause(*x, False), "Y": _clause(*y), "nY": _clause(*y, False)}
    return {sign + letter: _clause(*part, not sign) for letter, part in zip("PQR", content[1:]) for sign in ("", "n")}


GROUP_FORMS = ("all some", "no some", "all no", "some some", "shared group", "wrong no")
PAIR_FORMS = ("either", "or both")


def argue(name: str, content) -> str:
    """An argument of the given form about the given content."""
    slots = _slots(name, content)
    _, _, premises, conclusion, _ = FORMS[name]
    return " ".join([cap(p.format(**slots)) for p in premises] + [f"So {conclusion.format(**slots)}."])


def _build(rng, keys, others, ask, must=()):
    name = rng.choice(keys)
    family = FORMS[name][0]
    banks = [PEOPLE if n in GROUP_FORMS else PAIRS if n in PAIR_FORMS else TRIPLES for n in (name, name)]
    stem_content, key_content = rng.sample(banks[0], 2)
    # the wrong options have contents of their own
    rivals = [n for n in others if FORMS[n][0] != family]
    spare = {id(bank): rng.sample([c for c in bank if c not in (stem_content, key_content)], len(bank) - (2 if bank is banks[0] else 0))
             for bank in (TRIPLES, PAIRS, PEOPLE)}
    pool = []
    for n in rivals:
        bank = PEOPLE if n in GROUP_FORMS else PAIRS if n in PAIR_FORMS else TRIPLES
        pool.append((argue(n, spare[id(bank)].pop()), f"{FORMS[n][4]} The argument in the question does not do this."))
    needed = [w for w, n in zip(pool, rivals) if n in must]
    answer = argue(name, key_content)
    wrong = pick_four(rng, answer, pool, needed)
    if wrong is None:
        return None
    return Item([argue(name, stem_content), ask], answer, wrong, f"{FORMS[name][4]} The correct argument does the same, step by step.",
                scenario=f"parallel {stem_content[0]}")


SAME = "Which of the following arguments has the same pattern of reasoning as the argument above?"
SAME_ERROR = "The argument above contains an error of reasoning. Which of the following arguments contains the same error?"
ONE_RULE = ["forward", "backward", "from result", "no condition", "joined", "fork", "either", "or both"]


def parallel_easy(rng, want):
    """A sound argument in one or two steps."""
    return _build(rng, ["forward", "backward", "joined", "either"], ONE_RULE, SAME)


def parallel_medium(rng, want):
    """An unsound argument: the same error has to be found, not just an error."""
    return _build(rng, ["from result", "no condition", "fork", "or both"], ONE_RULE, SAME_ERROR)


def parallel_groups(rng, want):
    """Statements about all, some or no members of three groups."""
    return _build(rng, list(GROUP_FORMS), list(GROUP_FORMS), SAME)


def parallel_chain(rng, want):
    """Two rules and a fact; the wrong options use the same kinds of statement in another way."""
    return _build(rng, ["two back", "two from result", "two no condition"],
                  ["two back", "two on", "two from result", "two no condition", "fork back", "joined", "fork"], SAME)
