"""The app as a user meets it: every page, with its fields filled in and its buttons pressed."""

import json
import re
import zipfile
from io import BytesIO
from pathlib import Path

import english_engine
import pytest
import reasoning_engine
from conftest import good_row, ok, page, words, workbook
from streamlit.testing.v1 import AppTest

from ui import draft, pools, storage

ROOT = Path(__file__).parent.parent


def test_first_launch_shows_the_paper():
    at = ok(AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run())
    assert at.session_state.t_preview["pack"].files["Set A - Question paper.pdf"].startswith(b"%PDF")
    assert "20 questions, 2 sets, 45 minutes" in words(at)


def test_make_a_test_then_change_a_setting():
    at = ok(page("build").run())
    shown = at.session_state.t_preview["pack"]
    ok(at.button(key="make").click().run())
    pack = at.session_state.t_made["pack"]
    assert "Test made" in words(at)
    assert pack.files == shown.files, "the preview is the test"
    assert [t["reference"] for t in at.session_state.tests.values()] == [pack.reference]

    ok(at.text_input(key="t_title").set_value("Another title").run())
    assert "out of date" in words(at)
    assert at.session_state.t_made["pack"] is pack
    assert at.session_state.t_preview["pack"].sets[0].question_ids == pack.sets[0].question_ids, "a new title keeps the questions"


def test_preview_of_many_sets_is_the_paper_that_gets_made():
    at = page("build")
    ok(at.run())
    ok(at.number_input(key="t_sets").set_value(4).run())
    first = at.session_state.t_preview["pack"].sets[0]
    ok(at.button(key="make").click().run())
    made = at.session_state.t_made["pack"]
    assert len(made.sets) == 4
    assert (made.sets[0].question_ids, made.sets[0].answers) == (first.question_ids, first.answers)


def test_currency_marks_and_logo_reach_the_paper(picture):
    at = ok(page("build").run())
    at.session_state.t_logo = {"name": "logo.png", "data": picture}
    at.session_state.t_currency = "€"
    at.session_state.t_marks = True
    at.session_state.t_seed = "100000"  # fixed: about 1 random paper in 25 has no money question
    ok(at.run())
    record = at.session_state.t_preview["pack"].record
    assert record["spec"]["logo_base64"] and record["spec"]["marking"] == {"correct": 1.0, "wrong": 0.25}
    text = json.dumps(record["questions"], ensure_ascii=False)
    assert "€" in text and "$" not in text


@pytest.mark.parametrize(
    ("key", "value", "message"),
    [
        ("t_title", "", "The title is empty."),
        ("t_title", "পরীক্ষা", "characters the fonts can't print"),
        ("t_seed", "abc", "The seed should be a whole number"),
    ],
)
def test_problems_are_named_and_stop_the_test(key, value, message):
    at = ok(page("build").run())
    at.session_state[key] = value
    ok(at.run())
    assert words(at).count(message) == 2, "beside the field and where the paper would be"
    ok(at.button(key="make").click().run())
    assert "The test wasn't made" in words(at) and "t_made" not in at.session_state
    at.session_state[key] = draft.DEFAULTS[key]
    ok(at.run())
    assert "To fix" not in words(at)


def test_currencies_that_cannot_be_used():
    assert "can't print ৳" in draft.currency_problem("৳")
    assert "must not contain digits" in draft.currency_problem("5")
    assert not any(map(draft.currency_problem, [*pools.CURRENCIES, "CHF"]))


def test_impossible_requests_are_explained():
    at = ok(page("build").run())
    ok(at.number_input(key="s0_count").set_value(200).run())
    assert "the most is 200" in words(at)
    at.session_state.s0_topics = ["Coordinate geometry"]
    at.session_state.t_mix = (0, 0)  # all hard
    ok(at.number_input(key="s0_count").set_value(180).run())
    assert len(re.findall(r"Only \d+ different Hard questions could be made for Coordinate geometry", words(at))) == 2


def test_sections_can_be_added_moved_and_removed():
    at = ok(page("build").run())
    ok(at.text_input(key="s0_name").set_value("Sums").run())
    ok(at.button(key="section_add").click().run())
    ok(at.button(key="s0_down").click().run())
    assert [at.session_state[f"s{r}_name"] for r in at.session_state.t_rows] == [
        "Sentence correction", "Sums", "Critical reasoning", "Abstract reasoning", "Numerical reasoning",
    ]  # fmt: skip
    ok(at.selectbox(key="s4_source").set_value(pools.ABSTRACT).run())
    assert at.session_state.s4_name == "Abstract reasoning 2", "a name nobody typed follows the source"
    ok(at.text_input(key="s4_name").set_value("sums").run())
    assert "another section is already called" in words(at)
    ok(at.button(key="s4_remove").click().run())
    ok(at.button(key="s0_remove").click().run())
    assert len(at.session_state.t_preview["pack"].sets[0].answers) == 14


