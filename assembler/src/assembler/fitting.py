"""Page fitting: each set gets an order whose questions fill the pages, without splitting one.

paginate() places an order on pages exactly as it will be printed. fit_sets() searches for a good
order for each set by simulated annealing: it makes small random changes (two questions, blocks or
sections change places, or one moves) and keeps the ones that cost less. The cost counts pages,
empty space at the foot of pages, and how far the set breaks the rules that keep sets apart. The
search stops after a fixed number of tries, never after a fixed time, so a seed always gives the
same papers.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass, field

from .layout import COLUMN_GAP, QUESTION_GAP, Box, Page, QuestionBox, directions, end_of_test, in_columns, section_bar
from .questions import AssemblerError, Problem, Question
from .spec import TestSpec
from .typeset import CM

# An order is [(section, [(block, [question IDs])])]; sections and blocks are index numbers.
Order = list[tuple[int, list[tuple[int, list[str]]]]]

CLIMBS, TRIES = 4, 1500  # searches from a fresh order, and changes tried in each
GOOD_GAP = 1.5 * CM  # smaller gaps don't need closing
WARN_GAP = 5 * CM
SAME_NUMBER_SHARE = 0.10  # of the questions, how many two sets may print at the same number
STRETCH, COLUMN_STRETCH = 6.0, 24.0  # most extra space put between questions to fill a page


@dataclass
class Block:
    """Questions of one source that are printed together under the same directions."""

    section: int
    directions: str
    columns: bool
    ids: list[str]


def make_blocks(spec: TestSpec, chosen: list[list[Question]]) -> list[Block]:
    """The blocks of a test, from the questions chosen for each source. Questions that read well
    in two columns are kept apart from the rest of their source."""
    blocks = []
    supply = iter(chosen)
    for i, section in enumerate(spec.sections):
        for source in section.sources:
            questions = next(supply)
            for columns in (False, True):
                if ids := [q["id"] for q in questions if in_columns(q) == columns]:
                    blocks.append(Block(i, source.directions, columns, ids))
    return blocks


@dataclass
class Plan:
    """Where everything in one set goes. Pages count from 1 and don't include the cover."""

    pages: int = 1
    boxes: list[tuple[int, float, float, Box]] = field(default_factory=list)  # page, x, y
    questions: list[tuple[int, float, float, str]] = field(default_factory=list)  # in printed order
    columns: list[tuple[int, float, float]] = field(default_factory=list)  # page, top, bottom of a two-column part
    gaps: list[tuple[int, float]] = field(default_factory=list)  # page, points left empty at its foot
    uneven: float = 0.0  # points by which one column ends above the other, over all two-column parts


class Paper:
    """One set's questions, measured, and the rules for placing them."""

    def __init__(self, spec: TestSpec, blocks: list[Block], questions: dict[str, Question]):
        self.spec, self.blocks = spec, blocks
        self.page = Page.of(spec.paper_size)
        self.limit = self.page.body_height
        self.boxes = {}
        for block in blocks:
            width = self.page.column_width if block.columns else self.page.text_width
            for i in block.ids:
                self.boxes[i] = QuestionBox(questions[i], width, columns=block.columns)
        self.heights = {i: box.height for i, box in self.boxes.items()}
        self.end = end_of_test(self.page.text_width)
        self._heads: dict[tuple, list[Box]] = {}
        self._check_heights()

    def _check_heights(self) -> None:
        """Every question must fit on a page together with anything it may have to share it with."""
        problems = []
        for b, block in enumerate(self.blocks):
            head = self.head(block.section, b, 100, 199, 199)
            room = self.limit - sum(x.height + x.after for x in head) - self.end.before - self.end.height - 16
            for i in block.ids:
                if self.heights[i] > room:
                    problems.append(
                        Problem(
                            "sections",
                            f"Question {i} is too long for one page: it needs {self.heights[i] / CM:.1f} cm and a page has "
                            f"room for {room / CM:.1f} cm with its heading. Shorten it or leave it out.",
                        )
                    )
        if problems:
            raise AssemblerError(problems)

    def head(self, section: int | None, block: int, first: int, last: int, section_last: int) -> list[Box]:
        """What is printed above a block: the bar and directions of the section it opens, if it
        does, and its own directions."""
        key = (section, block, first, last, section_last)
        if key not in self._heads:
            boxes, width = [], self.page.text_width
            if section is not None:
                boxes.append(section_bar(self.spec.sections[section].name, first, section_last, width))
                if text := self.spec.sections[section].directions:
                    boxes.append(directions(text, first, section_last, width))
            if text := self.blocks[block].directions:
                boxes.append(directions(text, first, last, width))
            self._heads[key] = boxes
        return self._heads[key]


