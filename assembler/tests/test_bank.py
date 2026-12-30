import io
import zipfile

import openpyxl
import pytest
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from PIL import Image
from samples import figure, numbers

from assembler import Added, AssemblerError, BankStore, blank_template, import_bank, sample_bank
from assembler.bank import COLUMNS
from assembler.questions import can_shuffle, plain, question_problems
from assembler.typeset import Picture

GOOD = {"type": "logic", "difficulty": "easy", "question": "Which?", "option A": "one", "option B": "two", "option C": "three", "answer": "b"}


def workbook(*rows, columns=COLUMNS, formats=None):
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.append(columns)
    for r, row in enumerate(rows, start=2):
        for c, name in enumerate(columns, start=1):
            if name in row:
                sheet.cell(r, c).value = row[name]
                if formats and name in formats:
                    sheet.cell(r, c).number_format = formats[name]
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def load(*rows, images=None, **more):
    return import_bank(workbook(*rows, **more), "mine.xlsx", images)


def csv_of(*lines):
    return ("\n".join(lines)).encode("utf-8-sig")


def test_a_good_row():
    result = load({**GOOD, "topic": "Sets", "explanation": "Because.", "answer": "(B)"})
    assert result.problems == []
    (q,) = result.questions
    assert (q["type"], q["topic"], q["difficulty"], q["key"], q["explanation"], q["source"]) == ("logic", "Sets", "Easy", "B", "Because.", "mine.xlsx")
    assert [plain(o["runs"]) for o in q["options"]] == ["one", "two", "three"]
    assert q["id"].startswith("BANK-") and q["template"] is None
    assert load(GOOD).questions[0]["id"] == load(GOOD).questions[0]["id"]


@pytest.mark.parametrize(
    "change, column, message",
    [
        ({"type": None}, "type", "The type is empty."),
        ({"question": "  "}, "question", "The question is empty."),
        ({"difficulty": "tricky"}, "difficulty", "The difficulty is “tricky”. Use Easy, Medium or Hard."),
        ({"answer": "D"}, "answer", "The answer is “D”. Use A, B or C."),
        ({"answer": "two"}, "answer", "The answer is “two”. Use A, B or C."),
        ({"option B": None}, "option B", "Option B is empty but a later option is filled in."),
        ({"option C": "one"}, "", "This question can't be used: two of its options are the same."),
        ({"image": "missing.png"}, "image", "The picture “missing.png” wasn't supplied with the file."),
        ({"option A": __import__("datetime").datetime(2024, 2, 1)}, "option A", "option A: Excel has turned this into a date or time. Format the cell as Text and type it again."),
        ({"question": "中?"}, "", "This question can't be used: it uses characters the fonts can't print: 中 (U+4E2D)."),
    ],
)
def test_row_problems(change, column, message):
    result = load({**GOOD, "question": "Fine?"}, {**GOOD, **change})
    assert len(result.questions) == 1
    assert (3, column, message) in [(p.row, p.column, p.message) for p in result.problems]


def test_repeats_and_blank_rows():
    result = load(GOOD, {}, GOOD, {**GOOD, "question": "Other?"})
    assert len(result.questions) == 2
    assert [str(p) for p in result.problems] == ["Row 4: This is the same question as row 2, so it was left out."]


def test_numbers_and_percentages_print_as_excel_shows_them():
    q = load({**GOOD, "option A": 12.0, "option B": 0.25, "option C": 1200}).questions[0]
    assert [plain(o["runs"]) for o in q["options"]] == ["12", "0.25", "1200"]
    q = load({**GOOD, "option A": 0.12, "option B": 0.125, "option C": 1}, formats={"option A": "0%", "option B": "0.0%", "option C": "0%"}).questions[0]
    assert [plain(o["runs"]) for o in q["options"]] == ["12%", "12.5%", "100%"]
    q = load({**GOOD, "option A": 12.5, "option B": 1234.5, "option C": 0.12345}, formats={"option A": "0.00", "option B": "#,##0.00", "option C": "0%"}).questions[0]
    assert [plain(o["runs"]) for o in q["options"]] == ["12.50", "1,234.50", "12%"]
    result = load({**GOOD, "option A": 1200}, formats={"option A": '"$"#,##0'})
    assert result.questions == [] and "Format the cell as Text" in result.problems[0].message


