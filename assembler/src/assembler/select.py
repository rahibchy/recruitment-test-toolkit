"""Choosing the questions: the right number at each difficulty, no question twice, and no two
from the same template unless there is no other way."""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from typing import Any

from .questions import DIFFICULTIES, AssemblerError, Problem, Question, clean, fingerprint, question_problems, right_answer
from .spec import Source, TestSpec

# A list of questions, or a generator function called as
# generate(counts, topics=..., seed=..., exclude=..., on_progress=...).
Pool = Iterable[Question] | Callable[..., list[Question]]

EVEN_MIX = {"Easy": 33, "Medium": 34, "Hard": 33}


def allocate(count: int, mix: dict[str, int]) -> dict[str, int]:
    """A count split by percentages. Easy and Hard are rounded to the nearest whole number, halves
    up; Medium takes the rest, and Easy gives way if the two overshoot."""
    easy = (2 * count * mix.get("Easy", 0) + 100) // 200
    hard = (2 * count * mix.get("Hard", 0) + 100) // 200
    easy -= max(0, easy + hard - count)
    return {"Easy": easy, "Medium": count - easy - hard, "Hard": hard}


def sources_of(spec: TestSpec) -> list[tuple[int, int, Source]]:
    """Every source with its section and source index."""
    return [(i, j, source) for i, section in enumerate(spec.sections) for j, source in enumerate(section.sources)]


def allocation(spec: TestSpec) -> list[dict[str, int] | None]:
    """How many questions of each difficulty every source will supply, in the order of
    sources_of(); None where any difficulty will do."""
    result = []
    for i, _, source in sources_of(spec):
        mix = spec.sections[i].difficulty or spec.difficulty
        result.append(allocate(source.count, mix) if mix else None)
    return result


def select(
    spec: TestSpec, pools: dict[str, Pool], rng: random.Random, on_source=lambda n, of: None, *, call_generators: bool = True
) -> tuple[list[list[Question]], list[str]]:
    """The questions for each source, in the order of sources_of(), and any warnings. Without
    `call_generators`, sources that use a generator function are left empty."""
    sources = sources_of(spec)
    wanted = allocation(spec)
    missing = [
        Problem(f"sections[{i}].sources[{j}].pool", f"{_name(spec, i, source)}: there is no pool of questions called “{source.pool}”.")
        for i, j, source in sources
        if source.pool not in pools
    ]
    if missing:
        raise AssemblerError(missing)

    canonical: dict[str, Question] = {}  # fingerprint -> the one copy used
    lists = {name: _prepare(pool, name, canonical) for name, pool in pools.items() if not callable(pool) and name in {s.pool for *_, s in sources}}
    drawn: dict[str, list[Question]] = defaultdict(list)  # generator pool -> all it has made

    # What may fill a place: (source, difficulty) -> questions
    candidates: dict[tuple[int, str | None], dict[str, Question]] = {}
    slots: list[tuple[int, str | None]] = []
    problems = []
    for n, ((i, j, source), counts) in enumerate(zip(sources, wanted)):
        where, name = f"sections[{i}].sources[{j}]", _name(spec, i, source)
        if callable(pools[source.pool]):
            if not call_generators:
                continue
            counts = counts or allocate(source.count, EVEN_MIX)
            found = _generate(pools[source.pool], counts, source, rng, drawn[source.pool], where, name, canonical)
        else:
            topics = {t.casefold() for t in source.topics}
            found = [q for q in lists[source.pool] if not topics or q["topic"].casefold() in topics]
        for difficulty, count in (counts or {None: source.count}).items():
            if not count:
                continue
            fitting = {fingerprint(q): q for q in found if difficulty in (None, q["difficulty"])}
            if len(fitting) < count:
                kind = f"{difficulty} question" if difficulty else "question"
                problems.append(Problem(where, f"{name} needs {count} {_s(count, kind)}, but only {len(fitting)} can be used." if fitting else f"{name} needs {count} {_s(count, kind)}, but has none."))
            candidates[n, difficulty] = fitting
            slots += [(n, difficulty)] * count
        on_source(n + 1, len(sources))
    if problems:
        raise AssemblerError(problems)

    chosen = _assign(slots, candidates, rng)
    if chosen is None:
        raise AssemblerError("There aren't enough different questions: some sources need the same ones.", "sections")
    result: list[list[Question]] = [[] for _ in sources]
    for (n, _), question in zip(slots, chosen):
        result[n].append(question)
    for questions in result:
        questions.sort(key=lambda q: q["id"])
    _check_ids(result)
    return result, _repeat_warnings(spec, sources, result)


def _name(spec: TestSpec, section: int, source: Source) -> str:
    return f"Section “{spec.sections[section].name}”, {source.pool}"


def _s(count: int, noun: str) -> str:
    return noun if count == 1 else noun + "s"


def _marks(q: Question) -> set:
    """What makes another question a variation of this one: the same template, or the same
    passage or argument asked about by another template."""
    return {m for m in (q["template"], q.get("scenario") and (q["type"], q["scenario"])) if m}


