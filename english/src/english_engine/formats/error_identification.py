"""Error identification: four underlined parts of a sentence, one of which may be wrong, and "No error".

Each question starts from a correct sentence in _grammar_errors.py. The sentence marks one place where a named mistake can
be made and three to six other places that look suspicious but are right. A question underlines the place of the mistake and
three of the others, and then either makes the mistake or, for "No error", leaves the sentence alone. So there is never more
than one mistake, and the words that prove it are never underlined themselves, which would allow a second way to mend it.

Easy: the words that must match stand together and the rule is a familiar one.
Medium: a phrase comes between them, or the rule is one that people often miss.
Hard: long interruptions, turned-round word order, or a sentence that has to be read to its end.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from ..core import Item, Template, template
from . import _grammar_errors, _grammar_errors_words
from ._grammar import TOPICS, Group, draw, fill, sentence
from ._grammar_errors_late import late_version

NO_ERROR = "No error"
ANY = 4  # the place of "No error"
_PART = re.compile(r"\[(!?)([^\[\]|]*)\|?([^\[\]]*)\]")


@dataclass(frozen=True)
class Part:
    """A place that can be underlined."""

    text: str           # the correct words
    reason: str         # why they are correct
    bad: tuple = ()     # the wrong forms, if this is the place of the mistake


@dataclass(frozen=True)
class Frame:
    name: str           # what the sentence is about
    slots: dict
    text: str           # [words|why they are right] marks a part, and [!right=>wrong//wrong] the place of the mistake
    anchor: str         # words outside the underlining that prove the mistake
    rule: str           # why the right form is right

    def parts(self, values, plural) -> list:
        """The filled sentence as plain strings and Parts, in order."""
        pieces, end, text = [], 0, fill(self.text, values, plural)
        for m in _PART.finditer(text):
            pieces.append(text[end:m.start()])
            right, _, wrong = m[2].partition("=>")
            pieces.append(Part(right, fill(self.rule, values, plural), tuple(wrong.split("//"))) if m[1] else Part(right, m[3]))
            end = m.end()
        return [*pieces, text[end:]]


def places(frame: Frame) -> tuple[int, int]:
    """How many parts come before the place of the mistake, and how many after it."""
    marks = [bool(m[1]) for m in _PART.finditer(frame.text)]
    return marks.index(True), len(marks) - marks.index(True) - 1


def make(frame: Frame, name: str, values: dict, plural: bool, chosen: list[int], bad: str | None) -> Item:
    """The question with the parts at `chosen` underlined, and the mistake made if `bad` is given."""
    pieces = frame.parts(values, plural)
    shown, stem, options = [], [], []
    for n, piece in enumerate(pieces):
        if not isinstance(piece, Part):
            text, part = piece, None
        else:
            text, part = (bad if piece.bad and bad else piece.text), (piece if n in chosen else None)
        if not any(shown):
            text = sentence(text)
        shown.append(text)
        if part:
            stem += [{"text": f"({'ABCD'[len(options)]})\u00a0", "bold": True}, {"text": text, "underline": True}]
            options.append((text, part))
        elif text:
            stem.append({"text": text})
    stem += [{"text": " "}, {"text": "(E)\u00a0", "bold": True}, {"text": NO_ERROR, "underline": True}]

    target = next(i for i, (_, part) in enumerate(options) if part.bad)
    wrong = [(text, sentence(part.reason)) for i, (text, part) in enumerate(options) if bad is None or i != target]
    rule = sentence(options[target][1].reason)
    if bad is None:
        return Item([stem], NO_ERROR, wrong, f"The sentence is correct as it stands. {rule}", frame.name, ANY, "inline")
    right = next(p.text for p in pieces if isinstance(p, Part) and p.bad)
    if target == 0 and stem[0].get("bold"):
        right = sentence(right)
    corrected = sentence("".join(p.text if isinstance(p, Part) else p for p in pieces))
    wrong.append((NO_ERROR, f"The sentence does contain a mistake: “{options[target][0]}” should be “{right}”."))
    explanation = f"The mistake is in {name}: “{options[target][0]}” should be “{right}”. {rule} Corrected: {corrected}"
    return Item([stem], options[target][0], wrong, explanation, frame.name, target, "inline")




def frames_of(group: Group) -> list[Frame]:
    """The sentences of a group, each also in its turned-round version if it has one."""
    frames = []
    for name, slots, text, anchor, rule in group.frames:
        frames.append(Frame(name, slots, text, anchor, rule))
        if late := late_version(name, anchor):
            frames.append(Frame(name, slots, *late, rule))
    return frames


def _template(group: Group) -> Template:
    frames = frames_of(group)

    @template(f"error_{group.id}", TOPICS[group.topic], group.level, group.description)
    def build(rng, want):
        fits = [f for f in frames if want == ANY or (places(f)[0] >= want and places(f)[1] >= 3 - want)]
        frame = rng.choice(fits or frames)
        before, after = places(frame)
        first = want if fits and want != ANY else rng.randint(max(0, 3 - after), min(3, before))
        values, plural = draw(rng, frame.slots)
        pieces = frame.parts(values, plural)
        marked = [n for n, piece in enumerate(pieces) if isinstance(piece, Part)]
        target = marked[before]
        chosen = [*rng.sample(marked[:before], first), target, *rng.sample(marked[before + 1:], 3 - first)]
        bad = None if want == ANY else rng.choice(pieces[target].bad)
        return make(frame, TOPICS[group.topic][0].lower() + TOPICS[group.topic][1:], values, plural, chosen, bad)

    return build


GROUPS = (*_grammar_errors.GROUPS, *_grammar_errors_words.GROUPS)
TEMPLATES = [_template(group) for group in GROUPS]
