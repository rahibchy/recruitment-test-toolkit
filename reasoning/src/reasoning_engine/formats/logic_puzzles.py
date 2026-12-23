"""Logic puzzles: a short setup, three to five conditions, and one question.

Each template is one kind of game with one kind of question. The answer is found by going through every possible
arrangement, so each wrong option comes with the arrangement or the conditions that show it to be wrong.

Easy    three conditions, mostly about fixed places or direct pairs. Two of them have to be combined.
Medium  three or four conditions, more of them relative or negative ("not next to"), a larger game, and questions
        that need every possible arrangement (how many, a complete list) or an extra "if".
Hard    four or five conditions, including "if ... then" and "either ... or"; a statement that must be true needs at
        least three of them together, and some questions ask what would settle the whole arrangement.
"""
from __future__ import annotations

from itertools import combinations

from .. import core
from . import _puzzle_games as G
from ._puzzle_engine import NUMBERS, Puzzle, cap, join, make_puzzle, members, size
from ._puzzle_words import PEOPLE

DEPTH = {"Easy": 2, "Medium": 2, "Hard": 3}          # conditions needed to prove a statement
OBVIOUS = {"Easy": 3, "Medium": 2, "Hard": 1}        # wrong options that a single condition may rule out


# ------------------------------------------------------------------ choosing options
def _mixed(rng, key, pool: list, count: int = 4) -> list | None:
    """Wrong options from `pool`, one or more of them the same kind of statement as the answer, no two alike in meaning."""
    fact, mask = key
    rng.shuffle(pool)
    same = [p for p in pool if p[0][0] == fact[0]]
    other = [p for p in pool if p[0][0] != fact[0]]
    k = min(rng.choice([1, 2, 2, 3, 3, 4]), len(same))
    if not k:
        return None
    chosen, seen = [], {mask}
    for group, limit in ((same, k), (other, count), (same, count)):
        for f, m in group:
            if len(chosen) >= (limit if group is same and limit == k else count):
                break
            if m not in seen:
                seen.add(m)
                chosen.append((f, m))
    return chosen if len(chosen) == count else None


def _any_kind(rng, facts: list):
    """One of the facts, each kind of statement being equally likely."""
    if not facts:
        return None
    kind = rng.choice(list(dict.fromkeys(f[0][0] for f in facts)))
    return rng.choice([f for f in facts if f[0][0] == kind])


def _case(p: Puzzle) -> str:
    return f"This {p.game.noun} meets every condition"


def _counter(p: Puzzle, bits: int, fact, opening: str, premise=None) -> str:
    extra = " and the extra one" if premise else ""
    return f"{opening} This {p.game.noun} meets every condition{extra}: {p.example(bits, fact)}"


# ------------------------------------------------------------------ the questions
def acceptable(p, rng, want, level):
    """Which arrangement meets every condition? Each wrong one breaks exactly one condition."""
    g = p.game
    key = rng.choice(members(p.left))
    order = list(range(len(p.masks)))
    rng.shuffle(order)
    wrong = []
    for n in range(4):
        i = order[n % len(order)]
        near = [x for x in members(p.without(i) & ~p.masks[i]) if x not in [w for w, _ in wrong]]
        if not near:
            return None
        wrong.append((rng.choice(near), i))
    checks = " ".join(f"Condition {i + 1}: {g.where(g.space[key], f)}." for i, f in enumerate(p.facts))
    return core.Item(
        stem=[g.pick.format(noun=g.noun, first=g.names[0])],
        answer=p.show(key),
        wrong=[(p.show(x), f"Breaks condition {i + 1}: {g.where(g.space[x], p.facts[i])}.") for x, i in wrong],
        explanation=f"This is the only option that meets every condition. {checks}",
    )


