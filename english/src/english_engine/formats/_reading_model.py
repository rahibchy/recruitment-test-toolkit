"""How a reading subject is written down, and how one draw of it becomes a passage.

A subject is a small world with a few things that can turn out differently (its axes). Each axis lists its possible
settings, and each setting is a dictionary of wording. The passage, the statements about it, the questions and the reasons
all use that wording through {slots}, so when the drawn setting changes, so do the right answers.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

STRUCTURES = {
    "study": "a study and its limits",
    "process": "a process, its causes and its conditions",
    "comparison": "two methods compared",
    "problem": "a problem, a fix and an unexpected result",
    "belief": "a common belief corrected",
    "decision": "a decision and its trade-offs",
    "change": "a change over time",
}


@dataclass(frozen=True)
class Fact:
    """Something the passage says in sentence `at`."""

    at: str
    claim: str                 # the fact in other words, used as an option
    says: str                  # what the passage says, as a clause that can follow "the passage says that"
    flip: str = ""             # an axis: the claim under any other setting of it is false
    false: tuple = ()          # further false versions: (statement, kind), kinds as in WHY


@dataclass(frozen=True)
class Ask:
    """A pointed question about a detail in sentence `at`."""

    at: str
    question: str
    answer: str
    says: str
    wrong: tuple               # (option, reason or kind)


@dataclass(frozen=True)
class Word:
    """A word that every wording of sentence `at` contains once."""

    at: str
    word: str
    meaning: str
    here: str                  # a clause: what the word is doing in this sentence
    wrong: tuple               # other meanings; one starting with ~ only suits the sentence


@dataclass(frozen=True)
class Purpose:
    at: str
    what: str                  # follows "The author", such as "mentions the dry summer"
    answer: str                # follows "in order to"
    because: str
    wrong: tuple


@dataclass(frozen=True)
class Tone:
    target: str                # follows "The author's attitude towards"
    stance: str                # a key of STANCES in reading_comprehension, or a slot that holds one
    shown: str                 # follows "the author", such as "calls the result useful but wants more evidence"
    first: str                 # two statements for the harder question, and whether the author accepts each
    second: str
    accepts: tuple = (True, False)
    views: tuple = ()          # the attitude in a longer phrase, then four that miss it


@dataclass(frozen=True)
class Subject:
    id: str
    structure: str
    axes: dict                 # name -> list of settings, each a dict of slot wording
    text: tuple                # (key, wording, wording, ...); a key ending in ? is left out of the short passage
    facts: tuple
    unsaid: tuple              # (statement the passage does not make, why it is not supported)
    asks: tuple                # an easier and a harder pointed question
    # An inference or a wrong option may end with the key of an optional sentence that it depends on.
    infer: tuple               # (inference, why it follows): one step, then two steps
    not_inferred: tuple        # (statement, reason), from plainly wrong to nearly right
    main: tuple                # wordings of the main idea
    not_main: tuple            # (statement, reason), from plainly wrong to nearly right
    words: tuple               # an easier and a harder word
    purposes: tuple            # an easier and a harder one
    tone: Tone
    joint: Ask                 # a question that is answered only by putting two statements together

    def keys(self, short: bool) -> list[str]:
        return [key.rstrip("?") for key, *_ in self.text if not (short and key.endswith("?"))]


WHY = {
    "reverse": "The passage says the opposite: {says}.",
    "far": "This goes further than the passage, which says only that {says}.",
    "mix": "This mixes up two parts of the passage, which says that {says}.",
    "not": "This is not what the passage says: {says}.",
}
CLOSE = ("far", "mix")


def why(reason: str, says: str) -> str:
    """A reason in full: either as written, or one of the WHY patterns completed with what the passage says."""
    return WHY[reason].format(says=says) if reason in WHY else reason


def fill(text: str, world: dict) -> str:
    """Put the drawn wording into the slots. {Slot} starts with a capital; slots may contain slots."""
    def swap(found):
        name = found[1]
        if name in world:
            return fill(world[name], world)
        value = fill(world[name[0].lower() + name[1:]], world)
        return value[0].upper() + value[1:]

    return re.sub(r"\{(\w+)\}", swap, text)


def draw_settings(rng, subject: Subject) -> dict:
    return {axis: rng.randrange(len(settings)) for axis, settings in subject.axes.items()}


def world_of(subject: Subject, settings: dict) -> dict:
    world = {}
    for axis, n in settings.items():
        world.update(subject.axes[axis][n])
    return world


def write_passage(rng, subject: Subject, world: dict, short: bool, needed: str = "", most: int = 185) -> dict[str, str]:
    """Sentence key -> sentence, in reading order. The short passage has only the sentences that every version needs; the
    full one adds the `needed` sentence and then as many of the others as fit into `most` words."""
    written = {key.rstrip("?"): fill(rng.choice(wordings), world) for key, *wordings in subject.text}
    extra = [key[:-1] for key, *_ in subject.text if key.endswith("?")]
    keep = {key for key in written if key not in extra or key == needed}
    if not short:
        for key in rng.sample(extra, len(extra)):
            if sum(len(written[k].split()) for k in keep | {key}) <= most:
                keep.add(key)
    return {key: sentence for key, sentence in written.items() if key in keep}


def true_claims(subject: Subject, settings: dict, present) -> list[tuple]:
    """(number of the fact, statement, what the passage says) for every fact whose sentence is present."""
    world = world_of(subject, settings)
    return [(n, fill(f.claim, world), fill(f.says, world)) for n, f in enumerate(subject.facts) if f.at in present]


def false_claims(subject: Subject, settings: dict, present) -> list[tuple]:
    """(number of the fact or -1, statement, reason, whether it is a near miss)."""
    world = world_of(subject, settings)
    found = []
    for n, fact in enumerate(subject.facts):
        if fact.at not in present:
            continue
        says = fill(fact.says, world)
        if fact.flip:
            for other in range(len(subject.axes[fact.flip])):
                if other != settings[fact.flip]:
                    elsewhere = world_of(subject, {**settings, fact.flip: other})
                    found.append((n, fill(fact.claim, elsewhere), why("not", says), False))
        for statement, kind in fact.false:
            found.append((n, fill(statement, world), why(kind, says), kind in CLOSE))
    found += [(-1, fill(statement, world), fill(reason, world), False) for statement, reason in subject.unsaid]
    return found
