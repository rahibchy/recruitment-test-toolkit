"""The bank held in memory must behave as the assembler's own saved one does."""

import copy

import pytest
from assembler import AssemblerError, sample_bank
from conftest import good_row, workbook
from assembler import import_bank

from ui import show
from ui.storage import SavedBank, SessionBank


def test_both_banks_agree(tmp_path):
    banks = [SessionBank(), SavedBank(tmp_path / "bank.sqlite")]
    sample = sample_bank()
    corrected = copy.deepcopy(sample[0])
    corrected["explanation"] = "Corrected."
    own = import_bank(workbook(good_row(1), good_row(2, difficulty="Hard")), "mine.xlsx").questions
    broken = {**copy.deepcopy(own[0]), "key": "F"}

    def results(bank):
        yield bank.add(sample)
        yield bank.add(sample)
        yield bank.add([corrected, *own])
        with pytest.raises(AssemblerError):
            bank.add([broken])
        yield bank.questions()
        yield bank.questions(type="general", difficulty="Hard")
        yield bank.questions(search="PAD COSTS")
        yield bank.delete([own[0]["id"], "no such question"])
        yield bank.questions()

    for one, other in zip(*map(results, banks), strict=True):
        assert one == other


def test_revision_changes_with_the_bank(tmp_path):
    for bank in (SessionBank(), SavedBank(tmp_path / "bank.sqlite")):
        before = bank.revision
        bank.add(sample_bank())
        assert bank.revision != before


def test_text_is_shown_not_interpreted():
    q = sample_bank()[0]
    q["stem"] = [{"type": "paragraph", "runs": [{"text": "<script>x</script> $5 or $6", "bold": True}], "indent": False}]
    html = show.question(q, 1, answers=False)
    assert "<b>&lt;script&gt;x&lt;/script&gt; $5 or $6</b>" in html
    assert show.file_name("a/b: c?", ".zip") == "a b c.zip"
