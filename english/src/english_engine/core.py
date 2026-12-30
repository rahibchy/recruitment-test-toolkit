"""What a question template is, and how templates become a balanced list of questions.

This file is the same in the english and reasoning packages, so that each can be installed alone.
"""
from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field

LABELS = "ABCDE"
DIFFICULTIES = ("Easy", "Medium", "Hard")
TRIES = 400            # draws without anything new before a template counts as used up
TRIES_FOR_FRESH = 40   # draws spent on avoiding a scenario that this list already uses
TRIES_TO_COMPARE = 6   # draws after which the least used scenario seen so far is good enough
TRIES_FOR_LETTER = 25  # draws spent on getting the wanted answer letter when the order is fixed


# ------------------------------------------------------------------ writing questions
@dataclass(frozen=True)
class Bullets:
    items: list  # each a string or a list of runs


@dataclass(frozen=True)
class Condition:
    text: object  # a paragraph set in from the margin, such as a rule of a puzzle


@dataclass(frozen=True)
class Table:
    rows: list  # rows of strings; the first is the header


@dataclass
class Item:
    """What a template hands back. Text is a string, or a list of runs such as
    [{"text": "has begun", "underline": True}]."""

    stem: list                 # text, Bullets, Condition and Table, in order
    answer: object             # text of the correct option
    wrong: list                # (text, why it is wrong): four, or more to choose from
    explanation: str           # why the answer is right
    scenario: str = ""         # what the question is about; a list avoids using one twice
    position: int | None = None  # fixed order only: place of the answer, 0 to 4, among `wrong` as listed
    layout: str = "list"       # "inline" when the options are marked inside the sentence itself


@dataclass(frozen=True)
class Template:
    id: str
    topic: str
    difficulty: str
    description: str
    build: Callable            # build(rng, want) -> Item, or None if this draw does not work out


def template(id: str, topic: str, difficulty: str, description: str):
    """Mark a function build(rng, want) as a question template. `want` is the answer position (0 to 4)
    the list would like next; only templates with a fixed option order need to look at it."""
    if difficulty not in DIFFICULTIES:
        raise ValueError(f"{id}: difficulty must be one of {', '.join(DIFFICULTIES)}")

    def wrap(build):
        return Template(id, topic, difficulty, description, build)

    return wrap


@dataclass
class Format:
    """One type of question, such as sentence correction."""

    id: str                    # also the "type" of its questions
    name: str
    prefix: str                # starts the question IDs
    templates: list = field(default_factory=list)


def runs(text) -> list[dict]:
    return [{"text": text}] if isinstance(text, str) else [dict(run) for run in text]


def plain(text) -> str:
    return "".join(run["text"] for run in runs(text))


# ------------------------------------------------------------------ one question
def _block(part) -> dict:
    if isinstance(part, Bullets):
        return {"type": "bullets", "items": [runs(item) for item in part.items]}
    if isinstance(part, Table):
        return {"type": "table", "rows": [[str(cell) for cell in row] for row in part.rows], "header_rows": 1}
    if isinstance(part, Condition):
        return {"type": "paragraph", "runs": runs(part.text), "indent": True}
    return {"type": "paragraph", "runs": runs(part), "indent": False}


def _finish(form: Format, source: str, t: Template, item: Item, place: int, rng: random.Random) -> dict | None:
    """The question in the shared format, with the answer at `place`; None if options repeat."""
    fixed = item.position is not None
    wrong = list(item.wrong)
    if len(wrong) < 4:
        return None
    if not fixed:
        wrong = rng.sample(wrong, 4)
    options = [(text, why) for text, why in wrong]
    options.insert(place, (item.answer, None))
    texts = [" ".join(plain(text).split()).casefold() for text, _ in options]
    if len(options) != 5 or not all(texts) or (item.layout == "list" and len(set(texts)) < 5):
        return None
    stem = [_block(part) for part in item.stem]
    mark = json.dumps([t.id, stem, sorted(texts), texts[place]], sort_keys=True, ensure_ascii=False)
    question = {
        "id": f"{form.prefix}-{hashlib.sha256(mark.encode()).hexdigest()[:8].upper()}",
        "type": form.id,
        "topic": t.topic,
        "template": t.id,
        "difficulty": t.difficulty,
        "stem": stem,
        "options": [{"label": label, "runs": runs(text)} for label, (text, _) in zip(LABELS, options)],
        "options_layout": item.layout,
        "key": LABELS[place],
        "explanation": item.explanation,
        "wrong_reasons": {label: why for label, (_, why) in zip(LABELS, options) if why},
        "images": {},
        "source": source,
    }
    if fixed:
        question["fixed_order"] = True
    return question


# ------------------------------------------------------------------ a list of questions
def catalogue(form: Format) -> list[dict]:
    return [{"type": form.id, "template": t.id, "topic": t.topic, "difficulty": t.difficulty, "description": t.description}
            for t in form.templates]