@pytest.mark.parametrize(("name", "key"), [("numerical", "n"), ("abstract", "a")])
def test_generator_pages(name, key):
    at = ok(page(name).run())
    first = at.session_state[f"{key}_made"]
    assert len(first["questions"]) == sum(at.session_state[f"{key}_{level}"] for level in ("Easy", "Medium", "Hard")), "opens with questions"
    ok(at.run())
    assert at.session_state[f"{key}_made"] is first, "they stay until Make questions is pressed"
    ok(at.button(key=f"{key}_make").click().run())
    made = at.session_state[f"{key}_made"]
    assert [q["id"] for q in made["questions"]] != [q["id"] for q in first["questions"]]
    assert "Correct answer" not in words(at), "answers start hidden"
    ok(at.toggle(key=f"{key}_answers").set_value(True).run())
    assert words(at).count("Correct answer") == len(made["questions"])
    ok(at.button(key=f"{key}_send").click().run())
    assert len(at.session_state.bank.questions()) == len(made["questions"])

    ok(at.text_input(key=f"{key}_seed").set_value(str(made["seed"])).run())
    ok(at.button(key=f"{key}_make").click().run())
    assert [q["id"] for q in at.session_state[f"{key}_made"]["questions"]] == [q["id"] for q in made["questions"]]


@pytest.mark.parametrize(("name", "key", "engine"), [("english", "e", english_engine), ("reasoning", "r", reasoning_engine)])
def test_every_written_type_has_a_working_page(name, key, engine):
    at = ok(AppTest.from_string(f"from ui.views import written\nwritten.{name}()", default_timeout=60).run())
    for n, (kind, form) in enumerate(engine.FORMATS.items()):
        at.session_state[f"{key}_kind"] = kind
        ok(at.run())
        made = at.session_state[f"{key}{n}_made"]["questions"]
        assert {q["type"] for q in made} == {kind}
        ok(at.toggle(key=f"{key}{n}_answers").set_value(True).run())
        assert words(at).count("Correct answer") == len(made), form.name


def test_no_two_types_share_a_template_name():
    """The builder takes two questions with the same template for variations of one another."""
    names = [row["template"] for maker in pools.MAKERS.values() for row in maker.catalogue()]
    assert len(names) == len(set(names))


def test_every_source_can_fill_a_section():
    """Every type the app can make goes into one paper, with nothing taken from the question bank."""
    at = ok(page("build").run())
    for row, source in zip(list(at.session_state.t_rows), [s for s in pools.MAKERS if s not in (pools.NUMERICAL, pools.ABSTRACT)]):
        ok(at.selectbox(key=f"s{row}_source").set_value(source).run())
    assert len({q["type"] for q in at.session_state.t_preview["pack"].record["questions"]}) == 4


def test_questions_the_papers_cannot_print_are_kept_out_of_the_bank():
    at = page("numerical")
    at.session_state.n_currency = "৳"
    at.session_state.n_seed = "100000"  # fixed: a draw with money questions, which is what cannot be printed
    ok(at.run())
    ok(at.button(key="n_make").click().run())
    ok(at.button(key="n_send").click().run())
    assert "Nothing was added to the question bank" in words(at) and "৳" in words(at)
    assert not at.session_state.bank.questions()


def test_numerical_page_explains_impossible_requests():
    at = ok(page("numerical").run())
    for level in ("Easy", "Medium", "Hard"):
        at.number_input(key=f"n_{level}").set_value(0)
    ok(at.button(key="n_make").click().run())
    assert "Ask for at least one question." in words(at)
    at.session_state.n_topics = ["Interest"]
    at.session_state.n_Hard = 200
    ok(at.run())
    ok(at.button(key="n_make").click().run())
    assert re.search(r"Only \d+ different Hard questions could be made for Interest", words(at))


def upload(at, name, data):
    at.file_uploader(key="bank_file_0").set_value((name, data, "application/octet-stream"))
    return ok(at.button(key="bank_add").click().run())


def test_upload_with_mistakes_names_the_rows():
    at = ok(page("bank").run())
    assert "The bank is empty" in words(at)
    upload(at, "mine.xlsx", workbook(good_row(1), good_row(2, answer="E"), good_row(3, difficulty="Tricky"), good_row(4)))
    text = words(at)
    assert "2 questions added from mine.xlsx" in text
    assert "<td>5</td><td>answer</td>" in text and "<td>6</td><td>difficulty</td>" in text
    assert "$5 and a pad costs $1" in text, "money is shown as typed"


