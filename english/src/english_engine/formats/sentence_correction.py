"""Sentence correction: a sentence with an underlined part and five versions of that part, the first being the original.

The sentences are in _grammar_options.py and _grammar_options_style.py. Each has a gap, one version that is right, and the
mistakes that can be made in it, every one with the rule it breaks. A question shows the sentence either with the right version,
so that nothing needs changing, or with a wrong one. Every other version contains a mistake, so there is one right answer.
The wrong versions share mistakes and right forms with each other, so the answer cannot be found by comparing the options alone.

Easy: one familiar rule, and the word that decides stands next to the underlined part or inside it.
Medium: a longer part with two or three places to check. Some versions mend the mistake in the original and make another.
Hard: a long sentence and a long underlined part in which two rules meet, such as a parallel pair and a comparison. The word that
decides is far off, and each wrong version reads well until it is checked against the whole sentence.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..core import Item, Template, template
from . import _grammar_options, _grammar_options_style
from ._grammar import TOPICS, Group, corrected, draw, fill, sentence, versions

GAP = "___"


@dataclass(frozen=True)
class Frame:
    name: str       # what the sentence is about
    slots: dict
    text: str       # the sentence, with GAP for the underlined part
    marked: str     # the right version, with the places where it can go wrong
    rule: str       # why the right version is right
    listed: tuple = ()  # or the wrong versions in full: "version|why it is wrong"

    @property
    def right(self) -> str:
        return corrected(self.marked)

    @property
    def wrong(self) -> list[tuple[str, str, frozenset]]:
        """The wrong versions: text, reason, and the places that are wrong, by number."""
        listed = [(*version.split("|"), frozenset([-n])) for n, version in enumerate(self.listed, 1)]
        return versions(self.marked) + listed


def make(frame: Frame, values: dict, plural: bool, wrong: list, position: int) -> Item:
    """The question with these four wrong versions in this order, and the right one at `position`."""
    before, after = fill(frame.text, values, plural).split(GAP)
    right = fill(frame.right, values, plural)
    wrong = [(fill(text, values, plural), sentence(fill(why, values, plural))) for text, why, _ in wrong]
    shown = right if position == 0 else wrong[0][0]
    stem = [{"text": before}, {"text": shown, "underline": True}, {"text": after}]
    rule = sentence(fill(frame.rule, values, plural))
    if position == 0:
        explanation = f"The sentence is correct as it stands. {rule}"
    else:
        explanation = f"{rule} Corrected: {before}{right}{after}"
    return Item([[run for run in stem if run["text"]]], right, wrong, explanation, frame.name, position)


def pick(rng, wrong: list) -> list:
    """Four wrong versions. Where the sentence allows it, two or more mend what is wrong in the first and break something else."""
    first, *rest = rng.sample(wrong, len(wrong))
    mended = [version for version in rest if not version[2] & first[2]][:2]
    others = [version for version in rest if version not in mended]
    chosen = mended + others[:3 - len(mended)]
    return [first, *rng.sample(chosen, 3)]


def _template(group: Group) -> Template:
    frames = [Frame(*frame) for frame in group.frames]
    wrong = {frame.name: frame.wrong for frame in frames}

    @template(group.id, TOPICS[group.topic], group.level, group.description)
    def build(rng, want):
        frame = rng.choice(frames)
        values, plural = draw(rng, frame.slots)
        return make(frame, values, plural, pick(rng, wrong[frame.name]), want)

    return build


GROUPS = (*_grammar_options.GROUPS, *_grammar_options_style.GROUPS)
TEMPLATES = [_template(group) for group in GROUPS]
