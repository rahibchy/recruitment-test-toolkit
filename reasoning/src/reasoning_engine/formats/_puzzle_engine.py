"""The logic behind the puzzles: every arrangement of a small game is listed, and every statement about the
game is turned into the set of arrangements in which it is true. Whether something must, could or cannot be true
is then a question about sets, not a matter of judgement.

A statement is a tuple such as ("before", 0, 3): a kind, then the numbers of the people, places or values it is
about. A set of arrangements is a whole number used as a row of bits, one bit per arrangement.
"""
from __future__ import annotations

from functools import lru_cache
from itertools import combinations

NUMBERS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight"]


def cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def join(items, word: str = "and") -> str:
    items = list(items)
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} {word} {items[-1]}"


def size(bits: int) -> int:
    return bits.bit_count()


def members(bits: int) -> list[int]:
    found = []
    while bits:
        low = bits & -bits
        found.append(low.bit_length() - 1)
        bits ^= low
    return found


@lru_cache(maxsize=None)
def space(cls, shape) -> tuple:
    """Every arrangement the setup allows, before any condition."""
    return tuple(cls.arrangements(shape))


@lru_cache(maxsize=None)
def everything(cls, shape) -> int:
    return (1 << len(space(cls, shape))) - 1


@lru_cache(maxsize=200_000)
def true_in(cls, shape, fact) -> int:
    """The set of arrangements in which a statement is true."""
    if fact[0] == "if":
        return everything(cls, shape) & ~true_in(cls, shape, fact[1]) | true_in(cls, shape, fact[2])
    if fact[0] == "xor":
        return true_in(cls, shape, fact[1]) ^ true_in(cls, shape, fact[2])
    return int("".join("1" if cls.holds(a, fact) else "0" for a in reversed(space(cls, shape))), 2)


class Game:
    """One kind of puzzle with its wording. The subclasses are in _puzzle_games.py.

    A subclass gives: arrangements(shape), holds(arrangement, fact), say(fact), show(arrangement), about(fact),
    place(arrangement, who), claims(), rule(rng, kind), and the questions pools(), scales().
    """

    noun, nouns = "order", "orders"
    strong = 0.4        # a deduction is worth stating when it is true in at most this share of all arrangements
    kinds: dict = {}    # difficulty -> kinds of condition to draw from
    simple: tuple = ()  # kinds that may stand inside "if" and "either ... or"
    premises: tuple = ()  # kinds that may follow "If" in a question
    note = ""           # added to questions about the number of arrangements
    pick = "Which one of the following could be the {noun}?"

    def __init__(self, theme: dict, shape, names: list[str]):
        self.theme, self.shape, self.names = theme, shape, names
        self.n = len(names)
        self.full = everything(type(self), shape)
        self.space = space(type(self), shape)
        self._claims = None

    def mask(self, fact) -> int:
        return true_in(type(self), self.shape, fact)

    def text(self, fact) -> str:
        """A statement as a sentence without its full stop."""
        if fact[0] == "if":
            return f"If {self.inner(fact[1])}, then {self.inner(fact[2])}"
        if fact[0] == "xor":
            return f"Either {self.inner(fact[1])} or {self.inner(fact[2])}, but not both"
        return self.say(fact)

    def inner(self, fact) -> str:
        """A statement as it reads in the middle of a sentence."""
        text = self.text(fact)
        return text if text.split()[0] in self.names else text[0].lower() + text[1:]

    def draw(self, rng, kind):
        if kind in ("if", "xor"):
            a, b = (self.rule(rng, rng.choice(self.simple)) for _ in range(2))
            if a is None or b is None or self.tangled(self.about(a), self.about(b)):
                return None
            return (kind, a, b) if self.mask(a) & self.mask(b) else None  # both parts must be able to hold together
        return self.rule(rng, kind)

    def tangled(self, a: list, b: list) -> bool:
        """Two parts of a condition may share one of two names each, but must not be about the same thing."""
        shared = set(a) & set(b)
        return bool(shared) and (len(shared) > 1 or len(a) < 2 or len(b) < 2)

    def parts(self, fact) -> list:
        """The statements inside a condition such as "if ... then". Another condition should not settle one of them."""
        return list(fact[1:]) if fact[0] in ("if", "xor") else []

    def subjects(self, fact) -> list:
        if fact[0] in ("if", "xor"):
            return list(dict.fromkeys(self.about(fact[1]) + self.about(fact[2])))
        return self.about(fact)

    def where(self, arrangement, fact) -> str:
        """What an arrangement says about the subjects of a statement."""
        said = list(dict.fromkeys(self.place(arrangement, who) for who in self.subjects(fact)))
        for i in range(len(said) - 1, 0, -1):
            name = said[i].split()[0]
            if name in self.names and said[i - 1].split()[0] == name:
                said[i] = said[i][len(name) + 1:]
        return join(said)

    def statements(self) -> list:
        """All (statement, set) pairs that can serve as options, without the empty and the certain ones."""
        if self._claims is None:
            pairs = [(f, self.mask(f)) for f in self.claims()]
            self._claims = [(f, m) for f, m in pairs if m and m != self.full]
        return self._claims

    def notes(self) -> list:
        """Statements worth making on the way to an answer, strongest first."""
        limit = self.strong * len(self.space)
        extra = [(f, self.mask(f)) for f in self.steps()]
        return sorted(((f, m) for f, m in self.statements() + extra if 0 < size(m) <= limit), key=lambda fm: size(fm[1]))

    def steps(self) -> list:
        return []


