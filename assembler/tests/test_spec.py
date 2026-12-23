import json

import pytest
from conftest import full_spec
from samples import logo

from assembler import AssemblerError, Marking, Section, Source, TestSpec, allocation
from assembler.select import allocate


def fields(spec):
    return [p.field for p in spec.problems()]


def test_a_sound_spec_has_no_problems():
    assert full_spec(logo=logo()).problems() == []


def test_yaml_and_json_round_trip():
    spec = full_spec(logo=logo(), organisation="Café & Co", sections=[Section("One", [Source("a", 3, ["Percents"])], difficulty={"Easy": 100})])
    assert TestSpec.from_yaml(spec.to_yaml()) == spec
    assert TestSpec.from_yaml(json.dumps(spec.to_dict())) == spec


def test_logo_can_be_a_path(tmp_path):
    (tmp_path / "logo.png").write_bytes(logo())
    assert TestSpec.from_yaml("logo: logo.png", folder=tmp_path).logo == logo()
    with pytest.raises(AssemblerError, match="can't be opened"):
        TestSpec.from_yaml("logo: missing.png", folder=tmp_path)


def test_unknown_and_missing_settings_are_named():
    with pytest.raises(AssemblerError) as error:
        TestSpec.from_yaml("titel: x\nsections:\n  - name: One\n    sources:\n      - {pool: a, cuont: 3}")
    assert [p.field for p in error.value.problems] == ["titel", "sections[0].sources[0].cuont", "sections[0].sources[0].count"]


@pytest.mark.parametrize("text", ["", "just words", "- a\n- b", "a: [", "sections: 5", "sections: [3]"])
def test_text_that_is_not_a_spec(text):
    with pytest.raises(AssemblerError):
        TestSpec.from_yaml(text)


def test_every_problem_is_reported_with_its_place():
    spec = TestSpec(
        title=" ", duration_minutes=0, sets=0, paper_size="A5", difficulty={"Easy": 50, "Medium": 30, "Hard": 10}, marking=Marking(0, -1),
        logo=b"not a picture", candidate_fields=["Name", ""], seed=-1, instructions=["বাংলা"],
        sections=[Section("One", [Source("a", 0)]), Section("one", [])],
    )  # fmt: skip
    assert set(fields(spec)) == {
        "title", "duration_minutes", "sets", "paper_size", "difficulty", "marking.correct", "marking.wrong", "logo", "candidate_fields[1]", "seed",
        "instructions[0]", "sections[0].sources[0].count", "sections[1].name", "sections[1].sources",
    }  # fmt: skip
    assert all(p.message.endswith((".", "”.")) or "characters" in p.message for p in spec.problems())


def test_no_sections_and_too_many_questions():
    assert fields(TestSpec()) == ["sections"]
    assert fields(TestSpec(sections=[Section("A", [Source("a", 150), Source("b", 51)])])) == ["sections"]


@pytest.mark.parametrize(
    "count, mix, expected",
    [(6, (30, 50, 20), (2, 3, 1)), (25, (30, 50, 20), (8, 12, 5)), (3, (50, 0, 50), (1, 0, 2)), (1, (0, 0, 100), (0, 0, 1)), (7, (100, 0, 0), (7, 0, 0))],
)
def test_allocation_rounds_and_adds_up(count, mix, expected):
    assert tuple(allocate(count, dict(zip(("Easy", "Medium", "Hard"), mix))).values()) == expected


def test_a_section_mix_overrides_the_test_mix():
    spec = TestSpec(sections=[Section("A", [Source("a", 10)]), Section("B", [Source("a", 4)], difficulty={"Hard": 100})])
    assert allocation(spec) == [{"Easy": 3, "Medium": 5, "Hard": 2}, {"Easy": 0, "Medium": 0, "Hard": 4}]
