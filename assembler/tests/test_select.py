import random
from collections import Counter

import pytest
from samples import all_levels, numbers, question

from assembler import AssemblerError, Section, Source, TestSpec, check
from assembler.questions import fingerprint
from assembler.select import select


def spec_of(*counts, difficulty=None, pool="a", **more):
    return TestSpec(sections=[Section(f"S{n}", [Source(pool, count, **more)]) for n, count in enumerate(counts)], difficulty=difficulty)


def run(spec, pools, seed=1):
    return select(spec, pools, random.Random(seed))


def test_the_mix_is_met_and_nothing_repeats():
    pool = all_levels(numbers, 20)
    chosen, warnings = run(spec_of(10, 10, difficulty={"Easy": 30, "Medium": 50, "Hard": 20}), {"a": pool})
    for questions in chosen:
        assert Counter(q["difficulty"] for q in questions) == {"Easy": 3, "Medium": 5, "Hard": 2}
    assert len({q["id"] for part in chosen for q in part}) == 20
    assert warnings == []


def test_same_seed_same_questions_whatever_order_the_pool_is_in():
    pool = all_levels(numbers, 20)
    ids = lambda pool, seed: [q["id"] for q in run(spec_of(10), {"a": pool}, seed)[0][0]]  # noqa: E731
    assert ids(pool, 1) == ids(pool[::-1], 1)
    assert ids(pool, 1) != ids(pool, 2)


def test_templates_do_not_repeat_even_when_only_one_choice_avoids_it():
    # The Medium place can only take T1, so the Easy place must leave T1 alone.
    pool = [question("E1", "12", "A", template="T1", difficulty="Easy"), question("E2", "34", "A", template="T2", difficulty="Easy"), question("M1", "56", "A", template="T1")]
    for seed in range(20):
        chosen, warnings = run(spec_of(2, difficulty={"Easy": 50, "Medium": 50}), {"a": pool}, seed)
        assert {q["id"] for q in chosen[0]} == {"E2", "M1"}
        assert warnings == []


def test_unavoidable_template_repeats_are_allowed_with_a_warning():
    pool = [question(f"Q{n}", [f"{n}a", f"{n}b"], "A", template=f"T{n % 2}") for n in range(6)]
    chosen, warnings = run(spec_of(3), {"a": pool})
    assert {q["template"] for q in chosen[0]} == {"T0", "T1"}
    assert len(warnings) == 1 and "1 question is a variation" in warnings[0]


def test_unknown_template_is_not_a_shared_template():
    assert run(spec_of(4), {"a": numbers(4, templates=False)})[1] == []


def test_the_same_question_under_two_ids_is_used_once():
    one = question("Q1", ["x", "y"], "A", stem=[{"type": "paragraph", "runs": [{"text": "Same?"}]}])
    pool = [one, {**one, "id": "Q2"}]
    with pytest.raises(AssemblerError, match="needs 2 questions, but only 1 can be used"):
        run(spec_of(2), {"a": pool})
    with pytest.raises(AssemblerError, match="need the same ones"):
        select(TestSpec(sections=[Section("A", [Source("a", 1), Source("b", 1)])], difficulty=None), {"a": [one], "b": [pool[1]]}, random.Random(1))


def test_copies_with_different_answers_are_refused():
    one = question("Q1", ["x", "y"], "A", stem=[{"type": "paragraph", "runs": [{"text": "Same?"}]}])
    with pytest.raises(AssemblerError, match="Q1 and Q2 are the same question with different answers"):
        run(spec_of(1), {"a": [one, {**one, "id": "Q2", "key": "B"}]})


def test_shortages_missing_pools_and_bad_questions_are_explained():
    spec = spec_of(4, difficulty={"Hard": 100})
    problems = check(spec, {"a": numbers(5, "Hard")[:3]})
    assert [(p.field, p.message) for p in problems] == [("sections[0].sources[0]", "Section “S0”, a needs 4 Hard questions, but only 3 can be used.")]
    assert check(spec, {})[0].field == "sections[0].sources[0].pool"
    bad = [question("Q1", ["x", "x"], "C"), question("Q2", ["x", "y"], "A", difficulty="Tough"), {"id": "Q3"}]
    messages = [p.message for p in check(spec, {"a": bad})]
    assert len(messages) == 3 and "not one of its options" in messages[0] and "are the same" in messages[0] and "Tough" in messages[1]


def test_topics_limit_a_source():
    chosen, _ = run(spec_of(3, topics=["tables"]), {"a": numbers(20)})
    assert {q["topic"] for q in chosen[0]} == {"Tables"}


class Generator:
    """Stands in for a question generator: templates repeat every `kinds` questions."""

    def __init__(self, kinds=1000):
        self.kinds, self.calls = kinds, []

    def __call__(self, counts, *, topics=None, seed=None, exclude=(), on_progress=None):
        self.calls.append((dict(counts), topics, seed, exclude))
        if counts.get("Hard", 0) > 5:
            raise ValueError("Only 5 Hard questions can be made.")
        made = []
        for d, n in counts.items():
            for _ in range(n):
                k = len(exclude) + len(made)
                made.append(question(f"G{seed}-{k}", [f"{seed}{k}a", f"{seed}{k}b"], "A", difficulty=d, template=f"T{k % self.kinds}"))
        return made


def test_generators_are_called_as_the_format_says():
    generate = Generator()
    chosen, warnings = run(spec_of(10, 4, difficulty={"Easy": 50, "Medium": 50}, topics=["Percents"]), {"a": generate})
    assert [len(c) for c in chosen] == [10, 4] and warnings == []
    assert generate.calls[0][:2] == ({"Easy": 5, "Medium": 5}, ["Percents"])
    assert len(generate.calls) == 2 and len(generate.calls[1][3]) == 10  # what was made is excluded


def test_generators_get_a_second_chance_to_avoid_repeats():
    generate = Generator(kinds=3)
    chosen, warnings = run(spec_of(3, 3), {"a": generate})
    assert len(generate.calls) == 3 and len(warnings) == 1
    assert len({fingerprint(q) for part in chosen for q in part}) == 6


def test_a_generator_that_cannot_deliver_is_reported():
    spec = spec_of(6, difficulty={"Hard": 100})
    assert check(spec, {"a": Generator()}) == []  # checking never calls a generator
    with pytest.raises(AssemblerError, match="S0.*Only 5 Hard") as error:
        run(spec, {"a": Generator()})
    assert error.value.problems[0].field == "sections[0].sources[0]"


def test_the_same_subject_under_two_templates_is_reported_within_one_type():
    pool = [{**question(f"Q{n}", [f"{n}a", f"{n}b"], "A", template=f"T{n}"), "scenario": "frost"} for n in range(2)]
    assert len(run(spec_of(1, 1), {"a": pool})[1]) == 1
    pool[1]["type"] = "other"  # the same name for a subject in another type is different material
    assert run(spec_of(1, 1), {"a": pool})[1] == []


def test_a_question_that_shares_a_subject_is_swapped_for_one_that_does_not():
    pool = [{**question(f"Q{n}", [f"{n}a", f"{n}b"], "A", template=f"T{n}"), "scenario": s} for n, s in enumerate(("frost", "frost", "rain"))]
    for seed in range(20):
        chosen, warnings = run(spec_of(1, 1), {"a": pool}, seed)
        assert sorted(q["scenario"] for part in chosen for q in part) == ["frost", "rain"] and warnings == []