class Puzzle:
    """A game with conditions. `left` is the set of arrangements that meet all of them."""

    def __init__(self, game: Game, facts: list):
        self.game, self.facts = game, facts
        self.masks = [game.mask(f) for f in facts]
        self.left = game.full
        for m in self.masks:
            self.left &= m
        self._notes = None

    def meet(self, start: int, which) -> int:
        for i in which:
            start &= self.masks[i]
        return start

    def without(self, i: int) -> int:
        return self.meet(self.game.full, (j for j in range(len(self.masks)) if j != i))

    def sound(self) -> bool:
        """No condition repeats what the others say, and no condition does all the work."""
        return all(self.without(i) != self.left for i in range(len(self.masks))) and self.left not in self.masks

    def needed(self, goal: int, start: int | None = None) -> tuple:
        """The fewest conditions that, with `start`, make `goal` certain."""
        start = self.game.full if start is None else start
        for k in range(len(self.masks) + 1):
            for which in combinations(range(len(self.masks)), k):
                if not self.meet(start, which) & ~goal:
                    return which
        raise ValueError("the goal does not follow")

    # -------------------------------------------------------------- explanations
    def show(self, i: int) -> str:
        return self.game.show(self.game.space[i])

    def first(self, bits: int) -> int:
        return (bits & -bits).bit_length() - 1

    def example(self, bits: int, fact) -> str:
        """An arrangement from the set, and what it says about the statement."""
        i = self.first(bits)
        return f"{self.show(i)}. Here {self.game.where(self.game.space[i], fact)}."

    def _new(self, now: int, before: int, used: tuple, most: int = 2) -> list:
        """Strong statements that are certain now, were not before, and do not just repeat a condition."""
        if self._notes is None:
            self._notes = self.game.notes()
        alone = [self.masks[i] for i in used]
        found, known = [], before
        for f, m in self._notes:
            if not now & ~m and known & ~m and all(c & ~m for c in alone):
                found.append((f, m))
                known &= m
                if len(found) == most:
                    break
        return found

    def _steps(self, start: int, which: tuple) -> tuple[list, tuple, int]:
        """Split a deduction into (conditions, what they show) steps. Returns the steps, the conditions
        still unused at the end, and the arrangements left by the conditions used."""
        steps, left, known = [], tuple(which), start
        while left:
            best = None
            for k in range(1, len(left)):
                for part in combinations(left, k):
                    now = self.meet(known, part)
                    if now and (new := self._new(now, known, part)):
                        score = size(new[0][1])
                        if best is None or score < best[0]:
                            best = score, part, new, now
                if best:
                    break
            if not best:
                break
            _, part, new, known = best
            steps.append((part, [f for f, _ in new]))
            left = tuple(i for i in left if i not in part)
        return steps, left, known

    def _told(self, steps: list, opening: str = "") -> str:
        lines = [opening] if opening else []
        for part, new in steps:
            lines.append(f"{'Then c' if lines else 'C'}ondition{'s'[: len(part) > 1]} {join(str(i + 1) for i in part)} "
                         f"{'mean' if len(part) > 1 else 'means'} that {join(self.game.inner(f) for f in new)}.")
        return " ".join(lines)

    def prove(self, fact, goal: int, premise=None) -> str:
        """Why a statement must be true, step by step."""
        start = self.game.full if premise is None else self.game.mask(premise)
        steps, last, _ = self._steps(start, self.needed(goal, start))
        told = self._told(steps, "" if premise is None else f"Take it that {self.game.inner(premise)}.")
        if steps and fact in steps[-1][1] and not last:
            return told
        end = f"condition{'s'[: len(last) > 1]} {join(str(i + 1) for i in last)}"
        if not told:
            return f"{cap(end)} together mean that {self.game.inner(fact)}."
        return f"{told} With {end} as well, it follows that {self.game.inner(fact)}."

    def refute(self, bits: int, premise=None, fact=None) -> str:
        """Why nothing in this set of arrangements meets every condition. With `fact`, the statement is written out."""
        start = bits if premise is None else bits & self.game.mask(premise)
        if not start:
            return "This cannot go with the extra condition in the question."
        which = self.needed(0, start)
        if len(which) == 1:
            return f"{cap(self.game.inner(fact)) + ': this' if fact else 'This'} conflicts with condition {which[0] + 1}."
        steps, last, _ = self._steps(start, which)
        told = self._told(steps, f"Suppose that {self.game.inner(fact)}." if fact else "Suppose this is so.")
        if len(last) == 1:
            return f"{told} That conflicts with condition {last[0] + 1}."
        return f"{told} Conditions {join(str(i + 1) for i in last)} cannot then {'both' if len(last) == 2 else 'all'} be met."

    def listed(self, bits: int) -> str:
        return " / ".join(self.show(i) for i in members(bits))

    def solved(self, bits: int, premise=None) -> str:
        """The deductions that all conditions allow, then every arrangement that is left."""
        start = self.game.full if premise is None else self.game.mask(premise)
        steps, _, _ = self._steps(start, tuple(range(len(self.masks))))
        told = self._told(steps[:2], "" if premise is None else f"Take it that {self.game.inner(premise)}.")
        n = size(bits)
        what = f"Only one {self.game.noun} meets" if n == 1 else f"Exactly {NUMBERS[n] if n < 9 else n} {self.game.nouns} meet"
        return f"{told} {what} every condition: {self.listed(bits)}.".strip()