def must(p, rng, want, level, premise=None):
    g, start = p.game, p.game.full
    left = p.left
    if premise:
        start = g.mask(premise)
        left &= start
    known = [start & m for m in p.masks]
    depth = DEPTH[level] - bool(premise)
    keys = [(f, m) for f, m in g.statements() if not left & ~m and start & ~m and not any(m == c or not k & ~m for c, k in zip(p.masks, known))]
    if premise:
        keys = [(f, m) for f, m in keys if p.left & ~m]
    rng.shuffle(keys)
    if depth > 2 or premise and depth > 1:
        keys = [(f, m) for f, m in keys if len(p.needed(m, start)) >= depth]
    key = _any_kind(rng, keys)
    wrong = key and _mixed(rng, key, [(f, m) for f, m in g.statements() if left & ~m and (left & m or premise and p.left & m and start & m)])
    if not wrong:
        return None
    lead = f"If {g.inner(premise)}, which one of the following must be true?" if premise else "Which one of the following must be true?"
    found = " With the extra condition," if premise else ""
    proof = p.prove(key[0], key[1], premise)
    return core.Item(
        stem=[lead],
        answer=g.text(key[0]) + ".",
        wrong=[(g.text(f) + ".", _counter(p, left & ~m, f, "This need not be true." if left & m else "This is false here.", premise)) for f,
               m in wrong],
        explanation=f"{proof}{found} {_all(p, left, bool(premise))}",
    )


def _all(p: Puzzle, left: int, lower: bool = False) -> str:
    g, n = p.game, size(left)
    if n == 1:
        text = f"The only {g.noun} that meets every condition is: {p.listed(left)}."
    else:
        text = f"The {NUMBERS[n] if n < 9 else n} {g.nouns} that meet every condition are: {p.listed(left)}."
    return text[0].lower() + text[1:] if lower else text


def could(p, rng, want, level, premise=None):
    g = p.game
    start = g.mask(premise) if premise else g.full
    left = p.left & start
    key = _any_kind(rng, [(f, m) for f, m in g.statements() if left & m and left & ~m])
    impossible = [(f, m) for f, m in g.statements() if not left & m and start & m]
    plain = [(f, m) for f, m in impossible if any(not c & m & start for c in p.masks)]
    hidden = [fm for fm in impossible if fm not in plain]
    rng.shuffle(plain)
    wrong = key and _mixed(rng, key, hidden + plain[: OBVIOUS[level]])
    if not wrong or sum(fm in plain for fm in wrong) > OBVIOUS[level]:
        return None
    lead = f"If {g.inner(premise)}, which one of the following could be true?" if premise else "Which one of the following could be true?"
    return core.Item(
        stem=[lead],
        answer=g.text(key[0]) + ".",
        wrong=[(g.text(f) + ".", p.refute(m, premise)) for f, m in wrong],
        explanation=_counter(p, left & key[1], key[0], "", premise).strip() + " The other four are each ruled out by the conditions.",
    )


def cannot(p, rng, want, level):
    g = p.game
    keys = [(f, m) for f, m in g.statements() if not p.left & m and all(c & m for c in p.masks)]
    if level == "Hard":
        keys = [(f, m) for f, m in keys if len(p.needed(0, m)) >= 3]
    key = _any_kind(rng, keys)
    wrong = key and _mixed(rng, key, [(f, m) for f, m in g.statements() if p.left & m and all(c & ~m for c in p.masks)])
    if not wrong:
        return None
    return core.Item(
        stem=["Which one of the following cannot be true?"],
        answer=g.text(key[0]) + ".",
        wrong=[(g.text(f) + ".", _counter(p, p.left & m, f, "This can be true.")) for f, m in wrong],
        explanation=f"{p.refute(key[1], fact=key[0])} {_all(p, p.left)}",
    )


def _premise(p, rng, low: int, high: int):
    """An extra condition for an "if" question that narrows the possibilities without settling them alone."""
    g = p.game
    options = [(f, m) for f, m in g.statements() if f[0] in g.premises and low <= size(p.left & m) <= high and p.left & ~m and m not in p.masks]
    return _any_kind(rng, options)


def must_if(p, rng, want, level):
    premise = _premise(p, rng, 2, 5)
    return premise and must(p, rng, want, level, premise[0])


def could_if(p, rng, want, level):
    premise = _premise(p, rng, 2, 6)
    return premise and could(p, rng, want, level, premise[0])


def settles(p, rng, want, level):
    """Which extra condition leaves only one arrangement?"""
    g = p.game
    pool = [(f, m) for f, m in g.statements() if p.left & m and p.left & ~m]
    key = _any_kind(rng, [(f, m) for f, m in pool if size(p.left & m) == 1])
    wrong = key and _mixed(rng, key, [(f, m) for f, m in pool if size(p.left & m) >= 2])
    if not wrong:
        return None

    def two(m):
        a, b = members(p.left & m)[:2]
        return f"Even with this, more than one {g.noun} is possible, for example: {p.show(a)} / {p.show(b)}."

    return core.Item(
        stem=[f"Which one of the following, if added as an extra condition, would leave only one possible {g.noun}?{g.note}"],
        answer=g.text(key[0]) + ".",
        wrong=[(g.text(f) + ".", two(m)) for f, m in wrong],
        explanation=f"{p.solved(p.left)} Only one of these fits the extra condition that {g.inner(key[0])}: {p.listed(p.left & key[1])}.",
    )


