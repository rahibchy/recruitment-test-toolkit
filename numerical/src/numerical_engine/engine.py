"""catalogue() and generate(): the two functions other programs need."""
from __future__ import annotations

import random
from collections import Counter

from .drafting import DIFFICULTIES, LABELS, Draft, Table, Template, answer_is_clean, choose_options
from .templates import TEMPLATES
from .text import Money

SOURCE = "numerical-engine"
TRIES = 1500           # draws without anything new before a template counts as used up
TRIES_FOR_LETTERS = 25  # draws spent on giving one question a choice of answer letters


def catalogue() -> list[dict]:
    """One entry per template: template, topic, difficulty and description."""
    return [{"template": t.id, "topic": t.topic, "difficulty": t.difficulty, "description": t.description}
            for t in TEMPLATES]


def build(template: Template, rng: random.Random, money: Money) -> dict | None:
    """Draw numbers once and return the finished question, or None if they do not work out."""
    draft = Draft(template.id, money)
    raw = template.build(rng, draft)
    if raw is None or not answer_is_clean(raw):
        return None
    options = choose_options(raw, draft)
    if options is None:
        return None
    texts, key, wrong_reasons = options
    stem = [{"type": "table", "rows": [list(row) for row in part.rows], "header_rows": 1}
            if isinstance(part, Table)
            else {"type": "paragraph", "runs": [{"text": part}], "indent": False}
            for part in raw.stem]
    return {
        "id": draft.question_id,
        "type": "numerical",
        "topic": template.topic,
        "template": template.id,
        "difficulty": template.difficulty,
        "stem": stem,
        "options": [{"label": label, "runs": [{"text": text}]} for label, text in zip(LABELS, texts)],
        "options_layout": "list",
        "key": key,
        "explanation": raw.working,
        "wrong_reasons": wrong_reasons,
        "images": {},
        "source": SOURCE,
    }


def generate(counts, *, topics=None, seed=None, exclude=(), on_progress=None, currency="$") -> list[dict]:
    """Make a list of different questions, Easy first, then Medium, then Hard.

    counts       how many of each difficulty, e.g. {"Easy": 6, "Medium": 10, "Hard": 4}
    topics       use only these topics (names as in catalogue()); None means all of them
    seed         the same seed and arguments give the same questions; None picks one at random
    exclude      IDs that must not come back
    on_progress  called as on_progress(done, total) after each question
    currency     "$", "€", "Tk", "USD", or a pattern such as "{} kr"

    Raises ValueError when the request cannot be met.
    """
    counts = _check_counts(counts)
    pool = _check_topics(topics)
    money = Money(currency)
    rng = random.Random(seed)
    taken = {exclude} if isinstance(exclude, str) else set(exclude)
    total = sum(counts.values())
    topic_use, template_use = Counter(), Counter()
    slots = []                 # one per question: {answer letter: candidate}

    for level in DIFFICULTIES:
        wanted = counts[level]
        templates = [t for t in pool if t.difficulty == level]
        made = []
        while len(made) < wanted and templates:
            fewest = min((topic_use[t.topic], template_use[t.id]) for t in templates)
            t = rng.choice([t for t in templates if (topic_use[t.topic], template_use[t.id]) == fewest])
            found = _candidates(t, rng, money, taken)
            if not found:
                templates.remove(t)
                continue
            topic_use[t.topic] += 1
            template_use[t.id] += 1
            made.append(found)
            if on_progress:
                on_progress(len(slots) + len(made), total)
        # When the templates run dry, the candidates still waiting in earlier slots become questions.
        for found in made[:]:
            while len(made) < wanted and len(found) > 1:
                letter, question = found.popitem()
                made.append({letter: question})
                if on_progress:
                    on_progress(len(slots) + len(made), total)
        if len(made) < wanted:
            raise ValueError(f"Only {len(made)} different {level} questions could be made for {_names(topics)}, and "
                             f"{wanted} were asked for. Ask for fewer, or allow more topics.")
        slots += made

    questions = _balance_letters(slots, rng)
    return [q for level in DIFFICULTIES for q in _spread([q for q in questions if q["difficulty"] == level], rng)]


# ------------------------------------------------------------------ checking the request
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


def _check_topics(topics) -> list[Template]:
    if topics is None:
        return list(TEMPLATES)
    wanted = [topics] if isinstance(topics, str) else list(topics)
    known = dict.fromkeys(t.topic for t in TEMPLATES)
    unknown = [t for t in wanted if t not in known]
    if unknown:
        raise ValueError(f"Unknown topic: {', '.join(map(str, unknown))}. The topics are: {'; '.join(known)}.")
    if not wanted:
        raise ValueError("Choose at least one topic, or leave topics out to use all of them.")
    return [t for t in TEMPLATES if t.topic in wanted]


def _names(topics) -> str:
    if topics is None:
        return "all topics together"
    return topics if isinstance(topics, str) else "; ".join(sorted(topics))


# ------------------------------------------------------------------ choosing questions
def _candidates(t: Template, rng, money, taken: set) -> dict:
    """A few new questions from one template, each with a different answer letter."""
    found, tries = {}, 0
    while tries < (TRIES_FOR_LETTERS if found else TRIES) and len(found) < len(LABELS):
        tries += 1
        q = build(t, rng, money)
        if q and q["id"] not in taken and q["key"] not in found:
            taken.add(q["id"])
            found[q["key"]] = q
    return found


def _balance_letters(slots: list[dict], rng) -> list[dict]:
    """Pick one candidate per slot so that A to E are correct about equally often.

    This is a matching problem: each letter has room for its share of the questions, and a slot may
    push an earlier one to another letter that it can also take.
    """
    share, extra = divmod(len(slots), len(LABELS))
    lucky = rng.sample(LABELS, extra)
    room = {c: share + (c in lucky) for c in LABELS}
    held = {c: [] for c in LABELS}      # letter -> slots

    def level(i):
        return next(iter(slots[i].values()))["difficulty"]

    def place(i, tried) -> bool:
        def crowding(c):
            return sum(level(j) == level(i) for j in held[c]), len(held[c])

        for c in sorted(slots[i], key=crowding):
            if c in tried:
                continue
            tried.add(c)
            if len(held[c]) < room[c]:
                held[c].append(i)
                return True
            for other in held[c]:
                if place(other, tried):
                    held[c].remove(other)
                    held[c].append(i)
                    return True
        return False

    for i in range(len(slots)):
        if not place(i, set()):
            c = min(slots[i], key=lambda c: len(held[c]))
            held[c].append(i)
            room[c] = max(room[c], len(held[c]))
    letter = {i: c for c, slots_held in held.items() for i in slots_held}
    return [slots[i][letter[i]] for i in range(len(slots))]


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