class _Placer:
    def __init__(self, paper: Paper):
        self.paper, self.limit, self.plan = paper, paper.limit, Plan()
        self.y = 0.0  # foot of what is on the page so far
        self.after: float | None = None  # the space it wants below it; None at the top of a page

    def new_page(self) -> None:
        self.plan.gaps.append((self.plan.pages, self.limit - self.y))
        self.plan.pages += 1
        self.y, self.after = 0.0, None

    def reach(self, boxes: list[Box], height: float = 0.0) -> float:
        """How far down the page some boxes and then a question of `height` would come."""
        y, after = self.y, self.after
        for box in boxes:
            y, after = (y if after is None else y + max(after, box.before)) + box.height, box.after
        return y if not height else (y if after is None else y + after) + height

    def put(self, box: Box) -> None:
        top = self.y if self.after is None else self.y + max(self.after, box.before)
        self.plan.boxes.append((self.plan.pages, 0.0, top, box))
        self.y, self.after = top + box.height, box.after

    def question(self, i: str, height: float) -> None:
        top = self.y if self.after is None else self.y + self.after
        self.plan.questions.append((self.plan.pages, 0.0, top, i))
        self.y, self.after = top + height, QUESTION_GAP

    def full_width(self, head: list[Box], ids: list[str], closing: bool) -> None:
        heights, end = self.paper.heights, self.paper.end
        for n, i in enumerate(ids):
            boxes = head if n == 0 else []
            bottom = self.reach(boxes, heights[i])
            if closing and n == len(ids) - 1:
                bottom += max(QUESTION_GAP, end.before) + end.height
            if bottom > self.limit and self.after is not None:
                self.new_page()
            for box in boxes:
                self.put(box)
            self.question(i, heights[i])

    def two_columns(self, head: list[Box], ids: list[str], closing: bool) -> None:
        """Down the left column, then the right. On the block's last page the columns are made as
        even as possible."""
        paper, end = self.paper, self.paper.end
        heights = [paper.heights[i] for i in ids]
        tail = end.before + end.height if closing else 0.0
        if self.after is not None and self.reach(head, heights[0]) + (tail if len(ids) == 1 else 0) > self.limit:
            self.new_page()
        for box in head:
            self.put(box)
        right_x = paper.page.column_width + COLUMN_GAP
        k = 0
        while True:
            top = 0.0 if self.after is None else self.y + self.after
            rest = heights[k:]
            split = min(range(1, len(rest) + 1), key=lambda s: (max(_stack(rest[:s]), _stack(rest[s:])), -s))
            last = top + max(_stack(rest[:split]), _stack(rest[split:])) + tail <= self.limit
            if last:
                left, right = split, len(rest) - split
            else:
                left = _fit(rest, self.limit - top)
                right = min(_fit(rest[left:], self.limit - top), len(rest) - left)
                if left + right == len(rest):  # keep one back for the end mark's page
                    left, right = (left, right - 1) if right else (left - 1, 0)
                if left + right == 0:
                    self.new_page()
                    continue
            bottoms = []
            for x, part in ((0.0, range(k, k + left)), (right_x, range(k + left, k + left + right))):
                y = top
                for n in part:
                    self.plan.questions.append((self.plan.pages, x, y, ids[n]))
                    y += heights[n] + QUESTION_GAP
                bottoms.append(y - QUESTION_GAP if len(part) else top)
            self.plan.columns.append((self.plan.pages, top, max(bottoms)))
            self.y, self.after = max(bottoms), QUESTION_GAP
            k += left + right
            self.plan.uneven += abs(bottoms[0] - bottoms[1])
            if last:
                return
            self.new_page()


def _stack(heights: list[float]) -> float:
    return sum(heights) + QUESTION_GAP * (len(heights) - 1) if heights else 0.0


def _fit(heights: list[float], room: float) -> int:
    used, count = -QUESTION_GAP, 0
    for h in heights:
        used += QUESTION_GAP + h
        if used > room:
            break
        count += 1
    return count


def paginate(paper: Paper, order: Order) -> Plan:
    placer = _Placer(paper)
    number, total = 1, len(paper.heights)
    for section, blocks in order:
        section_last = number - 1 + sum(len(ids) for _, ids in blocks)
        for n, (b, ids) in enumerate(blocks):
            last = number + len(ids) - 1
            head = paper.head(section if n == 0 else None, b, number, last, section_last)
            place = placer.two_columns if paper.blocks[b].columns else placer.full_width
            place(head, ids, last == total)
            number = last + 1
    if placer.reach([paper.end]) > placer.limit:
        placer.new_page()
    placer.put(paper.end)
    return placer.plan


