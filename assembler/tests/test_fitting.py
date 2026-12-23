import random

import pytest
from conftest import full_spec
from samples import all_levels, figures, numbers

from assembler import Section, Source, TestSpec
from assembler.fitting import Paper, first_order, fit_set, flat, make_blocks, paginate, stretch
from assembler.select import select


def paper_for(spec, pools):
    chosen, _ = select(spec, pools, random.Random(1))
    return Paper(spec, make_blocks(spec, chosen), {q["id"]: q for part in chosen for q in part})


def assert_sound(paper, plan, order):
    """Nothing overlaps, nothing runs past the foot, and everything is there in order."""
    assert [i for *_, i in plan.questions] == flat(order)
    width, column = paper.page.text_width, paper.page.column_width
    wide = {i for b in paper.blocks if not b.columns for i in b.ids}
    things = [(p, x, y, x + (width if i in wide else column), y + paper.heights[i]) for p, x, y, i in plan.questions]
    things += [(p, x, y, x + width, y + box.height) for p, x, y, box in plan.boxes]
    for p, x, y, x2, y2 in things:
        assert 1 <= p <= plan.pages and y >= 0 and y2 <= paper.limit + 1e-6
        for q, u, v, u2, v2 in things:
            if (p, x, y) != (q, u, v) and p == q and x < u2 and u < x2:
                assert y2 <= v + 1e-6 or v2 <= y + 1e-6
    # No bar or directions at the foot of a page without a question below it.
    for p, _, y, box in plan.boxes:
        if box is not paper.end:
            assert any(q == p and v > y for q, _, v, _ in plan.questions)
    end_page = next(p for p, *_, box in plan.boxes if box is paper.end)
    assert any(p == end_page for p, *_ in plan.questions)


@pytest.mark.parametrize("seed", range(12))
def test_random_orders_are_placed_soundly(pools, seed):
    paper = paper_for(full_spec(), pools)
    rng = random.Random(seed)
    order = [(s, [(b, rng.sample(ids, len(ids))) for b, ids in rng.sample(blocks, len(blocks))]) for s, blocks in first_order(paper.blocks)]
    rng.shuffle(order)
    plan = paginate(paper, order)
    assert_sound(paper, plan, order)
    stretched = stretch(paper, plan)
    assert_sound(paper, stretched, order)
    assert [(p, i) for p, *_, i in stretched.questions] == [(p, i) for p, *_, i in plan.questions]


@pytest.mark.parametrize("count", range(1, 16))
def test_figures_alone_at_every_count(count):
    spec = TestSpec(sections=[Section("Figures", [Source("a", count)])], difficulty=None)
    paper = paper_for(spec, {"a": all_levels(figures, 3) + figures(8, size=(1740, 1440), prefix="TALL")})
    order = first_order(paper.blocks)
    assert_sound(paper, stretch(paper, paginate(paper, order)), order)


def test_wide_figures_get_the_full_width():
    spec = TestSpec(sections=[Section("Figures", [Source("a", 4)])], difficulty=None)
    paper = paper_for(spec, {"a": figures(2, size=(2600, 500), prefix="WIDE") + figures(2)})
    assert [(b.columns, len(b.ids)) for b in paper.blocks] == [(False, 2), (True, 2)]


def test_the_search_improves_on_a_random_order_and_repeats():
    spec = TestSpec(sections=[Section("Numbers", [Source("a", 30)])], difficulty=None)
    paper = paper_for(spec, {"a": numbers(40)})
    order = fit_set(paper, [], random.Random(5))
    assert order == fit_set(paper, [], random.Random(5))
    fitted = paginate(paper, order)
    others = []
    for seed in range(30):
        ids = random.Random(seed).sample(flat(order), 30)
        others.append(paginate(paper, [(0, [(0, ids)])]))
    assert fitted.pages <= min(p.pages for p in others)
    assert max(g for _, g in fitted.gaps) <= sorted(max(g for _, g in p.gaps) for p in others)[3]
