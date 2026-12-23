"""Sentence completion: choose the word, or the pair of words, that the rest of the sentence calls for.

Every sentence contains its own clue, which fixes one end of one dimension of meaning. _completion_frames lists the words
that fit it, their opposites, and words that would suit the thing described but are about something else; the lexicon in
_completion_words gives their meanings, from which the explanations are written.

Easy    one blank; the clue says directly what the everyday word in the blank must mean.
Medium  one blank whose clue is a fact to be interpreted, with less common words; or two blanks, each with a plain clue.
Hard    two blanks whose logic has to be worked out: a clue is turned round ("hardly", "no more", "less than", "not that
        he was"), stands far from its blank, or serves both blanks, so that one depends on the other.
"""
from __future__ import annotations

import re

from ..core import Item, Template
from ._completion_frames import ONE_BLANK, TWO_BLANKS
from ._completion_words import ABOUT, WORDS, opposite

BLANK = "______"
WOMEN = ("Amara", "Lucía", "Mei", "Ingrid", "Farida", "Priya", "Noor", "Keiko", "Chidinma", "Elena")
MEN = ("Tomasz", "Kenji", "Omar", "Diego", "Kwame", "Henrik", "Arjun", "Mateo", "Rashid", "Bao")
# With two blanks, 0 is the right word, 1 its opposite and 2 a word on another subject. Three wrong pairs complete a
# square of right words and opposites, in which nothing marks out the answer; the last wrong pair is one of FIFTH.
SQUARE = ((0, 1), (1, 0), (1, 1))
FIFTH = ((2, 2), (2, 0), (2, 1), (0, 2), (1, 2))


# ------------------------------------------------------------------ reading the frames
ENDS = {}                  # word -> the ends of dimensions that it belongs to
for _end, _words in WORDS.items():
    for _w in _words:
        ENDS.setdefault(_w.text, []).append(_end)


def _shared_end(words, against) -> str:
    """The end that all these words belong to, when the others belong to its opposite."""
    return next(e for e in ENDS[words[0]] if all(e in ENDS[w] for w in words) and all(opposite(e) in ENDS[w] for w in against))


def _word(text: str, end: str):
    return next(w for w in WORDS[end] if w.text == text)


class Blank:
    """The words for one blank: the right ones, their opposites, and words on other subjects (in pairs, for one blank)."""

    def __init__(self, spec: str):
        fits, others = spec.split(" : ")
        self.right, self.against = (tuple(part.split(",")) for part in fits.split(" ~ "))
        self.end = _shared_end(self.right, self.against)
        self.pairs = tuple(tuple(pair.split("/")) for pair in others.split(", ")) if "/" in others else ()
        self.single = () if self.pairs else tuple(others.split(","))
        self.meaning = {w: _word(w, self.end) for w in self.right} | {w: _word(w, opposite(self.end)) for w in self.against}
        for a, b in self.pairs:
            end = _shared_end((a,), (b,))
            self.meaning |= {a: _word(a, end), b: _word(b, opposite(end))}
        self.meaning |= {w: _word(w, ENDS[w][-1]) for w in self.single}


class Frame:
    def __init__(self, line: str):
        self.name, *blanks, self.text = (part.strip() for part in line.split(" | "))
        self.blanks = [Blank(b) for b in blanks]


def _frames(text: str) -> tuple:
    return tuple(Frame(line) for line in text.strip().replace("\n    ", " ").splitlines())


def _write(rng, frame: Frame):
    """The finished sentence, its clues in order, and the words that turn a clue round, by blank number."""
    text = re.sub(r"\[([^\]]+)\]", lambda m: rng.choice(m[1].split("|")), frame.text)
    text = text.replace("%F", rng.choice(WOMEN)).replace("%M", rng.choice(MEN))
    turns = {int(n or 1): word for n, word in re.findall(r"\{(\d?)\^([^}]+)\}", text)}
    text = re.sub(r"\{(?:\d?\^)?([^}]+)\}", r"\1", text)
    clues = [re.sub(r"^(and|but) ", "", clue) for clue in re.findall(r"<([^>]+)>", text)]
    return re.sub(r"[<>]", "", text).replace("@", BLANK), clues, turns