def _given(p, rows: list) -> bool:
    """Whether one condition alone already tells who could take a place."""
    def able(bits):
        return [bool(bits & p.game.mask(f)) for _, f in rows]

    return able(p.left) in [able(m) for m in p.masks]


def complete_list(p, rng, want, level):
    """Which list gives everybody who could be in a place?"""
    g, found = p.game, []
    for what, _, members_ in g.pools():
        fits = [bool(p.left & g.mask(f)) for _, f in members_]
        if 2 <= sum(fits) <= len(fits) - 1 and not _given(p, members_):
            found.append((what, members_, fits))
    if not found:
        return None
    what, rows, fits = rng.choice(found)
    names = [name for name, _ in rows]
    true = tuple(fits)
    inside, outside = [i for i, x in enumerate(true) if x], [i for i, x in enumerate(true) if not x]

    def change(*places):
        return tuple(x != (i in places) for i, x in enumerate(true))

    fewer = [change(i) for i in inside] + ([change(*pair) for pair in combinations(inside, 2)] if len(inside) > 3 else [])
    more = [change(i) for i in outside] + [change(*pair) for pair in combinations(outside, 2)]
    swapped = [change(i, j) for i in inside for j in outside]
    for group in (fewer, more, swapped):
        rng.shuffle(group)
    a, b = rng.choice([(1, 1), (2, 1), (1, 2), (0, 2), (2, 0), (0, 3), (3, 0), (0, 4), (4, 0)])
    wrong = fewer[:a] + more[:b]
    wrong += [s for s in swapped + fewer[a:] + more[b:]][: 4 - len(wrong)]
    if len(wrong) < 4:
        return None

    def words(chosen):
        picked = [name for name, x in zip(names, chosen) if x]
        return join(picked) if len(picked) > 1 else f"{picked[0]} only"

    def why(chosen):
        extra = [i for i in outside if chosen[i]]
        if extra:
            i = rng.choice(extra)
            return f"{cap(names[i])} should not be in the list. {p.refute(g.mask(rows[i][1]), fact=rows[i][1])}"
        i = rng.choice([i for i in inside if not chosen[i]])
        return f"{cap(names[i])} is missing from the list. {_case(p)}: {p.example(p.left & g.mask(rows[i][1]), rows[i][1])}"

    return core.Item(
        stem=[f"Which one of the following is a complete and accurate list of {what}?"],
        answer=words(true),
        wrong=[(words(w), why(w)) for w in wrong],
        explanation=f"{p.solved(p.left)} Reading through {'these' if size(p.left) > 1 else 'it'} gives the full list: {words(true)}.",
    )


def _window(values: list, i: int, want: int) -> int:
    """Where a run of five neighbouring values should start so that value i lands as near to `want` as it can."""
    return min(max(i - want, 0), len(values) - 5)


def _numbers(right: int, want: int, reason, top: int = 99, low: int = 1) -> dict:
    """Five whole numbers in a row with the right one at `want` where possible."""
    first = max(low, right - want)
    first = min(first, top - 4)
    values = list(range(first, first + 5))
    return {"answer": str(right), "wrong": [(str(v), reason(v)) for v in values if v != right], "position": values.index(right)}


def how_many_could(p, rng, want, level):
    """How many people could be in a place?"""
    g, found = p.game, []
    for _, question, rows in g.pools():
        inside = [name for name, f in rows if p.left & g.mask(f)]
        if 2 <= len(inside) < len(rows) and len(rows) >= 4 and not _given(p, rows):
            found.append((question, rows, inside))
    if not found:
        return None
    low = lambda rows: 0 if len(rows) == 4 else 1
    good = [x for x in found if low(x[1]) <= len(x[2]) - want and len(x[2]) - want + 4 <= len(x[1])]
    question, rows, inside = rng.choice(good or found)
    outside = [(name, f) for name, f in rows if name not in inside]

    def reason(v):
        if v < len(inside):
            return f"Too few. {'Both' if len(inside) == 2 else 'All'} of these are possible: {join(inside)}."
        name, f = rng.choice(outside)
        return f"Too many. For example, {name} is not possible. {p.refute(g.mask(f), fact=f)}"

    return core.Item(stem=[question], **_numbers(len(inside), want, reason, len(rows), low(rows)),
                     explanation=f"{p.solved(p.left)} Reading through these gives {NUMBERS[len(inside)]}: {join(inside)}.")