def _prepare(pool: Iterable[Question], name: str, canonical: dict[str, Question]) -> list[Question]:
    """A pool checked and with repeats dropped."""
    problems, questions = [], {}
    for n, q in enumerate(pool, start=1):
        if found := question_problems(q):
            label = q.get("id") if isinstance(q, dict) else None
            problems.append(Problem(f"pools.{name}", f"Question {label or n} in “{name}” can't be used: {'; '.join(found)}."))
            continue
        q = clean(q)
        key = fingerprint(q)
        first = questions[key] = canonical.setdefault(key, q)
        if right_answer(first) != right_answer(q):
            problems.append(Problem(f"pools.{name}", f"{first['id']} and {q['id']} are the same question with different answers. Correct one or remove it."))
    if problems:
        raise AssemblerError(problems)
    return sorted(questions.values(), key=lambda q: q["id"])


def _generate(generate, counts: dict[str, int], source: Source, rng: random.Random, drawn: list[Question], where: str, name: str, canonical) -> list[Question]:
    """New questions from a generator: exactly what the source needs, plus replacements to choose
    from when some repeat a template already used."""

    def call(counts: dict[str, int]) -> list[Question]:
        made = generate(counts, topics=source.topics or None, seed=rng.randrange(2**31), exclude=tuple(q["id"] for q in drawn), on_progress=None)
        made = _prepare(made, source.pool, canonical)
        drawn.extend(made)
        return made

    seen = {mark for q in drawn for mark in _marks(q)}
    try:
        found = call({d: n for d, n in counts.items() if n})
    except ValueError as error:
        raise AssemblerError(f"{name}: {error}", where) from error
    repeats: Counter = Counter()
    for q in found:
        if _marks(q) & seen:
            repeats[q["difficulty"]] += 1
        seen |= _marks(q)
    if repeats:
        try:
            found = found + call({d: repeats[d] for d in DIFFICULTIES if repeats[d]})
        except ValueError:
            pass  # nothing more to choose from; the repeats stay and are reported
    return found


def _assign(slots: list, candidates: dict, rng: random.Random) -> list[Question] | None:
    """A question for every slot. First as many slots as possible get a template of their own,
    then the rest are filled with any question not used yet."""

    def template(key: str, q: Question) -> str:
        return f"t:{q['template']}" if q["template"] else f"q:{key}"

    by_template = {}
    for group, questions in candidates.items():
        found = defaultdict(list)
        for key, q in questions.items():
            found[template(key, q)].append(key)
        by_template[group] = found

    def options(groups: dict) -> list[list[str]]:
        result = []
        for slot in slots:
            nodes = list(groups[slot])
            rng.shuffle(nodes)
            result.append(nodes)
        return result

    matched = _match(options(by_template), {})
    keys = {slot: rng.choice(by_template[slots[slot]][node]) for slot, node in matched.items()}
    if len(keys) < len(slots):
        keys = _match(options(candidates), keys)
        if len(keys) < len(slots):
            return None
    return _fresh_subjects(slots, candidates, keys, rng)


def _fresh_subjects(slots: list, candidates: dict, keys: dict, rng: random.Random) -> list[Question]:
    """The matching looks at templates only. A question that shares its passage or argument with
    another is swapped for one that shares nothing, where there is one."""
    chosen = [candidates[slot][keys[n]] for n, slot in enumerate(slots)]
    taken = set(keys.values())
    for n, slot in enumerate(slots):
        used = {mark for i, q in enumerate(chosen) if i != n for mark in _marks(q)}
        if (chosen[n]["type"], chosen[n].get("scenario")) not in used:
            continue
        if fresh := [key for key, q in candidates[slot].items() if key not in taken and not _marks(q) & used]:
            key = rng.choice(fresh)
            taken.add(key)
            chosen[n] = candidates[slot][key]
    return chosen


def _match(options: list[list[str]], start: dict[int, str]) -> dict[int, str]:
    """The largest matching of slots to nodes that extends `start` (augmenting paths)."""
    slot_of = {node: slot for slot, node in start.items()}

    def place(slot: int, seen: set[str]) -> bool:
        for node in options[slot]:
            if node not in slot_of:
                slot_of[node] = slot
                return True
        for node in options[slot]:
            if node not in seen:
                seen.add(node)
                if place(slot_of[node], seen):
                    slot_of[node] = slot
                    return True
        return False

    for slot in range(len(options)):
        if slot not in start:
            place(slot, set())
    return {slot: node for node, slot in slot_of.items()}


def _check_ids(result: list[list[Question]]) -> None:
    ids = Counter(q["id"] for questions in result for q in questions)
    if twice := [i for i, n in ids.items() if n > 1]:
        raise AssemblerError(f"Different questions share the ID {twice[0]}. Every question needs an ID of its own.", "pools")


def _repeat_warnings(spec: TestSpec, sources: list, result: list[list[Question]]) -> list[str]:
    seen: set = set()
    warnings = []
    for (i, _, source), questions in zip(sources, result):
        repeats = 0
        for q in questions:
            repeats += bool(_marks(q) & seen)
            seen |= _marks(q)
        if repeats:
            what = "is a variation of another question or shares its subject or passage" if repeats == 1 else "are variations of other questions or share their subjects or passages"
            warnings.append(f"{_name(spec, i, source)}: {repeats} {_s(repeats, 'question')} {what}, because there are too few different ones to choose from.")
    return warnings
