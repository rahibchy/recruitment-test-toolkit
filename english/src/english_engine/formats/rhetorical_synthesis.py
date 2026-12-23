"""Rhetorical synthesis: choose the sentence that uses a set of notes to do one particular job.

Each scenario (see _synthesis_scenarios) is a set of facts. A question shows some of them as notes and names a goal.
Every option is a Draft that records which facts it states and whether it states them truly. A goal is a set of facts
that must be stated, so the code can check that the answer does the whole job and that no wrong option does.

Easy    one goal, and every option is true to the notes: only the purpose of the sentence decides.
Medium  one goal, and most wrong options are near misses: they misreport the notes, stay vague, or give half of what is asked.
Hard    a goal with two parts and more notes: wrong options do one part only, or do both with one of them misreported.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, replace
from itertools import combinations
from types import SimpleNamespace

from ..core import Bullets, Item, Template
from ._synthesis_scenarios import SCENARIOS

# ------------------------------------------------------------------ facts and drafts
# IS what a is; VA, VB the difference; BOTH the similarity (SA: said of a only); WHY a cause (EFFECT: without it);
# CH the change (CH0, CH1: one end of it) and DRIVE its cause; SZ an amount (SZV: without the figure);
# AIM, DID, RESULT the study; REC a recommendation of a
NOTE_FOR = {"SA": "BOTH", "EFFECT": "WHY", "CH0": "CH", "CH1": "CH"}


@dataclass(frozen=True)
class Draft:
    text: str
    states: frozenset          # facts it states
    kind: str = "other"        # "false" misreports the notes, "half" does part of the job, "other" does another job
    why: str = ""              # why it is wrong

    @property
    def true(self) -> bool:
        return self.kind != "false"


def _cap(text: str) -> str:
    return text[0].upper() + text[1:]


def _then(f, clause: str) -> str:
    """The clause as it reads after a mention of a: "its route is 18 kilometres long", "a loaf weighs 900 grams"."""
    name = re.escape(f.a)
    clause = re.sub(rf"\bthe (\w+) of {name}\b", r"its \1", clause)
    clause = re.sub(rf" (?:of|from|in|on|at|to) {name}\b", "", clause)
    return re.sub(rf"(?<!\ba ){name}\b", "it", clause)


def _with(word: str, phrase: str) -> str:
    """A verb phrase with "also" or "both" in its natural place: after is, are, was and were, before other verbs."""
    first, rest = phrase.split(" ", 1)
    return f"{first} {word} {rest}" if first in ("is", "are", "was", "were") else f"{word} {phrase}"


def _facts(rng, s) -> SimpleNamespace:
    """The scenario with every free choice made."""
    def fill(text):
        return re.sub(r"\[([^\]]+)\]", lambda m: rng.choice(m[1].split("|")), text)

    f = SimpleNamespace(name=s.name, role=s.role, a=s.a, b=s.b, what=s.what, false_what=s.false_what, va=fill(s.va), vb=fill(s.vb))
    f.A, f.B = _cap(f.a), _cap(f.b)
    f.each = re.sub(r"\((\w+)\|\w+\)", r"\1", s.both)
    f.all = re.sub(r"\(\w+\|(\w+)\)", r"\1", s.both)
    f.effect, f.cause = s.why
    f.label, clause, f.measure, unit, starts, ends, f.drive = s.change
    start, end = rng.choice(starts), rng.choice(ends)
    f.n0, f.n1 = f"{start:,}", f"{end:,}"
    f.v0, f.v1 = f.n0 + unit, f.n1 + unit                                      # "48 dollars"
    f.was0, f.was1 = clause.replace("#", f.n0), clause.replace("#", f.n1)       # "a tin of Coolcoat cost 48 dollars"
    f.y0, f.y1 = rng.randint(2011, 2017), rng.randint(2020, 2024)
    f.moved, f.move = ("rose", "rise") if end > start else ("fell", "fall")
    f.how_much, clause, amounts, f.vague = s.size
    right, *others = rng.sample(amounts, len(amounts))
    f.size, *f.wrong_sizes = (clause.replace("#", f"{n:,}") for n in (right, *others))
    f.whom, f.verb = s.advice
    f.so = _so(f.each)
    f.advise = f"{_cap(f.whom)} should {f.verb}"
    f.effect_then, f.size_then, f.vague_then, f.much_then, f.measure_then = (
        _then(f, clause) for clause in (f.effect, f.size, f.vague, f.how_much, f.measure))
    f.drive_then = _then(f, f.drive) if f.a in f.measure else f.drive
    if s.study:
        f.who, f.aim, f.did, f.result, f.false_result = map(fill, s.study)
        f.Who = _cap(f.who)
    return f


def _notes(rng, f, chosen) -> list[str]:
    """Notes as a person might jot them down: what a is, then the other facts in groups."""
    def about_a(phrase):
        """A phrase about a, without the name when the note before was plainly about a too."""
        bare = lines and lines[-1].startswith(f.A) and phrase.split()[0] not in ("is", "was", "has", "can")
        return _cap(phrase) if bare and rng.random() < 0.6 else f"{f.A} {phrase}"

    lines = [rng.choice((f"{f.A} is {f.what}", f"{f.A}: {f.what}"))]
    groups = [["CH", "DRIVE"], ["AIM", "DID", "RESULT"], ["PAIR"], ["BOTH"], ["WHY"], ["SZ", "SZV"]]
    rng.shuffle(groups)
    for fact in (fact for group in groups for fact in group if fact in chosen):
        if fact == "PAIR":
            lines += [about_a(f.va), f"{f.B} {f.vb}"]
        elif fact == "BOTH":
            lines.append(rng.choice((about_a(f"{f.each}, and so {f.so} {f.b}"), f"{f.A} and {f.b} {_with('both', f.all)}")))
        elif fact == "WHY":
            lines.append(rng.choice((f"{_cap(f.effect)} because {f.cause}", f"{_cap(f.effect)}, since {f.cause}")))
        elif fact == "CH":
            v0, v1 = (f.n0, f.n1) if f.v0.split()[-1] in f.label.lower() else (f.v0, f.v1)      # "Nights booked per year: 350"
            lines.append(rng.choice((f"{f.label}: {v0} in {f.y0}, {v1} in {f.y1}",
                                     f"{_cap(f.was0)} in {f.y0} and {f.n1} in {f.y1}")))
        elif fact == "DRIVE":
            lines.append(rng.choice((f"Reason for this {f.move}: {f.drive}", f"The figure {f.moved} because {f.drive}")))
        elif fact in ("SZ", "SZV"):
            lines.append(_cap(f.size if fact == "SZ" else f.vague))
        elif fact == "AIM":
            lines.append(f"{f.Who} wanted to {f.aim}")
        elif fact == "DID":
            lines.append(rng.choice((f"Method: {f.did}", f"For this, {f.who} {f.did}")))
        else:
            lines.append(rng.choice((f"Result: {f.result}", f"It turned out that {f.result}")))
    return lines


# ------------------------------------------------------------------ sentences that state facts truly
def _contrast(rng, f) -> str:
    return rng.choice((
        f"While {f.b} {f.vb}, {f.a} {f.va}.",
        f"{f.A} {f.va}, whereas {f.b} {f.vb}.",
        f"{f.A} {f.va}; {f.b}, by contrast, {f.vb}.",
        f"Unlike {f.b}, which {f.vb}, {f.a} {f.va}."))


def _alike(rng, f) -> str:
    return rng.choice((f"Both {f.a} and {f.b} {f.all}.", f"Like {f.b}, {f.a} {f.each}.", f"{f.A} {f.each}, and so {f.so} {f.b}."))


def _reason(rng, f) -> str:
    return rng.choice((f"{_cap(f.effect)} because {f.cause}.", f"Because {f.cause}, {f.effect}.", f"Since {f.cause}, {f.effect}."))


def _change(rng, f) -> str:
    return rng.choice((f"{_cap(f.measure)} {f.moved} from {f.v0} in {f.y0} to {f.n1} in {f.y1}.",
                       f"Between {f.y0} and {f.y1}, {f.measure} {f.moved} from {f.n0} to {f.v1}.",
                       f"In {f.y0} {f.was0}, but by {f.y1} the figure was {f.v1}."))


def _true_drafts(rng, f, chosen) -> list[Draft]:
    """Sentences that the notes support, each stating one fact, or two that go together."""
    table = [
        ("IS", f"{f.A} is {f.what}."),
        ("IS VA", f"{f.A}, {f.what}, {f.va}."),
        ("IS SA", f"{f.A}, {f.what}, {f.each}."),
        ("VA VB", _contrast(rng, f)),
        ("BOTH", _alike(rng, f)),
        ("SA VA", f"{f.A} {f.each} and {f.va}."),
        ("WHY", _reason(rng, f)),
        ("CH", _change(rng, f)),
        ("CH1", f"In {f.y1}, {f.was1}."),
        ("SZ", f"{_cap(f.size)}."),
        ("SZ VA", f"{f.A} {f.va}, and {f.size_then}."),
        ("SZ SA", f"{f.A} {f.each}, and {f.size_then}."),
        ("SZV VA", f"{f.A} {f.va}, and {f.vague_then}."),
        ("DRIVE", f"{_cap(f.measure)} {f.moved} because {f.drive_then}."),
    ]
    if hasattr(f, "who"):
        table += [("RESULT", f"{f.Who} found that {f.result}."), ("AIM DID", f"To {f.aim}, {f.who} {f.did}.")]
    return [d for d in (Draft(text, frozenset(facts.split())) for facts, text in table) if _supported(d, chosen)]


# ------------------------------------------------------------------ goals
@dataclass(frozen=True)
class Goal:
    need: frozenset            # the facts that do the job
    phrase: str                # "The student wants to ..."
    lack: str                  # "... it does not <lack>."
    answer: str
    wrong: tuple = ()          # drafts made for this goal


def _tells(f, states) -> str:
    """What a true draft does, for explaining why that is not the job in hand."""
    table = (("DRIVE", "gives the reason for a different fact"), ("VA VB", f"compares {f.a} with {f.b}"),
             ("BOTH", f"says what {f.a} and {f.b} have in common"), ("WHY", "gives the reason for one fact"),
             ("CH", f"shows how {f.measure} changed"), ("IS VA", f"describes {f.a}"), ("IS SA", f"describes {f.a}"),
             ("IS", f"says what {f.a} is"), ("RESULT", "reports a result"), ("CH1", f"gives {f.measure} in one year"),
             ("CH0", f"gives {f.measure} in one year"), ("SZ", f"tells us {f.how_much}"), ("AIM", "tells us about the study"),
             ("DID", "tells us about the study"))
    return next((says for facts, says in table if set(facts.split()) <= states), f"gives a detail about {f.a}")


def _false(text, facts, why) -> Draft:
    return Draft(text, frozenset(facts.split()), "false", why)


def _half(text, facts, why) -> Draft:
    return Draft(text, frozenset(facts.split()), "half", why)


def _so(phrase: str) -> str:
    """The verb that stands for a phrase in "and so does the tram"."""
    first = phrase.split()[0]
    return first if first in ("is", "was", "can") else "does"


def _swapped(rng, f) -> str:
    """The contrast with the two sides exchanged."""
    return _contrast(rng, SimpleNamespace(a=f.a, b=f.b, A=f.A, B=f.B, va=f.vb, vb=f.va))


def _back(rng, f) -> str:
    """The change with its two figures exchanged."""
    return _change(rng, SimpleNamespace(**{**vars(f), "n0": f.n1, "n1": f.n0, "v0": f.v1, "v1": f.v0, "was0": f.was1, "was1": f.was0,
                                           "moved": "fell" if f.moved == "rose" else "rose"}))


def _one_goal(rng, f, topic) -> Goal:
    sides = f"the notes say that {f.a} {f.va} and that {f.b} {f.vb}"
    if topic == "Contrast two things":
        return Goal(
            frozenset({"VA", "VB"}),
            rng.choice((f"show how {f.a} differs from {f.b}", f"emphasise a difference between {f.a} and {f.b}",
                        f"point out what sets {f.a} apart from {f.b}")),
            "show how the two differ", _contrast(rng, f),
            (_false(_swapped(rng, f), "VA VB", f"It exchanges the two: {sides}."),
             _false(f"Like {f.b}, {f.a} {f.va}.", "VA", f"It presents a difference as a similarity: {sides}."),
             _half(rng.choice((f"{f.A}, {f.what}, {f.va}.", f"{f.A} {f.va}, and it {_with('also', f.each)}.")), "IS VA SA",
                   f"It describes {f.a} but says nothing about {f.b}, so no difference is shown."),
             _half(f"{f.A} {f.va}, while {f.b} {f.each}.", "VA BOTH",
                   f"It sets the two side by side on different points, and what it says of {f.b} is true of {f.a} as well."),
             _half(rng.choice((f"{f.A} and {f.b} differ in one important respect.",
                               f"Although both {f.all}, {f.a} and {f.b} are far from identical.")),
                   "VAGUE", "It says that there is a difference but not what the difference is."),
             _half(_alike(rng, f), "BOTH", "It compares the two but gives a similarity instead of a difference.")))
    if topic == "Show a similarity":
        return Goal(
            frozenset({"BOTH"}),
            rng.choice((f"point out something that {f.a} and {f.b} have in common", f"show a similarity between {f.a} and {f.b}",
                        f"stress a feature that {f.a} shares with {f.b}")),
            "show what the two share", _alike(rng, f),
            (_false(f"Like {f.b}, {f.a} {f.va}.", "VA", f"This is a difference, not a similarity: {sides}."),
             _false(f"{f.B} {f.vb}, and so {_so(f.vb)} {f.a}.", "VB", f"This is true of only one of them: {sides}."),
             _false(f"Unlike {f.b}, {f.a} {f.each}.", "SA", f"It turns a similarity into a difference: the notes say that both {f.all}."),
             _half(rng.choice((f"{f.A}, {f.what}, {f.each}.", f"{f.A} {f.each} and {f.va}.")), "IS SA VA",
                   f"It says this of {f.a} alone and does not mention that {f.b} is the same in this respect."),
             _half(f"Although {f.a} {f.va} and {f.b} {f.vb}, the two have something in common.", "VA VB VAGUE",
                   "It says that there is a similarity but not what the similarity is."),
             _half(_contrast(rng, f), "VA VB", "It compares the two but gives a difference instead of a similarity.")))
    if topic == "Explain a reason":
        doer = "it" if f.effect.startswith(f.a) else f.a
        wrong = f"It gives the wrong reason: according to the notes, the reason is that {f.cause}."
        return Goal(
            frozenset({"WHY"}),
            rng.choice((f"explain why {f.effect}", f"give the reason why {f.effect}", f"make clear why {f.effect}")),
            "give that reason", _reason(rng, f),
            (_false(rng.choice((f"{_cap(f.effect)}, and as a result {f.cause}.", f"Because {f.effect}, {f.cause}.")), "EFFECT",
                    f"It reverses cause and effect: in the notes, the cause is that {f.cause}."),
             _false(f"{_cap(f.effect)} because {doer} {f.va}.", "EFFECT VA", wrong),
             _false(f"{_cap(f.effect)} because {doer} {f.each}.", "EFFECT SA", wrong),
             _half(f"{f.A} {f.each}, and {f.effect_then}.", "EFFECT SA", "It states the fact but gives no reason for it."),
             _half(rng.choice((f"There is a practical reason why {f.effect}.", f"It is no accident that {f.effect}.")), "EFFECT VAGUE",
                   "It suggests that there is a reason but does not say what the reason is."),
             _half(f"{_cap(f.measure)} {f.moved} because {f.drive_then}.", "DRIVE", "It gives a reason, but for a different fact.")))
    if topic == "Show a change over time":
        return Goal(
            frozenset({"CH"}),
            rng.choice((f"show, with figures, how {f.measure} changed over time", f"use figures to show the {f.move} in {f.measure}",
                        f"give readers the figures behind the {f.move} in {f.measure}")),
            "show that change", _change(rng, f),
            (_false(_back(rng, f), "CH", f"It exchanges the two figures: the notes give {f.v0} for {f.y0} and {f.v1} for {f.y1}."),
             _false(f"In {f.y1} {f.was0}, just as in {f.y0}.", "CH0", f"It reports no change, although the notes give {f.v1} for {f.y1}."),
             _half(f"In {f.y1}, {f.was1}.", "CH1", "It gives only the later figure, so no change can be seen."),
             _half(f"In {f.y0}, {f.was0}.", "CH0", "It gives only the earlier figure, so no change can be seen."),
             _half(rng.choice((f"{_cap(f.measure)} {f.moved} sharply between {f.y0} and {f.y1}.",
                               f"By {f.y1}, {f.measure} had {'risen' if f.moved == 'rose' else 'fallen'} a great deal.")), "VAGUE",
                   "It says that there was a change but gives none of the figures.")))
    if topic == "Specify a detail or amount":
        wrong = f"It gives the wrong figure: the notes say that {f.size}."
        moved_to_b = f.size.replace(f.a, f.b, 1)
        return Goal(
            frozenset({"SZ"}),
            rng.choice((f"tell readers exactly {f.how_much}", f"state precisely {f.how_much}", f"specify {f.how_much}")),
            "give that amount", rng.choice((f"{_cap(f.size)}.", f"{f.A} {f.each}, and {f.size_then}.")),
            (_false(f"{_cap(f.wrong_sizes[0])}.", "SZV", wrong),
             _false(f"{f.A} {f.each}, and {_then(f, f.wrong_sizes[1])}.", "SZV SA", wrong),
             *([_false(f"{_cap(moved_to_b)}.", "SZV BOTH", f"It gives the figure to the wrong thing: the notes say that {f.size}.")]
               if moved_to_b != f.size else []),
             _half(rng.choice((f"{_cap(f.vague)}.", f"{f.A} {f.each}, and {f.vague_then}.")), "SZV SA",
                   "It is about the right subject but gives no exact figure."),
             _half(f"In {f.y1}, {f.was1}.", "CH1", f"It gives an exact figure, but not one that tells readers {f.how_much}.")))
    if topic == "Introduce something new":
        return Goal(
            frozenset({"IS"}),
            rng.choice((f"explain what {f.a} is to readers who have never heard of it", f"introduce {f.a} to readers who know nothing about it",
                        f"tell readers unfamiliar with {f.a} what it is")),
            f"say what {f.a} is", f"{f.A} is {f.what}.",
            (_false(f"{f.A} is {f.false_what}.", "", f"It misreports the notes, which describe {f.a} as {f.what}."),
             _false(f"{f.B} is {f.what}.", "", f"It gives the description to the wrong thing: the notes use it for {f.a}."),
             _half(rng.choice((f"{f.A} {f.va}.", f"{f.A} {f.each} and {f.va}.")), "VA SA",
                   f"It gives a feature of {f.a} but does not say what kind of thing it is."),
             _half(_contrast(rng, f), "VA VB", f"It compares {f.a} with {f.b}, but new readers still would not know what {f.a} is."),
             _half(_alike(rng, f), "BOTH", "It gives a feature that the two share, as if readers knew already what they are."),
             _half(f"{_cap(f.size)}.", "SZ", f"It gives a figure but leaves out what kind of thing {f.a} is.")))
    if topic == "Present a finding":
        return Goal(
            frozenset({"RESULT"}),
            rng.choice((f"report what {f.who} found out", f"present the main result of the work done by {f.who}",
                        f"tell readers what {f.who} discovered")),
            "report the result", rng.choice((f"{f.Who} found that {f.result}.", f"The work done by {f.who} showed that {f.result}.")),
            (_false(f"{f.Who} found that {f.false_result}.", "", f"It reports the opposite of the result in the notes, which is that {f.result}."),
             _false(f"The work done by {f.who} showed that {f.a} {f.each}.", "SA", "It presents a background fact as the finding."),
             _half(f"{f.Who} wanted to {f.aim}.", "AIM", "It says what the study was for but not what it found."),
             _half(f"{f.Who} {f.did}.", "DID", "It says what was done but not what was found."),
             _half(f"To {f.aim}, {f.who} {f.did}.", "AIM DID", "It gives the purpose and the method but leaves out the result."),
             _half(f"{f.Who} set out to {f.aim} and reached a clear answer.", "AIM VAGUE",
                   "It says that there was an answer but not what the answer was.")))
    return Goal(   # Make a recommendation
        frozenset({"REC", "VA"}),
        rng.choice((f"advise {f.whom} on whether to {f.verb} {f.a} or {f.b}, and support the advice with evidence",
                    f"recommend either {f.a} or {f.b} to {f.whom}, giving evidence for the choice")),
        "recommend either of them",
        rng.choice((f"{f.advise} {f.a}, because it {f.va}.", f"{f.advise} {f.a}, which {f.va}.",
                    f"{f.advise} {f.a}, because it {f.va} while {f.b} {f.vb}.", f"{f.advise} {f.a}, which {f.va}, rather than {f.b}, which {f.vb}.")),
        (_half(f"{f.advise} {f.a}, because it {f.each}.", "REC SA",
               f"The reason it gives is no reason to choose {f.a}, since it is equally true of {f.b}."),
         _half(f"{f.advise} {f.a}, which is {f.what}.", "REC IS", f"It recommends {f.a} but gives no evidence that it suits {f.whom}."),
         _half(rng.choice((f"For {f.whom}, {f.a} is a far better choice than {f.b}.", f"{f.A} is exactly what {f.whom} need.")), "REC",
               "It makes a recommendation but gives no reason for it."),
         _half(f"{f.advise} {f.a}, {f.what}, because, like {f.b}, it {f.each}.", "REC IS BOTH",
               f"It gives as a reason something that is equally true of {f.b}, so it does not support the choice."),
         _half(_contrast(rng, f), "VA VB", "It gives the evidence but recommends nothing."),
         _half(f"{f.A}, {f.what}, {f.va}, whereas {f.b} {f.vb}.", "IS VA VB", "It compares the two but leaves readers without a recommendation."),
         _false(f"{f.advise} {f.b}, because it {f.va} while {f.a} {f.vb}.", "VA VB", f"It exchanges the two: {sides}."),
         _false(f"{f.advise} {f.b}, because it {f.va}.", "VA", f"It exchanges the two: {sides}.")))


def _two_goals(rng, f, topic) -> Goal:
    sides = f"the notes say that {f.a} {f.va} and that {f.b} {f.vb}"
    not_that = f"It gets the first part wrong: the notes describe {f.a} as {f.what}."
    if topic == "Contrast two things":
        return Goal(
            frozenset({"IS", "VA", "VB"}), rng.choice((
                f"introduce {f.a} to readers who have never heard of it and show how it differs from {f.b}",
                f"explain what {f.a} is and how it differs from {f.b}")),
            "do either of these",
            rng.choice((f"{f.A}, {f.what}, {f.va}, whereas {f.b} {f.vb}.", f"Unlike {f.b}, which {f.vb}, {f.a}, {f.what}, {f.va}.")),
            (_false(f"{f.A}, {f.false_what}, {f.va}, whereas {f.b} {f.vb}.", "VA VB", not_that),
             _false(f"{f.A}, {f.what}, {f.vb}, whereas {f.b} {f.va}.", "IS VA VB", f"It exchanges the two sides of the comparison: {sides}."),
             _half(f"{f.A} {f.va}, whereas {f.b} {f.vb}; both {f.all}.", "VA VB BOTH", f"It compares the two but never says what {f.a} is."),
             _false(f"{f.A}, {f.false_what}, {f.va}, whereas {f.b} {f.vb}; both {f.all}.", "VA VB BOTH", not_that),
             _half(f"Like {f.b}, {f.a}, {f.what}, {f.each}, and it {_with('also', f.va)}.", "IS BOTH VA",
                   f"It introduces {f.a} but then gives a similarity instead of a difference."),
             _half(f"Like {f.b}, {f.a}, {f.what}, {f.each}.", "IS BOTH", f"It introduces {f.a} but then gives a similarity instead of a difference."),
             _half(f"{f.A}, {f.what}, {f.va}, and it {_with('also', f.each)}.", "IS VA SA",
                   f"It introduces {f.a} but does not compare it with {f.b}.")))
    if topic == "Show a similarity":
        return Goal(
            frozenset({"BOTH", "VA", "VB"}), rng.choice((
                f"say how {f.a} and {f.b} are alike and also how they differ",
                f"mention one feature that {f.a} and {f.b} share and one that sets them apart")),
            "do either of these",
            rng.choice((f"Both {f.a} and {f.b} {f.all}, but {f.a} {f.va} while {f.b} {f.vb}.",
                        f"Although {f.a} {f.va} and {f.b} {f.vb}, both {f.all}.")),
            (_false(f"Both {f.a} and {f.b} {f.all}, but {f.a} {f.vb} while {f.b} {f.va}.", "BOTH VA VB",
                    f"It exchanges the two sides of the difference: {sides}."),
             _false(f"Unlike {f.b}, {f.a} {f.each}; {f.b} {f.vb}, while {f.a} {f.va}.", "SA VA VB",
                    f"It gives two differences, but the notes say that both {f.all}."),
             _half(f"{f.A} {f.va}, while {f.b} {f.vb}, and {f.a} is {f.what}.", "VA VB IS", "It gives a difference but no similarity."),
             _half(f"Both {f.a} and {f.b} {f.all}, and {f.a} is {f.what}.", "BOTH IS", "It gives a similarity but no difference between the two."),
             _half(f"{f.A}, {f.what}, {f.each} and {f.va}.", "IS SA VA", f"It describes {f.a} only and says nothing about {f.b}.")))
    if topic == "Explain a reason":
        intro, false_intro = f"{f.A} is {f.what}", f"{f.A} is {f.false_what}"
        return Goal(
            frozenset({"IS", "WHY"}), rng.choice((
                f"explain why {f.effect}, for readers who do not know what {f.a} is",
                f"tell readers what {f.a} is and why {f.effect_then}")), "do either of these",
            rng.choice((f"{intro}; {f.effect_then} because {f.cause}.", f"{intro}. Because {f.cause}, {f.effect_then}.")),
            (_false(f"{intro}; because {f.effect_then}, {f.cause}.", "IS EFFECT",
                    f"It reverses cause and effect: in the notes, the cause is that {f.cause}."),
             _false(f"{false_intro}; {f.effect_then} because {f.cause}.", "WHY", not_that),
             _false(f"{intro}; {f.effect_then} because it {f.each}.", "IS EFFECT SA",
                    f"It gives the wrong reason: according to the notes, the reason is that {f.cause}."),
             _half(f"{f.A}, {f.what}, {f.each}, and {f.effect_then}.", "IS EFFECT SA", "It states the fact but gives no reason for it."),
             _half(f"{f.A} {f.each}, and {f.effect_then} because {f.cause}.", "WHY SA", f"It gives the reason but never says what {f.a} is."),
             _half(f"{f.A}, like {f.b}, {f.each}, and {f.effect_then} because {f.cause}.", "WHY BOTH",
                   f"It gives the reason but never says what {f.a} is.")))
    if topic == "Show a change over time":
        change = f"{f.measure} {f.moved} from {f.v0} in {f.y0} to {f.n1} in {f.y1}"
        return Goal(
            frozenset({"CH", "DRIVE"}), rng.choice((
                f"show, with figures, how {f.measure} changed and explain why",
                f"use figures to show the {f.move} in {f.measure} and give the reason for it")), "do either of these",
            rng.choice((f"{_cap(change)} because {f.drive_then}.", f"Because {f.drive}, {change}.")),
            (_false(f"{_back(rng, f)[:-1]} because {f.drive_then}.", "CH DRIVE",
                    f"It exchanges the two figures: the notes give {f.v0} for {f.y0} and {f.v1} for {f.y1}."),
             _false(f"{_cap(f.drive)} because {change}.", "CH", f"It reverses cause and effect: in the notes, the {f.move} is the result."),
             _half(f"{_cap(change)}, and {f.a} {f.each}.", "CH SA", "It shows the change but gives no reason for it."),
             _half(f"{f.A} is {f.what}, and {f.measure_then} {f.moved} because {f.drive_then}.", "IS DRIVE",
                   "It gives the reason but none of the figures."),
             _half(f"Because {f.drive}, {f.measure} {f.moved} sharply between {f.y0} and {f.y1}.", "DRIVE VAGUE",
                   "It gives the reason and the years, but the size of the change is left vague."),
             _half(f"After {f.y0}, {f.measure} {f.moved} to {f.v1} because {f.drive_then}.", "CH1 DRIVE",
                   "It gives only the later figure, so readers cannot see how large the change was.")))
    if topic == "Specify a detail or amount":
        was0, was1 = (_then(f, was) if f.size.startswith(f.a) else was for was in (f.was0, f.was1))     # "it" must mean a
        old, new = f"in {f.y0} {was0}", f"in {f.y1} {was1}"
        return Goal(
            frozenset({"SZ", "CH1"}), rng.choice((
                f"tell readers exactly {f.how_much} and give the most recent figure for {f.measure_then}",
                f"state both {f.how_much} and the latest figure for {f.measure_then}")), "give either figure",
            rng.choice((f"{_cap(f.size)}, and {new}.", f"In {f.y1} {f.was1}, and {f.size_then if f.a in f.was1 else f.size}.")),
            (_false(f"{_cap(f.wrong_sizes[0])}, and {new}.", "CH1", f"Its first figure is wrong: the notes say that {f.size}."),
             _false(f"{_cap(f.size)}, and in {f.y1} {was0}.", "SZ",
                    f"It gives the figure for {f.y0} as if it were the one for {f.y1}."),
             _half(f"{_cap(f.size)}, and {old}.", "SZ CH0", f"Its second figure is true but is the one for {f.y0}, not the most recent."),
             _half(f"{_cap(f.vague)}, and {new}.", "SZV CH1", f"It never says exactly {f.how_much}."),
             _half(f"{_cap(f.size)}, and since {f.y0} {f.measure_then} has {'risen' if f.moved == 'rose' else 'fallen'}.", "SZ",
                   f"It says that there was a {f.move} but does not give the recent figure.")))
    if topic == "Introduce something new":
        return Goal(
            frozenset({"IS", "SZ"}), rng.choice((
                f"introduce {f.a} to readers who have never heard of it and tell them exactly {f.much_then}",
                f"say what {f.a} is and exactly {f.much_then}")),
            "do either of these",
            rng.choice((f"{f.A} is {f.what}, and {f.size_then}.", f"{f.A} is {f.what}; {f.size_then}.")),
            (_false(f"{f.A} is {f.what}, and {_then(f, f.wrong_sizes[0])}.", "IS", f"It gives the wrong figure: the notes say that {f.size}."),
             _false(f"{f.A} is {f.false_what}, and {f.size_then}.", "SZ", not_that),
             _half(f"{f.A} is {f.what}, and {f.vague_then}.", "IS SZV", f"It introduces {f.a} but gives no exact figure."),
             _half(f"{f.A}, like {f.b}, {f.each}, and {f.size_then}.", "BOTH SZ", f"It gives the figure but never says what {f.a} is."),
             _half(f"{f.A}, {f.what}, {f.each}.", "IS SA", f"It introduces {f.a} but does not say {f.how_much}.")))
    if topic == "Present a finding":
        return Goal(
            frozenset({"DID", "RESULT"}), rng.choice((
                f"report both what {f.who} did and what was found", f"describe the work done by {f.who} and its result")), "do either of these",
            rng.choice((f"{f.Who} {f.did} and found that {f.result}.", f"{f.Who} {f.did}; the result was that {f.result}.")),
            (_false(f"{f.Who} {f.did} and found that {f.false_result}.", "DID",
                    f"It reports the opposite of the result in the notes, which is that {f.result}."),
             _false(f"{f.Who} {f.did} and found that {f.a} {f.each}.", "DID SA", "It presents a background fact as the finding."),
             _half(f"To {f.aim}, {f.who} {f.did}.", "AIM DID", "It says why and how the work was done but not what was found."),
             _half(f"{f.Who} wanted to {f.aim} and found that {f.result}.", "AIM RESULT", "It gives the aim and the result but not what was done."),
             _half(f"{f.A} is {f.what}, and {f.who} found that {f.result}.", "IS RESULT", "It gives the result but not what was done to reach it.")))
    return Goal(   # Make a recommendation
        frozenset({"REC", "IS", "VA"}),
        rng.choice((f"recommend either {f.a} or {f.b} to {f.whom}, saying what the recommended one is and why it suits them",
                    f"advise {f.whom} on whether to {f.verb} {f.a} or {f.b}, with a reason and a word on what the better one is")),
        "do either of these",
        rng.choice((f"{f.advise} {f.a}, {f.what}, because it {f.va}.", f"{f.advise} {f.a}, {f.what}, because it {f.va} while {f.b} {f.vb}.")),
        (_false(f"{f.advise} {f.a}, {f.false_what}, because it {f.va} while {f.b} {f.vb}.", "REC VA VB", not_that),
         _false(f"{f.advise} {f.a}, {f.false_what}, because it {f.va}.", "REC VA", not_that),
         _false(f"{f.advise} {f.b}, {f.what}, because it {f.va}.", "VA", f"It exchanges the two: {sides}."),
         _half(f"{f.advise} {f.a}, because it {f.va}.", "REC VA", f"It never explains what {f.a} is."),
         _false(f"{f.advise} {f.b}, {f.what}, because it {f.va} while {f.a} {f.vb}.", "VA VB", f"It exchanges the two: {sides}."),
         _half(f"{f.advise} {f.a}, {f.what}, because, like {f.b}, it {f.each}.", "REC IS BOTH",
               f"The reason it gives is no reason to choose {f.a}, since it is equally true of {f.b}."),
         _half(f"{f.A}, {f.what}, {f.va}, whereas {f.b} {f.vb}; both {f.all}.", "IS VA VB BOTH", "It compares the two but recommends nothing."),
         _half(f"{f.advise} {f.a}, because it {f.va} while {f.b} {f.vb}; both {f.all}.", "REC VA VB BOTH", f"It never explains what {f.a} is.")))


# ------------------------------------------------------------------ building a question
# topic -> notes that the goal needs, for one goal and for two; notes that would blur the goal; what the notes may add
PLANS = {
    "Present a finding": (("AIM", "DID", "RESULT"), ("AIM", "DID", "RESULT", "BOTH"), ("CH", "WHY", "PAIR")),
    "Contrast two things": (("PAIR", "BOTH"), ("PAIR", "BOTH"), ()),
    "Show a similarity": (("PAIR", "BOTH"), ("PAIR", "BOTH"), ()),
    "Explain a reason": (("WHY", "BOTH", "CH", "DRIVE"), ("WHY", "BOTH"), ()),
    "Introduce something new": (("BOTH",), ("SZ", "SZV", "BOTH"), ()),
    "Specify a detail or amount": (("SZ", "SZV", "BOTH", "CH"), ("SZ", "SZV", "CH"), ()),
    "Make a recommendation": (("PAIR", "BOTH"), ("PAIR", "BOTH"), ()),
    "Show a change over time": (("CH", "BOTH"), ("CH", "DRIVE", "BOTH"), ()),
}
FALSE_WANTED = {"Easy": (0,), "Medium": (1, 2), "Hard": (1, 2)}


def _choose_notes(rng, topic, level) -> set:
    """Facts for the notes: those the goal needs, then others up to five notes, or six when Hard."""
    one, two, barred = PLANS[topic]
    chosen = {"IS", *(two if level == "Hard" else one)}
    room = (6 if level == "Hard" else 5) - len(chosen) - ("PAIR" in chosen)
    extra = [x for x in ("PAIR", "BOTH", "WHY", "CH", "SZ") if x not in chosen and x not in barred]
    for fact in rng.sample(extra, len(extra)):
        size = 2 if fact == "PAIR" else 1
        if size <= room:
            chosen.add(fact)
            room -= size
    if room and "SZ" in chosen:
        chosen.add("SZV")
    return chosen


def meets(goal: Goal, draft: Draft) -> bool:
    return draft.true and goal.need <= draft.states


def _label(f, goal: Goal, draft: Draft) -> Draft:
    """A true draft that does another job, with the reason why it is not the one wanted."""
    return replace(draft, why=f"It is true, but it {_tells(f, draft.states)}; it does not {goal.lack}.")


def _supported(draft: Draft, chosen) -> bool:
    have = set(chosen) | {"REC", "VAGUE"} | ({"VA", "VB"} if "PAIR" in chosen else set())
    return {NOTE_FOR.get(x, x) for x in draft.states} <= have


def _pick(rng, answer: str, drafts: list[Draft], level: str):
    """Four wrong options with the right mix of faults, so that the answer's place by length is a matter of chance."""
    false_wanted, above = rng.choice(FALSE_WANTED[level]), rng.randrange(5)
    best = None
    made, rest = [d for d in drafts if d.kind != "other"], [d for d in drafts if d.kind == "other"]
    sets = list(combinations(made + rng.sample(rest, min(len(rest), 5)), 4))
    for four in rng.sample(sets, min(len(sets), 60)):
        faults = {d.why for d in four}
        if len(faults) < 4 or len({d.text for d in four}) < 4:
            continue
        kinds = [d.kind for d in four]
        if level != "Easy" and ("false" not in kinds or kinds.count("other") > 1):   # near misses: at least three of the four
            continue
        cost = 2 * abs(kinds.count("false") - false_wanted) + (level == "Easy" and 2 * abs(kinds.count("half") - 2))
        cost += abs(sum(len(d.text) > len(answer) for d in four) - above)
        cost += sum(not 0.55 < len(d.text) / len(answer) < 1.7 for d in four)
        if best is None or cost < best[0]:
            best = cost, four
    return best and best[1]


