"""What the two grammar formats share: sentence frames with slots, and the reading of their small notation.

A frame is a sentence proven correct, written once with slots, plus the named mistakes that can be put into it.
Its words never come from a global pool: every slot lists only words that fit that one sentence.

    {who}              a slot, filled from the frame's own list: {"who": "Ana|Ravi"}
    {thing} {verb}     slots that go together: {"thing,verb": "soup/smells|shoes/smell"}
    {report~reports}   the form for the number drawn for this question, singular first
    {has^have}         the form for the other number: the usual way to make an agreement error
    `word`             a word quoted in a reason, printed as “word”
    [is=>are|why]      in sentence correction, a place that can go wrong; more mistakes at the same place are joined by //
"""
from __future__ import annotations

import itertools
import re
from dataclasses import dataclass

TOPICS = {
    "agreement": "Subject–verb agreement",
    "tense": "Verb tense and form",
    "pronouns": "Pronouns",
    "parallelism": "Parallelism",
    "modifiers": "Modifiers",
    "comparisons": "Comparisons",
    "idiom": "Idiom and prepositions",
    "words": "Word choice",
    "adverbs": "Adjectives and adverbs",
    "structure": "Sentence structure",
    "concision": "Concision",
    "conditionals": "Conditionals",
}
MISTAKES = {  # reasons that many sentences share
    "perfect": "A period that began in the past and lasts up to now takes the present perfect.",
    "double": "The comparative is formed once, so `more` must not be added.",
    "than": "`Then` refers to time; a comparison needs `than`.",
    "fewer": "`Less` is used for amounts; things that can be counted take `fewer`.",
    "adverb": "The word describes a verb, so the adverb is needed, not the adjective.",
    "its": "`It's` means `it is` or `it has`; the possessive is `its`.",
    "whose": "`Who's` means `who is` or `who has`; the possessive is `whose`.",
    "people": "`Which` is used for things; people are referred to with `who`.",
    "question": "This is an indirect question, so it has the word order of a statement.",
    "butalso": "`Not only` is paired with `but also`, not with `and also`.",
    "lie": "`Lay` means `put down` and needs an object; the verb for resting somewhere is `lie`.",
    "affect": "`Effect` as a verb means `bring about`; the verb for `have an influence on` is `affect`.",
}
_SPOT = re.compile(r"\[([^\[\]]*?)=>([^\[\]]*)\]")
_NUMBER = re.compile(r"\{([^{}~^]*)([~^])([^{}~^]*)\}")
_SLOT = re.compile(r"\{(\w+)\}")
_QUOTED = re.compile(r"`([^`]+)`")


@dataclass(frozen=True)
class Group:
    """The frames behind one question template: one topic at one level."""

    topic: str        # a key of TOPICS
    level: str
    description: str
    frames: tuple

    @property
    def id(self) -> str:
        return f"{self.topic}_{self.level.lower()}"


def _choices(slots: dict) -> list[list[dict]]:
    """For each slot, or set of linked slots, the values it can take."""
    result = []
    for names, values in slots.items():
        names = names.split(",")
        rows = [value.split("/") if len(names) > 1 else [value] for value in values.split("|")]
        if any(len(row) != len(names) for row in rows):
            raise ValueError(f"Linked slots {names} do not line up: {values}")
        result.append([dict(zip(names, row)) for row in rows])
    return result


def draw(rng, slots: dict) -> tuple[dict, bool]:
    """Random values for the slots, and whether the subject is plural."""
    values = {}
    for options in _choices(slots):
        values |= rng.choice(options)
    return values, rng.random() < 0.5


def every_draw(slots: dict):
    """All that draw() can return. The tests use it to look at every version of a frame."""
    for combination in itertools.product(*_choices(slots)):
        values = {name: value for part in combination for name, value in part.items()}
        yield values, False
        yield values, True


def fill(text: str, values: dict, plural: bool) -> str:
    """The text with its slots, number forms and quotation marks in place."""
    text = _SLOT.sub(lambda m: values[m[1]], text)
    text = _NUMBER.sub(lambda m: m[3] if plural == (m[2] == "~") else m[1], text)
    return _QUOTED.sub(r"“\1”", text)


def corrected(marked: str) -> str:
    """The right version, without the notes on what can go wrong in it."""
    return _SPOT.sub(lambda m: m[1], marked)


def versions(marked: str) -> list[tuple[str, str, frozenset]]:
    """All versions with one or two mistakes: the text, why it is wrong, and which places are wrong."""
    spots = list(_SPOT.finditer(marked))
    mistakes = [[mistake.split("|") for mistake in spot[2].split("//")] for spot in spots]
    result = []
    for places in [*itertools.combinations(range(len(spots)), 1), *itertools.combinations(range(len(spots)), 2)]:
        for chosen in itertools.product(*(mistakes[place] for place in places)):
            forms = dict(zip(places, chosen))
            text, end = "", 0
            for n, spot in enumerate(spots):
                text += marked[end:spot.start()] + (forms[n][0] if n in forms else spot[1])
                end = spot.end()
            whys = dict.fromkeys(MISTAKES.get(why, why) for _, why in chosen)
            result.append((text + marked[end:], " ".join(whys), frozenset(places)))
    return result


def sentence(text: str) -> str:
    return text[:1].upper() + text[1:]