def generate(form: Format, source: str, counts, *, topics=None, seed=None, exclude=(), on_progress=None) -> list[dict]:
    counts = _check_counts(counts)
    pool = _check_topics(form, topics)
    rng = random.Random(seed)
    taken = {exclude} if isinstance(exclude, str) else set(exclude)
    total = sum(counts.values())
    topic_use, template_use, scenarios, letters = Counter(), Counter(), Counter(), Counter()
    met = {t.id: set() for t in pool}  # template -> the scenarios it has shown so far
    result = []
    for level in DIFFICULTIES:
        templates = [t for t in pool if t.difficulty == level]
        made = []
        while len(made) < counts[level] and templates:
            fewest = min((topic_use[t.topic], template_use[t.id]) for t in templates)
            t = rng.choice([t for t in templates if (topic_use[t.topic], template_use[t.id]) == fewest])
            found = _draw(form, source, t, rng, taken, scenarios, letters, met[t.id])
            if found and scenarios[found[1]]:  # its scenarios are used up: another template may have a new one
                for other in sorted(templates, key=lambda o: (topic_use[o.topic], template_use[o.id])):
                    fresh = _draw(form, source, other, rng, taken, scenarios, letters, met[other.id])
                    if fresh and not scenarios[fresh[1]]:
                        t, found = other, fresh
                        break
            if found is None:
                templates.remove(t)
                continue
            question, scenario = found
            taken.add(question["id"])
            topic_use[t.topic] += 1
            template_use[t.id] += 1
            letters[question["key"]] += 1
            if scenario:
                scenarios[scenario] += 1
            made.append(question)
            if on_progress:
                on_progress(len(result) + len(made), total)
        if len(made) < counts[level]:
            chosen = "all topics together" if topics is None else "; ".join(dict.fromkeys(t.topic for t in pool))
            raise ValueError(f"Only {len(made)} different {level} questions could be made for {chosen}, and "
                             f"{counts[level]} were asked for. Ask for fewer, or allow more topics.")
        result += _spread(made, rng)
    return result


def _draw(form, source, t: Template, rng, taken: set, scenarios: Counter, letters: Counter, met: set):
    """A new question from one template: with a scenario and an answer letter used as little as
    possible so far. Returns (question, scenario), or None when the template has nothing new."""
    want = min(range(5), key=lambda i: (letters[LABELS[i]], rng.random()))
    best = None
    for n in range(TRIES):
        if best and n >= TRIES_FOR_FRESH:
            break
        item = t.build(rng, want)
        if item is None:
            continue
        place = want if item.position is None else item.position
        question = _finish(form, source, t, item, place, rng)
        if question is None or question["id"] in taken:
            continue
        met.add(item.scenario)
        off_letter = place != want and n < TRIES_FOR_LETTER
        cost = (scenarios[item.scenario] if item.scenario else 0, place != want)
        if best is None or cost < best[0]:
            best = cost, question, item.scenario
        least = 0 if n < TRIES_TO_COMPARE else min(scenarios[s] for s in met)
        if cost[0] <= least and not off_letter:
            break
    return best and best[1:]


def _check_counts(counts) -> dict:
    try:
        counts = dict(counts)
    except (TypeError, ValueError):
        raise ValueError('Give the counts as a dictionary, such as {"Easy": 6, "Medium": 10, "Hard": 4}.') from None
    for level, n in counts.items():
        if level not in DIFFICULTIES:
            raise ValueError(f"Unknown difficulty {level!r}. Use Easy, Medium or Hard.")
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            raise ValueError(f"The number of {level} questions must be a whole number, 0 or more (got {n!r}).")
    return {level: counts.get(level, 0) for level in DIFFICULTIES}


def _check_topics(form: Format, topics) -> list[Template]:
    if topics is None:
        return list(form.templates)
    wanted = [topics] if isinstance(topics, str) else list(topics)
    known = dict.fromkeys(t.topic for t in form.templates)
    if unknown := [t for t in wanted if t not in known]:
        raise ValueError(f"Unknown topic: {', '.join(map(str, unknown))}. The topics are: {'; '.join(known)}.")
    if not wanted:
        raise ValueError("Choose at least one topic, or leave topics out to use all of them.")
    return [t for t in form.templates if t.topic in wanted]


def _spread(questions: list[dict], rng) -> list[dict]:
    """Shuffle, keeping neighbours apart in topic and answer letter where possible."""
    left = questions[:]
    rng.shuffle(left)
    order = []
    while left:
        def clash(q):
            near = order[-2:]
            repeats = len(near) == 2 and all(p["key"] == q["key"] for p in near)
            return 2 * repeats + any(p["topic"] == q["topic"] for p in order[-1:])
        pick = min(range(len(left)), key=lambda i: clash(left[i]))
        order.append(left.pop(pick))
    return order