def how_many(p, rng, want, level):
    """How many arrangements meet all the conditions?"""
    g, n = p.game, size(p.left)
    if isinstance(g, G.OrderTrait) and len({g.space[i][0] for i in members(p.left)}) < n:
        return None  # the same order with other features could be counted once or twice
    forgotten = {size(p.without(i)): i for i in range(len(p.masks))}

    def reason(v):
        if v in forgotten:
            return f"This is the number that is left if condition {forgotten[v] + 1} is overlooked."
        return f"Too {'few' if v < n else 'many'}. The explanation lists every {g.noun} that meets all the conditions, and there are {n}."

    return core.Item(stem=[f"How many different {g.nouns} are possible?{g.note}"], **_numbers(n, want, reason), explanation=p.solved(p.left))


def extreme(p, rng, want, level):
    """What is the earliest or latest place, or the largest or smallest number?"""
    g, found = p.game, []
    for question, values, largest in g.scales():
        open_ = [i for i, (_, m) in enumerate(values) if p.left & m]
        i = max(open_) if largest else min(open_)
        if len(values) < 5 or len(open_) < 2 or i == (len(values) - 1 if largest else 0):
            continue
        found.append((question, values, largest, i))
    if not found:
        return None
    fitting = [x for x in found if x[3] - _window(x[1], x[3], want) == want]
    question, values, largest, i = rng.choice(fitting or found)
    start = _window(values, i, want)
    shown = range(start, start + 5)

    def reason(j):
        mask = values[j][1]
        if p.left & mask:
            gives = f" and gives {values[i][0]}" if values[i][0].isdigit() else ""
            return f"This is possible, but it is not the {question.split()[3]}. {_case(p)}{gives}: {p.show(p.first(p.left & values[i][1]))}."
        return f"No {g.noun} that meets the conditions gives this. {p.refute(mask)}" if mask else f"The setup does not allow this in any {g.noun}."

    return core.Item(
        stem=[question],
        answer=values[i][0],
        wrong=[(values[j][0], reason(j)) for j in shown if j != i],
        position=i - start,
        explanation=f"{p.solved(p.left)} The {question.split()[3]} is found here: {p.show(p.first(p.left & values[i][1]))}.",
    )