def stretch(paper: Paper, plan: Plan) -> Plan:
    """The plan with the space left at the foot of each page shared out between its questions,
    up to a limit, so pages end level. Where the page breaks fall doesn't change."""
    new = Plan(plan.pages)
    right = paper.page.column_width + COLUMN_GAP
    shift: dict[tuple[int, float], list[tuple[float, float]]] = {}  # (page, column x) -> [(y, extra from there down)]
    column_extra: dict[int, float] = {}
    for page, gap in plan.gaps:
        starts = sorted((x, y) for p, x, y, _ in plan.questions if p == page)
        heads = [y for p, _, y, _ in plan.boxes if p == page]
        parts = [(top, bottom) for p, top, bottom in plan.columns if p == page]
        rows, extra = 0, 0.0
        if not parts:
            # The space goes above a question, or above the bar or directions that lead to it.
            ys = [y for _, y in starts]
            groups = ys[:1] + [min([h for h in heads if a < h < b], default=b) for a, b in zip(ys, ys[1:])]
            rows = len(groups) - 1
            extra = min(gap / rows, STRETCH) if rows > 0 else 0.0
            shift[page, 0.0] = [(y, n * extra) for n, y in enumerate(groups)]
        elif len(parts) == 1 and all(parts[0][0] <= y < parts[0][1] for _, y in starts) and all(h < parts[0][0] for h in heads):
            # Nothing but one two-column part: both columns move alike.
            sides = [[y for x, y in starts if x == side] for side in (0.0, right)]
            rows = max(map(len, sides)) - 1
            extra = min(gap / rows, COLUMN_STRETCH) if rows > 0 else 0.0
            for side, ys in zip((0.0, right), sides):
                shift[page, side] = [(y, n * extra) for n, y in enumerate(ys)]
            column_extra[page] = rows * extra
        new.gaps.append((page, gap - max(rows, 0) * extra))
    new.columns = [(p, top, bottom + column_extra.get(p, 0.0)) for p, top, bottom in plan.columns]

    def moved(page: int, x: float, y: float) -> float:
        return y + max((extra for start, extra in shift.get((page, x), []) if y >= start - 1e-9), default=0.0)

    new.boxes = [(p, x, moved(p, x, y), box) for p, x, y, box in plan.boxes]
    new.questions = [(p, x, moved(p, x, y), i) for p, x, y, i in plan.questions]
    return new


# --- The search -------------------------------------------------------------------------------


def flat(order: Order) -> list[str]:
    return [i for _, blocks in order for _, ids in blocks for i in ids]


def _structure(order: Order) -> tuple:
    return tuple((s, tuple(b for b, _ in blocks)) for s, blocks in order)


def _sections(order: Order) -> tuple:
    return tuple(s for s, _ in order)


class _Rules:
    """What keeps a set apart from the earlier ones: a section order of its own while there are
    any left, then a block order of its own, and few questions at the same number."""

    def __init__(self, earlier: list[Order], first: Order):
        counts = [len(blocks) for _, blocks in first]
        section_orders = math.factorial(len(first))
        structures = section_orders * math.prod(map(math.factorial, counts))
        self.shape: Callable[[Order], tuple] | None = None
        if len({_sections(o) for o in earlier}) < section_orders:
            self.shape = _sections
        elif len({_structure(o) for o in earlier}) < structures:
            self.shape = _structure
        self.taken = {self.shape(o) for o in earlier} if self.shape else set()
        self.earlier = [flat(o) for o in earlier]
        self.allowed = math.floor(len(flat(first)) * SAME_NUMBER_SHARE)

    def cost(self, order: Order) -> float:
        ids = flat(order)
        over = sum(max(0, same_places(ids, other) - self.allowed) for other in self.earlier)
        identical = sum(ids == other for other in self.earlier)
        repeated = bool(self.shape and self.shape(order) in self.taken)
        return 10_000 * identical + 5_000 * repeated + 1_000 * over


def same_places(a: list[str], b: list[str]) -> int:
    return sum(x == y for x, y in zip(a, b))


def _page_cost(plan: Plan) -> tuple[float, float]:
    """A page counts as 100 cm of gap; a gap over GOOD_GAP also costs 20 times its excess squared."""
    gaps = [g / CM for _, g in plan.gaps]
    over = [max(0.0, g - GOOD_GAP / CM) for g in gaps]
    return 100 * plan.pages + sum(gaps) + plan.uneven / CM + 20 * sum(x * x for x in over), max(over, default=0.0)