def test_samples_are_deleted_and_own_questions_stay():
    at = ok(page("bank").run())
    upload(at, "mine.xlsx", workbook(good_row(1)))
    ok(at.button(key="bank_sample").click().run())
    assert len(at.session_state.bank.questions()) == 25
    ok(at.button(key="bank_unsample").click().run())
    assert [q["source"] for q in at.session_state.bank.questions()] == ["mine.xlsx"]
    assert not [b for b in at.button if b.key == "bank_unsample"]


def test_bank_questions_in_a_test_and_a_type_that_goes_missing():
    at = ok(page("bank").run())
    ok(at.button(key="bank_sample").click().run())
    assert "Sample question" in words(at)
    build = page("build")
    build.session_state.bank = at.session_state.bank
    ok(build.run())
    source = pools.BANK + "critical-reasoning"
    ok(build.selectbox(key="s0_source").set_value(source).run())
    ok(build.number_input(key="s0_count").set_value(10).run())
    assert "can be used." in words(build), "8 questions can't fill 10 places"
    ok(build.number_input(key="s0_count").set_value(6).run())
    assert {q["type"] for q in build.session_state.t_preview["pack"].record["questions"]} == {"critical-reasoning", "sentence-correction", "abstract"}
    build.session_state.bank.delete([q["id"] for q in build.session_state.bank.questions()])
    ok(build.run())
    assert "but has none." in words(build)


def test_rebuild_from_a_record():
    build = ok(page("build").run())
    pack = build.session_state.t_preview["pack"]
    at = ok(page("papers").run())
    assert "No tests yet" in words(at)
    at.file_uploader(key="record_0").set_value(("record.json", pack.files["record.json"], "application/json"))
    ok(at.button(key="rebuild").click().run())
    assert at.session_state.tests[pack.reference]["pack"].files == pack.files
    changed = {**pack.record, "sets": pack.record["sets"][:1]}
    for data, message in ((b"hello", "This isn't a test record"), (json.dumps(changed).encode(), "has been changed since it was saved")):
        at.file_uploader(key="record_1").set_value(("record.json", data, "application/json"))
        ok(at.button(key="rebuild").click().run())
        assert message in words(at)


def test_nothing_is_written_unless_asked(monkeypatch):
    build = ok(page("build").run())
    ok(build.button(key="make").click().run())
    assert not storage.DATA.exists()

    monkeypatch.setattr("sys.argv", ["app.py", "--save"])
    build = ok(page("build").run())
    ok(build.button(key="make").click().run())
    reference = build.session_state.t_made["pack"].reference
    later = ok(page("papers").run())  # a new session finds it
    assert reference in words(later)
    files = storage.test_files(storage.tests()[0])
    assert files == build.session_state.t_made["pack"].files
    bank = ok(page("bank").run())
    ok(bank.button(key="bank_sample").click().run())
    assert "24 questions in the bank" in words(ok(page("bank").run()))


def test_downloads_open():
    from ui.views.papers import _zip

    build = ok(page("build").run())
    pack = build.session_state.t_preview["pack"]
    for data in (pack.zip(), _zip(pack.files)):
        with zipfile.ZipFile(BytesIO(data)) as archive:
            assert archive.testzip() is None and set(archive.namelist()) == set(pack.files)


def test_the_two_written_engines_share_the_same_base():
    """core.py, export.py and word.py are copies, so that each engine can be installed alone."""
    for name in ("core.py", "export.py", "word.py"):
        a, b = ((ROOT / package / "src" / f"{package}_engine" / name).read_text(encoding="utf-8") for package in ("english", "reasoning"))
        assert re.sub("(?i)english|reasoning", "x", a) == re.sub("(?i)english|reasoning", "x", b), name


def test_different_questions_can_be_had_after_the_test_is_made():
    at = ok(page("build").run())
    ok(at.button(key="make").click().run())
    first = at.session_state.t_made["pack"].sets[0].question_ids
    ok(at.button(key="redraw").click().run())
    assert at.session_state.t_preview["pack"].sets[0].question_ids != first


def test_a_title_with_a_soft_line_break_still_downloads(monkeypatch):
    saved = {}
    monkeypatch.setattr("ui.generator.download", lambda label, name, data, **more: saved.__setitem__(label, data))
    at = ok(page("numerical").run())
    ok(at.text_input(key="n_title").set_value("Round\x0bone").run())
    assert saved["Word"]().startswith(b"PK")