def _build(rng, topic: str, level: str, scenarios) -> Item | None:
    f = _facts(rng, rng.choice(scenarios))
    chosen = _choose_notes(rng, topic, level)
    goal = (_two_goals if level == "Hard" else _one_goal)(rng, f, topic)
    drafts = [d for d in goal.wrong if _supported(d, chosen) and (level != "Easy" or d.true)]
    if level != "Hard":
        drafts += [_label(f, goal, d) for d in _true_drafts(rng, f, chosen)]
    drafts = [d for d in drafts if not meets(goal, d) and d.text != goal.answer]
    four = _pick(rng, goal.answer, drafts, level)
    if four is None:
        return None
    article = "An" if f.role[0] in "aeiou" else "A"
    stem = [f"{article} {f.role} has taken the following notes:", Bullets(_notes(rng, f, chosen)),
            f"The {f.role} wants to {goal.phrase}. Which choice most effectively uses relevant information from the notes "
            f"to accomplish this goal?"]
    return Item(stem, goal.answer, [(d.text, d.why) for d in four], _explain(f, topic, level), scenario=f.name)


def _explain(f, topic, level) -> str:
    one = {
        "Present a finding": "It states the result itself, not just the purpose of the work or the way it was done.",
        "Contrast two things": f"It sets the two side by side on the same point: {f.a} {f.va}, and {f.b} {f.vb}.",
        "Show a similarity": f"It names both and gives a feature that they share: both {f.all}.",
        "Explain a reason": f"It gives the fact together with its cause, which is that {f.cause}.",
        "Introduce something new": f"It says what kind of thing {f.a} is, which new readers need to know first.",
        "Specify a detail or amount": f"It gives the exact figure from the notes: {f.size}.",
        "Make a recommendation": f"It recommends {f.a} and supports this with a difference that matters to {f.whom}.",
        "Show a change over time": f"It gives the figures for both years, {f.v0} in {f.y0} and {f.v1} in {f.y1}, so the {f.move} can be seen.",
    }
    two = {
        "Present a finding": "It does both parts of the job: it says what was done and what the result was.",
        "Contrast two things": f"It does both parts of the job: it says what {f.a} is, and it sets the two side by side on the same point.",
        "Show a similarity": f"It does both parts of the job: the two are alike because both {f.all}, and they differ because "
                             f"{f.a} {f.va} while {f.b} {f.vb}.",
        "Explain a reason": f"It does both parts of the job: it says what {f.a} is, and it gives the cause, which is that {f.cause}.",
        "Introduce something new": f"It does both parts of the job: it says what {f.a} is, and it gives the exact figure.",
        "Specify a detail or amount": f"It gives both figures correctly, and the second is the one for {f.y1}, the later year.",
        "Make a recommendation": f"It recommends {f.a}, says what it is, and supports the choice with a difference that matters to {f.whom}.",
        "Show a change over time": f"It does both parts of the job: it gives the figures for both years and the cause of the {f.move}.",
    }
    return (two if level == "Hard" else one)[topic] + " Everything in it agrees with the notes."


def _make(topic: str, level: str) -> Template:
    scenarios = tuple(s for s in SCENARIOS if s.study or topic != "Present a finding")
    how = {"Easy": "every option true to the notes", "Medium": "some options misreport the notes", "Hard": "a goal with two parts"}[level]

    def build(rng, want):
        return _build(rng, topic, level, scenarios)

    return Template(f"rs_{topic.split()[-1].lower()}_{level.lower()}", topic, level, f"{topic}: {how}", build)


TEMPLATES = [_make(topic, level) for level in ("Easy", "Medium", "Hard") for topic in PLANS]