def _settled(p: Puzzle) -> bool:
    """Whether one condition on its own decides a part of another, such as the "if" of an "if ... then"."""
    for i, fact in enumerate(p.facts):
        for part in p.game.parts(fact):
            m = p.game.mask(part)
            if any(j != i and (not c & m or not c & ~m) for j, c in enumerate(p.masks)):
                return True
    return False


def make_puzzle(game: Game, rng, level: str, count: int, low: int, high: int, tries: int = 30) -> Puzzle | None:
    """Draw conditions that are all true of one hidden arrangement until between `low` and `high` are left."""
    kinds = game.kinds[level]
    for _ in range(tries):
        truth = 1 << rng.randrange(len(game.space))
        facts, left, used, about = [], game.full, [], []
        for _ in range(60):
            if len(facts) == count:
                break
            kind = rng.choice(kinds)
            if used.count(kind) >= (1 if kind in game.once else 2):
                continue
            fact = game.draw(rng, kind)
            if fact is None:
                continue
            m = game.mask(fact)
            if not m & truth or left & m == left or size(left & m) < low:
                continue
            subjects = set(game.subjects(fact))
            if subjects in about:
                continue
            facts.append(fact)
            about.append(subjects)
            used.append(kind)
            left &= m
        if len(facts) < count or not low <= size(left) <= high:
            continue
        puzzle = Puzzle(game, facts)
        if puzzle.sound() and (level == "Easy" or not _settled(puzzle)):
            return puzzle
    return None