def test_the_same_question_with_another_answer_is_pointed_out():
    result = load(GOOD, {**GOOD, "answer": "C"})
    assert len(result.questions) == 1 and "row 2 but with a different answer" in result.problems[0].message


def test_a_corrected_question_replaces_the_old_one(tmp_path):
    store = BankStore(tmp_path / "bank.sqlite")
    store.add(load(GOOD).questions)
    assert store.add(load({**GOOD, "answer": "C", "explanation": "Fixed."}).questions) == Added(0, 1)
    (q,) = store.questions()
    assert (q["key"], q["explanation"]) == ("C", "Fixed.")


def test_formatting_from_excel_and_from_marks():
    rich = CellRichText("He ", TextBlock(InlineFont(u="single"), "go"), " home. 2 < 3")
    runs = load({**GOOD, "question": rich}).questions[0]["stem"][0]["runs"]
    assert [(r["text"], r.get("underline", False)) for r in runs] == [("He ", False), ("go", True), (" home. 2 < 3", False)]
    runs = load({**GOOD, "question": "He <u>go <b>now</b></u>. ____ 2 < 3"}).questions[0]["stem"][0]["runs"]
    assert runs == [{"text": "He "}, {"text": "go ", "underline": True}, {"text": "now", "underline": True, "bold": True}, {"text": ". ____ 2 < 3"}]


def test_passages_count_as_one_template():
    a, b, c = load(
        {**GOOD, "passage": "First.\nSecond.", "question": "Why?"}, {**GOOD, "passage": "First.\nSecond.", "question": "When?"}, {**GOOD, "passage": "Other.", "question": "Why?"}
    ).questions  # fmt: skip
    assert [plain(block["runs"]) for block in a["stem"]] == ["First.", "Second.", "Why?"]
    assert a["template"] == b["template"] != c["template"]


def test_pictures_from_a_mapping_or_a_zip():
    picture = figure(700, 400)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        archive.writestr("pictures/Chart1.PNG", picture)
    for images in ({"chart1.png": picture}, out.getvalue()):
        q = load({**GOOD, "image": "chart1.png"}, images=images).questions[0]
        assert q["images"] == {"chart1.png": picture} and q["options_layout"] == "list"
    assert "can't be read" in load({**GOOD, "image": "a.png"}, images={"a.png": b"no"}).problems[0].message
    assert "zip" in load(GOOD, images=b"no").problems[0].message


def test_options_drawn_in_the_picture():
    q = load({**GOOD, "option A": "A", "option B": "B", "option C": "C", "image": "a.png"}, images={"a.png": figure(700, 400)}).questions[0]
    assert q["options_layout"] == "image" and [o["runs"] for o in q["options"]] == [[], [], []]


def test_csv():
    data = csv_of("Type,Difficulty,Question,Option A,Option B,Answer,Notes", 'logic,Easy,"Who, <u>me</u>?",yes,no,A,x', "logic,Hard,Why?,é,ü,C,", "", "logic,Hard,When?,é,ü,a,")
    result = import_bank(data, "mine.csv")
    assert [q["key"] for q in result.questions] == ["A", "A"]
    assert [p.row for p in result.problems] == [1, 3]
    assert "ignored: notes" in result.problems[0].message
    assert import_bank("type;difficulty;question;option A;option B;answer\nx;Easy;Café?;a;b;A".encode("cp1252"), "m.csv").questions[0]["stem"][0]["runs"][0]["text"] == "Café?"


def test_files_that_cannot_be_used(tmp_path):
    for data, name in ((b"no", "a.xlsx"), (b"no", "a.xls"), (b"", "a.csv"), (b"a,b\n1,2", "a.csv"), (workbook(), "a.xlsx")):
        result = import_bank(data, name)
        assert result.questions == [] and len(result.problems) == 1
    assert "can't be opened" in import_bank(tmp_path / "none.xlsx").problems[0].message