def _changed(order: Order, kinds: list[str], rng: random.Random) -> Order:
    kind = rng.choice(kinds)
    new = list(order)
    if kind == "sections":
        _swap_or_move(new, rng)
        return new
    if kind == "blocks":
        s = rng.choice([s for s, (_, blocks) in enumerate(order) if len(blocks) > 1])
        blocks = list(order[s][1])
        _swap_or_move(blocks, rng)
        new[s] = (order[s][0], blocks)
        return new
    s, b = rng.choice([(s, b) for s, (_, blocks) in enumerate(order) for b, (_, ids) in enumerate(blocks) if len(ids) > 1])
    blocks = list(order[s][1])
    ids = list(blocks[b][1])
    _swap_or_move(ids, rng)
    blocks[b] = (blocks[b][0], ids)
    new[s] = (order[s][0], blocks)
    return new


def _swap_or_move(things: list, rng: random.Random) -> None:
    a, b = rng.sample(range(len(things)), 2)
    if rng.random() < 0.5:
        things[a], things[b] = things[b], things[a]
    else:
        things.insert(b, things.pop(a))


def first_order(blocks: list[Block]) -> Order:
    """Sections and blocks in the order of the specification."""
    order: Order = []
    for b, block in enumerate(blocks):
        if not order or order[-1][0] != block.section:
            order.append((block.section, []))
        order[-1][1].append((b, list(block.ids)))
    return order


def fit_set(paper: Paper, earlier: list[Order], rng: random.Random, on_try=lambda done: None) -> Order:
    """An order for the next set. The first set keeps the sections and sources in the order the
    specification gives them; only its questions move."""
    base = first_order(paper.blocks)
    rules = _Rules(earlier, base)
    kinds = []
    if any(len(ids) > 1 for _, blocks in base for _, ids in blocks):
        kinds.append("questions")
    if earlier and any(len(blocks) > 1 for _, blocks in base):
        kinds.append("blocks")
    if earlier and len(base) > 1:
        kinds.append("sections")

    # About the fewest pages any order can use; the search stops early once it gets there.
    used = sum((paper.heights[i] + QUESTION_GAP) / (2 if b.columns else 1) for b in paper.blocks for i in b.ids)
    used += sum(box.height + box.after for s, blocks in base for n, (b, _) in enumerate(blocks) for box in paper.head(s if n == 0 else None, b, 1, 1, 1))
    least = used / (paper.limit + QUESTION_GAP)

    best, best_cost = None, math.inf
    for climb in range(CLIMBS):
        order = _shuffled(base, rng, everything=bool(earlier))
        cost = rules.cost(order) + _page_cost(paginate(paper, order))[0]
        if cost < best_cost:
            best, best_cost = order, cost
        for step in range(TRIES if kinds else 0):
            candidate = _changed(order, kinds, rng)
            rule_cost = rules.cost(candidate)
            plan = paginate(paper, candidate)
            page_cost, over = _page_cost(plan)
            new = rule_cost + page_cost
            temperature = 30 * (0.02 / 30) ** (step / TRIES)
            if new <= cost or rng.random() < math.exp((cost - new) / temperature):
                order, cost = candidate, new
                if cost < best_cost:
                    best, best_cost = order, cost
                    if not rule_cost and not over and plan.pages <= math.ceil(least):
                        return best
            if step % 250 == 0:
                on_try((climb + step / TRIES) / CLIMBS)
    return best


def _shuffled(base: Order, rng: random.Random, *, everything: bool) -> Order:
    order = [(s, [(b, rng.sample(ids, len(ids))) for b, ids in blocks]) for s, blocks in base]
    if everything:
        order = [(s, rng.sample(blocks, len(blocks))) for s, blocks in order]
        rng.shuffle(order)
    return order


def set_warnings(orders: list[Order], labels: list[str], plans: list[Plan]) -> list[str]:
    warnings = []
    allowed = math.floor(len(flat(orders[0])) * SAME_NUMBER_SHARE)
    for a in range(len(orders)):
        for b in range(a + 1, len(orders)):
            same = same_places(flat(orders[a]), flat(orders[b]))
            if same == len(flat(orders[a])):
                warnings.append(f"Sets {labels[a]} and {labels[b]} have the same order: there are too few questions to make them differ.")
            elif same > allowed:
                s = "" if same == 1 else "s"
                warnings.append(f"Sets {labels[a]} and {labels[b]} print {same} question{s} at the same number: there are too few questions to avoid it.")
    for label, plan in zip(labels, plans):
        for page, gap in plan.gaps:
            if gap > WARN_GAP:
                where = f"Set {label}, page {page + 1}" if len(labels) > 1 else f"Page {page + 1}"
                warnings.append(f"{where}: {gap / CM:.0f} cm is left empty at the foot, because the next question doesn't fit there.")
    return warnings
