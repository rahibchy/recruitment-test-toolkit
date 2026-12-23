import pytest
from samples import question

from assembler.questions import can_shuffle, clean, fingerprint, question_problems, reorder_options, right_answer
from assembler.typeset import Text, unsupported


def test_reordering_moves_the_key_and_the_reasons():
    q = clean(question("Q", ["one", "two", "three"], "B", wrong={"A": "not one", "C": "not three"}))
    new = reorder_options(q, "CAB")
    assert [o["runs"][0]["text"] for o in new["options"]] == ["three", "one", "two"]
    assert [o["label"] for o in new["options"]] == ["A", "B", "C"]
    assert new["key"] == "C"
    assert new["wrong_reasons"] == {"A": "not three", "B": "not one"}
    assert fingerprint(new) == fingerprint(q)


@pytest.mark.parametrize("last", ["None of these", "All of the above", "Both A and B", "None of the other options", "Neither (A) nor (B)", "All of these options.", "Any of the above is possible", "None of these is correct", "All of these are true", "None of these statements follows", "Both statements above", "None", "Both", "None of them", "All four", "a and b", "Both a) and b)", "A) 12%", "b. Rome"])
def test_options_that_depend_on_their_place_are_not_shuffled(last):
    assert not can_shuffle(clean(question("Q", ["one", "two", last], "C")))


@pytest.mark.parametrize("last", ["Some of those people would be free", "Both food and drink", "Vitamin C", "A café", "All drivers hold a certificate"])
def test_ordinary_options_are_shuffled(last):
    assert can_shuffle(clean(question("Q", ["one", "two", last], "C")))


@pytest.mark.parametrize("text", ["Option B is too strong.", "As (C) shows, this fails.", "B is wrong because it repeats the claim.", "The last option goes too far.", "The answer is C because Oslo is the seat of government.", "Correct answer: B.", "B. Paris is the capital.", "So option b is right.", "The correct choice is therefore B.", "Eliminate A, C, D.", "The answer is a.", "A misstates the passage."])
def test_an_explanation_that_names_letters_stops_shuffling(text):
    assert not can_shuffle(clean(question("Q", ["one", "two"], "A", explanation=text)))


@pytest.mark.parametrize("text", ["A company that buys more pays less.", "The answer is a whole number.", "Total = 3 × $4 = $12.", ""])
def test_an_ordinary_explanation_does_not_stop_shuffling(text):
    assert can_shuffle(clean(question("Q", ["one", "two"], "A", explanation=text)))


def test_pictured_options_are_not_shuffled():
    assert not can_shuffle(clean(question("Q", ["", ""], "A", layout="image")))


def test_a_fixed_order_is_kept():
    q = clean({**question("Q", ["is", "are", "was"], "B"), "fixed_order": True})
    assert q["fixed_order"] and not can_shuffle(q)


def test_options_marked_in_the_sentence():
    q = clean(question("Q", ["the", "the", "No error"], "C", layout="inline"))
    assert not question_problems(q) and not can_shuffle(q)
    assert right_answer(q) == "C"


def test_characters():
    assert unsupported("√ ² ³ ≤ ≥ ≠ ≈ × ÷ − ± π ° ∠ Δ θ ½ ∞ → $ € £ ¥ ₹ ₽ ₩ ₺ ₪ ฿ é ł ş Ω Ж “ ” … \u00a0") == []
    assert unsupported("ok 中 ع x\u0304 ব") == ["中", "ع", "\u0304", "ব"]
    assert question_problems(question("Q", ["中", "two"], "A")) == ["it uses characters the fonts can't print: 中 (U+4E2D)"]


def test_lines_break_at_spaces_and_never_exceed_the_width():
    text = Text("The quick brown fox jumps over a well-known lazy dog " * 5 + "x" * 200, 120, size=10)
    assert all(w <= 120.001 for w in text.line_widths)
    words = " ".join("".join(s[0] for s in line) for line in text.lines)
    assert words.startswith("The quick brown fox jumps")
    assert words.replace(" ", "").count("lazydog") == 5


def test_bold_italic_and_symbols_use_fonts_that_have_them():
    line = Text([{"text": "a → b ∠", "italic": True}], 500, size=10).lines[0]
    assert [(s[0], s[1]) for s in line] == [("a ", "Serif-Italic"), ("→", "Serif"), (" b ", "Serif-Italic"), ("∠", "Symbols")]


def test_a_ratio_is_not_broken():
    for width in range(60, 200, 7):
        lines = ["".join(s[0] for s in line) for line in Text("What is the ratio 13 : 27 in its lowest terms?", width, size=10).lines]
        assert any("13 : 27" in line for line in lines)