def test_the_template_can_be_filled_in_and_imported():
    result = import_bank(blank_template(), "t.xlsx")
    assert result.questions == [] and [p.message[:27] for p in result.problems] == ["This is an example row from"] * 2
    book = openpyxl.load_workbook(io.BytesIO(blank_template()))
    assert book.sheetnames == ["Questions", "How to fill this in"]
    book["Questions"].delete_rows(2, 2)
    for c, name in enumerate(COLUMNS, start=1):
        book["Questions"].cell(2, c).value = GOOD.get(name)
    out = io.BytesIO()
    book.save(out)
    assert len(import_bank(out.getvalue(), "t.xlsx").questions) == 1


def test_the_sample_bank():
    bank = sample_bank()
    assert len(bank) == 24
    assert {q["type"] for q in bank} == {"sentence-correction", "reading-comprehension", "critical-reasoning"}
    for q in bank:
        assert question_problems(q) == [] and q["explanation"] and can_shuffle(q)
        if q["type"] == "sentence-correction":  # the first option repeats the underlined words
            underlined = "".join(r["text"] for b in q["stem"] for r in b["runs"] if r.get("underline"))
            assert plain(q["options"][0]["runs"]) == underlined


def test_store(tmp_path):
    store = BankStore(tmp_path / "bank.sqlite")
    assert store.add(sample_bank()) == Added(24, 0)
    assert store.add(sample_bank()) == Added(0, 0)
    assert store.add(numbers(3)) == Added(3, 0)
    assert len(store) == 27
    assert store.questions(type="critical-reasoning", difficulty="Hard")[0]["type"] == "critical-reasoning"
    assert len(store.questions(search="FERRY")) == 1
    assert sum(c["count"] for c in store.counts()) == 27
    kept = {q["id"]: q for q in store.questions(source="sample_bank.xlsx")}
    assert kept == {q["id"]: q for q in sample_bank()}
    assert store.delete([*list(kept)[:4], "nothing"]) == 4
    assert len(BankStore(tmp_path / "bank.sqlite")) == 23
    with pytest.raises(AssemblerError):
        store.add([{"id": "bad"}])
    (tmp_path / "text.sqlite").write_text("not a database, but long enough to look at" * 50)
    with pytest.raises(AssemblerError):
        BankStore(tmp_path / "text.sqlite")


def test_a_picture_cut_short_is_refused():
    whole = io.BytesIO()
    Image.effect_noise((200, 200), 50).convert("RGB").save(whole, "JPEG")
    result = load({**GOOD, "image": "photo.jpg"}, images={"photo.jpg": whole.getvalue()[:2000]})
    assert not result.questions and "can't be read" in result.problems[0].message


def test_a_damaged_or_huge_zip_of_pictures_is_refused(monkeypatch):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("a.png", bytes(range(256)) * 40)
    damaged = bytearray(out.getvalue())
    damaged[40:60] = b"\xff" * 20
    assert "can't be opened as a zip" in load(GOOD, images=bytes(damaged)).problems[0].message
    small_book = workbook(GOOD)
    monkeypatch.setattr("assembler.bank.MOST_UNPACKED", 5000)
    assert "unpacks to more than" in import_bank(small_book, "mine.xlsx").problems[0].message
    assert "unpacks to more than" in import_bank(csv_of("type,difficulty,question,option A,option B,answer", "x,easy,Q?,1,2,a"), "mine.csv", out.getvalue()).problems[0].message


def test_a_photo_saved_sideways_is_turned():
    photo = Image.new("RGB", (40, 20), "white")
    exif = photo.getexif()
    exif[0x0112] = 6
    out = io.BytesIO()
    photo.save(out, "JPEG", exif=exif)
    picture = Picture(out.getvalue())
    assert (picture.width, picture.height) == (20, 40)


def test_csv_import_takes_fractions_as_written_by_the_numerical_csv_and_sees_a_minus_sign():
    header = "type,difficulty,question,option A,option B,answer\n"
    result = import_bank((header + 'n,Easy,Which?,"=""3/32""","=""1 : 3""",A\n').encode(), "q.csv")
    assert [o["runs"][0]["text"] for o in result.questions[0]["options"]] == ["3/32", "1 : 3"]
    result = import_bank((header + "n,Easy,Which?,-5,\u22125,A\n").encode("utf-8"), "q.csv")
    assert not result.questions and "the same" in str(result.problems[0])