# ------------------------------------------------------------------ explaining
def _why_right(word, clue, turn) -> str:
    if turn:
        return f'"{turn[0].upper() + turn[1:]}" turns the meaning round, so the word has to go against the clue "{clue}". ' \
               f'It must mean "{word.meaning}", which is "{word.text}".'
    return f'The clue is "{clue}". It calls for a word that means "{word.meaning}", which is "{word.text}".'


def _why_wrong(word, blank, clue, turn) -> str:
    """One clause, without the full stop."""
    says = f'"{word.text}" means "{word.meaning}"'
    if word.group + word.end != opposite(blank.end):
        return f'{says}, but the clue "{clue}" is about {ABOUT[blank.end[:-1]]}'
    if turn:
        return f'{says}, which agrees with "{clue}", but "{turn}" calls for the opposite'
    return f'{says}, the opposite of what "{clue}" shows'


# ------------------------------------------------------------------ building
def _one_blank(rng, frame: Frame) -> Item:
    stem, clues, turns = _write(rng, frame)
    blank, clue, turn = frame.blanks[0], clues[0], turns.get(1)
    right = blank.meaning[rng.choice(blank.right)]
    pair, other = rng.sample(blank.pairs, 2)
    wrong = [blank.meaning[w] for w in (rng.choice(blank.against), *pair, rng.choice(other))]
    return Item([stem], right.text, [(w.text, f"{_why_wrong(w, blank, clue, turn)}.") for w in wrong],
                _why_right(right, clue, turn), scenario=frame.name)


def _two_blanks(rng, frame: Frame) -> Item:
    stem, clues, turns = _write(rng, frame)
    clues = clues * 2 if len(clues) == 1 else clues
    taken, picked = set(), []
    for blank in frame.blanks:
        row = []
        for words in (blank.right, blank.against, blank.single):
            row.append(blank.meaning[rng.choice([w for w in words if w not in taken])])
            taken.add(row[-1].text)
        picked.append(row)
    first, second = picked
    wrong = []
    for i, j in (*SQUARE, rng.choice(FIFTH)):
        faults = [_why_wrong(row[k], blank, clue, turns.get(n))
                  for n, (row, k, blank, clue) in enumerate(((first, i, frame.blanks[0], clues[0]), (second, j, frame.blanks[1], clues[1])), 1) if k]
        lead = "Neither word fits: " if len(faults) == 2 else "The second word does not fit: " if i == 0 else "The first word does not fit: "
        wrong.append((f"{first[i].text} … {second[j].text}", lead + "; ".join(faults) + "."))
    explanation = f"First blank: {_why_right(first[0], clues[0], turns.get(1))} Second blank: {_why_right(second[0], clues[1], turns.get(2))}"
    return Item([stem], f"{first[0].text} … {second[0].text}", wrong, explanation, scenario=frame.name)


def _make(topic: str, level: str, kind: str, text: str, blanks: int) -> Template:
    frames = _frames(text)
    build_one = _one_blank if blanks == 1 else _two_blanks

    def build(rng, want):
        return build_one(rng, rng.choice(frames))

    count = "one blank" if blanks == 1 else "two blanks"
    about = f", about {kind}" if kind in ("people", "things") else ""
    return Template(f"sc_{topic.split()[0].lower()}_{level.lower()}_{kind}", topic, level, f"{topic}: {count}{about}", build)


TEMPLATES = [_make(*key, text, blanks) for blanks, table in ((1, ONE_BLANK), (2, TWO_BLANKS)) for key, text in table.items()]
FRAMES = {key: _frames(text) for table in (ONE_BLANK, TWO_BLANKS) for key, text in table.items()}   # for the tests