# ------------------------------------------------------------------ games and templates
# name: (class, topic, words for the description, {level: (shapes, numbers of conditions)})
GAMES = {
    "order": (G.Order, "Ordering", "one after another", {"Easy": ([5], [3]), "Medium": ([6], [4]), "Hard": ([6], [4, 5])}),
    "line": (G.Line, "Seating and position", "side by side in a line", {"Easy": ([5], [3]), "Medium": ([6], [4]), "Hard": ([6], [4, 5])}),
    "circle": (G.Round, "Seating and position", "in a circle", {"Easy": ([6], [3]), "Medium": ([6], [3, 4]), "Hard": ([6], [4])}),
    "rows": (G.Rows, "Seating and position", "in two rows of three", {"Easy": ([6], [3]), "Medium": ([6], [4]), "Hard": ([6], [4, 5])}),
    "choose": (G.Select, "Selection", "choosing some of a larger number",
               {"Easy": ([(6, 3, 3), (6, 4, 4)], [3]), "Medium": ([(7, 4, 4), (7, 3, 3)], [3, 4]),
                "Hard": ([(7, 4, 4), (8, 4, 4), (8, 5, 5)], [4, 5])}),
    "divide": (G.Divide, "Grouping", "dividing everyone into groups",
               {"Easy": ([(6, (2, 2, 2)), (6, (3, 3))], [3]), "Medium": ([(6, (2, 2, 2)), (7, (3, 2, 2)), (6, (3, 2, 1))], [4]),
                "Hard": ([(7, (3, 2, 2)), (6, None)], [4, 5])}),
    "match": (G.Match, "Matching", "matching people with one or two features",
              {"Easy": ([(5, 1), (4, 2)], [3]), "Medium": ([(4, 2)], [4]), "Hard": ([(4, 2)], [5])}),
    "schedule": (G.Schedule, "Scheduling", "days, weeks or floors that can be shared",
                 {"Easy": ([(5, 3, 1, 2), (6, 3, 2, 2)], [3]), "Medium": ([(6, 3, 1, 3), (5, 4, 1, 2)], [4]), "Hard": ([(6, 4, 1, 2)], [4, 5])}),
    "features": (G.OrderTrait, "Order and features", "an order in which each also has one of two features",
                 {"Easy": ([(4, 2)], [3]), "Medium": ([(5, 3), (5, 2)], [4]), "Hard": ([(5, 3), (5, 2)], [4, 5])}),
}
# question: (function, words for the description, fewest and most arrangements left)
QUESTIONS = {
    "acceptable": (acceptable, "which arrangement meets every condition", 2, 60),
    "must": (must, "what must be true", 2, 8),
    "could": (could, "what could be true", 2, 10),
    "cannot": (cannot, "what cannot be true", 2, 8),
    "must_if": (must_if, "what must be true with an extra condition", 4, 24),
    "could_if": (could_if, "what could be true with an extra condition", 6, 30),
    "how_many": (how_many, "how many arrangements are possible", 2, 7),
    "how_many_could": (how_many_could, "how many could take one place", 3, 8),
    "list": (complete_list, "a complete and accurate list", 3, 8),
    "extreme": (extreme, "the earliest, latest, largest or smallest possible", 3, 8),
    "settles": (settles, "which extra condition leaves one arrangement", 3, 8),
}
PLAN = {
    "order": {"Easy": "acceptable must how_many", "Medium": "cannot must_if extreme list", "Hard": "must could settles extreme"},
    "line": {"Easy": "acceptable cannot", "Medium": "must list how_many_could", "Hard": "must_if extreme"},
    "circle": {"Easy": "must", "Medium": "could acceptable", "Hard": "settles must"},
    "rows": {"Easy": "acceptable must", "Medium": "must_if cannot", "Hard": "must how_many"},
    "choose": {"Easy": "acceptable could must_if", "Medium": "must list how_many", "Hard": "must_if settles acceptable"},
    "divide": {"Easy": "acceptable must how_many", "Medium": "cannot must_if how_many_could", "Hard": "must could_if list"},
    "match": {"Easy": "must could how_many", "Medium": "cannot list must_if", "Hard": "must settles how_many"},
    "schedule": {"Easy": "acceptable cannot list", "Medium": "must could how_many", "Hard": "must_if settles how_many_could"},
    "features": {"Easy": "acceptable must could", "Medium": "cannot must_if how_many", "Hard": "must extreme could_if"},
}


def _make(game: str, question: str, level: str, shapes=None):
    cls, topic, about, sizes = GAMES[game]
    ask, words, low, high = QUESTIONS[question]
    shapes, counts = shapes or sizes[level][0], sizes[level][1]

    def build(rng, want):
        theme = rng.choice(cls.themes)
        for _ in range(12):
            shape = rng.choice(shapes)
            n = shape if isinstance(shape, int) else shape[0]
            names = _names(rng, theme.get("names") or PEOPLE, n)
            setting = cls(theme, shape, names, rng) if cls is G.Match else cls(theme, shape, names)
            puzzle = make_puzzle(setting, rng, level, rng.choice(counts), low, high)
            item = puzzle and ask(puzzle, rng, want, level)
            if item:
                rules = [core.Condition(f"({i + 1}) {setting.text(f)}.") for i, f in enumerate(puzzle.facts)]
                item.stem = [" ".join(setting.setup()), "The following conditions apply:", *rules, *item.stem]
                item.scenario = theme["id"]
                return item
        return None

    return core.template(f"{game}_{question}_{level.lower()}", topic, level, f"{cap(about)}: {words}")(build)


def _names(rng, pool: list, n: int) -> list[str]:
    """Names with different first letters, in alphabetical order."""
    chosen = {}
    for name in rng.sample(pool, len(pool)):
        chosen.setdefault(name[0], name)
    return sorted(list(chosen.values())[:n])


TEMPLATES = [_make(game, question, level) for level in core.DIFFICULTIES for game, plan in PLAN.items() for question in plan[level].split()]
TEMPLATES += [_make("choose", "extreme", "Medium", [(7, 1, 7)]), _make("choose", "extreme", "Hard", [(8, 1, 8)]),
              _make("divide", "extreme", "Hard", [(6, None)])]
