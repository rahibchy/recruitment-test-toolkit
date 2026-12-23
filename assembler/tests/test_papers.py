"""Reads the finished PDFs back, using nothing the assembler knows about its own layout, and
compares them with the questions that went in."""

import io
import re

import docx
import pdfplumber
import pytest
from conftest import full_spec
from samples import logo, numbers, question

from assembler import AssemblerError, Section, Source, TestSpec, build
from assembler.questions import plain, to_json

BODY_SIZES = {10.3, 10.0}  # question text and table cells


def squeeze(text):
    return " ".join(text.replace("\u00a0", " ").split())


def read_paper(data):
    """Question number -> its printed text, and where its number stands. Fails if any question
    text stands above the first question number of a page or column, which is what a split
    question looks like."""
    found, places = {}, {}
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page_number, page in enumerate(pdf.pages[1:], start=2):
            words = page.extract_words(extra_attrs=["fontname", "size"], use_text_flow=False)
            left = min(w["x0"] for w in words)
            middle = page.width / 2
            numbers_ = [w for w in words if re.fullmatch(r"\d+\.", w["text"]) and "Sans" in w["fontname"] and round(w["size"], 1) == 10.0]
            assert all(w["x0"] < left + 1 or w["x0"] > middle for w in numbers_)
            # Two-column parts are where a line runs down the middle of the page.
            parts = [(v["top"] - 2, v["bottom"] + 2) for v in page.lines if abs(v["x0"] - v["x1"]) < 0.1 and abs(v["x0"] - middle) < 1]
            body = [w for w in words if round(w["size"], 1) in BODY_SIZES and "Serif" in w["fontname"]]
            for w in numbers_:
                part = next((p for p in parts if p[0] <= w["top"] <= p[1]), None)
                right = w["x0"] > middle

                def with_it(other):
                    return part is None or (other["x0"] > middle) == right

                foot = min([m["top"] for m in numbers_ if m["top"] > w["top"] + 1 and with_it(m)] + [part[1] if part else page.height])
                n = int(w["text"][:-1])
                found[n] = [b for b in body if w["top"] - 2 < b["top"] < foot - 2 and with_it(b)]
                places[n] = (page_number, right, w["top"])
            claimed = {id(b) for n, (p, *_) in places.items() if p == page_number for b in found[n]}
            assert not [b["text"] for b in body if id(b) not in claimed], f"page {page_number} has text that belongs to no question"
    return {n: in_reading_order(words) for n, words in found.items()}, places


def in_reading_order(words):
    lines = []
    for w in sorted(words, key=lambda w: w["bottom"]):
        if lines and abs(lines[-1][0]["bottom"] - w["bottom"]) < 3:
            lines[-1].append(w)
        else:
            lines.append([w])
    return squeeze(" ".join(w["text"] for line in lines for w in sorted(line, key=lambda w: w["x0"])))


def split_options(text):
    parts = re.split(r"\(([A-F])\)", text)
    return squeeze(parts[0]), {label: squeeze(t) for label, t in zip(parts[1::2], parts[2::2])}


def read_key(data):
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        text = pdf.pages[0].extract_text()
    return {int(n): (key, i) for n, key, i in re.findall(r"(?<!\S)(\d+) ([A-F]) ([A-Z]+-\w+)", text)}


def printed_stem(q):
    """What a reader sees before the options. Table headings are set in the other font, so they
    are left out here and by read_paper()."""
    parts = []
    for block in q["stem"]:
        if block["type"] == "paragraph":
            parts.append(plain(block["runs"]))
        elif block["type"] == "bullets":
            parts += ["• " + plain(i) for i in block["items"]]
        elif block["type"] == "table":
            parts += [" ".join(row) for row in block["rows"][block["header_rows"] :]]
    return squeeze(" ".join(parts))


def option_texts(q):
    return {o["label"]: squeeze(plain(o["runs"])) for o in q["options"]}


@pytest.mark.parametrize("label", ["A", "B", "C"])
def test_every_question_and_its_key_match_the_source(pack, pools, label):
    source = {q["id"]: q for pool in pools.values() for q in pool}
    questions, _ = read_paper(pack.files[f"Set {label} - Question paper.pdf"])
    key = read_key(pack.files[f"Set {label} - Answer key.pdf"])
    assert sorted(questions) == sorted(key) == list(range(1, 36))
    moved = 0
    for n, text in questions.items():
        letter, i = key[n]
        q = source[i]
        stem, options = split_options(text)
        assert stem == printed_stem(q)
        if q["options_layout"] == "image":
            assert options == {} and letter == q["key"]
            continue
        wanted = option_texts(q)
        assert sorted(options.values()) == sorted(wanted.values())
        assert options[letter] == wanted[q["key"]]
        moved += options != wanted
    assert moved == 0 if label == "A" else moved > 15


def test_the_word_files_hold_the_same_papers(pack):
    for summary in pack.sets:
        paper = docx.Document(io.BytesIO(pack.files[f"Set {summary.label} - Question paper.docx"]))
        text = squeeze(" ".join(p.text for p in paper.paragraphs))
        assert "Trainee Aptitude Test" in text and "End of test" in text
        assert len(paper.inline_shapes) == 8
        key = docx.Document(io.BytesIO(pack.files[f"Set {summary.label} - Answer key.docx"]))
        rows = [[c.text for c in row.cells] for row in key.tables[0].rows[1:]]
        cells = {int(r[g]): (r[g + 1], r[g + 2]) for r in rows for g in range(0, len(r), 4) if r[g]}
        assert cells == {n: pair for n, pair in enumerate(zip(summary.answers, summary.question_ids), start=1)}


def test_word_options_match_the_pdf(pack):
    """The option text under each letter is the same in the Word file as in the PDF."""
    paper = docx.Document(io.BytesIO(pack.files["Set B - Question paper.docx"]))
    text = " ".join(squeeze(p.text) for p in paper.paragraphs)
    questions, _ = read_paper(pack.files["Set B - Question paper.pdf"])
    checked = 0
    for t in questions.values():
        _, options = split_options(t)
        if options:
            assert " ".join(f"({label}) {o}" for label, o in options.items()) in text
            checked += 1
    assert checked == 27


def test_sets_differ(pack):
    ids = [s.question_ids for s in pack.sets]
    assert len({frozenset(i) for i in ids}) == 1
    first_types = {tuple(dict.fromkeys(i.split("-")[0] for i in order)) for order in ids}
    assert len(first_types) == 3  # the sections come in a different order in every set
    for a in range(3):
        for b in range(a):
            assert sum(x == y for x, y in zip(ids[a], ids[b])) <= 3
    assert pack.warnings == []


def test_pages_are_filled(pack):
    for s in pack.sets:
        with pdfplumber.open(io.BytesIO(pack.files[f"Set {s.label} - Question paper.pdf"])) as pdf:
            assert len(pdf.pages) == s.pages
            for page in pdf.pages[1:-1]:
                foot = page.height - 1.9 / 2.54 * 72
                lowest = max([w["bottom"] for w in page.extract_words() if w["bottom"] < foot + 1] + [i["bottom"] for i in page.images])
                assert foot - lowest < 5 / 2.54 * 72
                assert max(i["bottom"] for i in page.images) < foot + 1 if page.images else True


def test_nothing_on_the_paper_gives_an_answer_away(pack):
    with pdfplumber.open(io.BytesIO(pack.files["Set A - Question paper.pdf"])) as pdf:
        text = "\n".join(page.extract_text() for page in pdf.pages)
        assert set(pdf.metadata) <= {"Title", "Author", "Subject", "Creator", "Producer", "CreationDate", "ModDate", "Keywords", "Trapped"}
    for i in pack.sets[0].question_ids:
        assert i not in text
    assert not re.search(r"\b(Easy|Medium|Hard|mistake number)\b", text)
    assert pack.reference in text


def test_one_set_without_marks_or_shuffling_keeps_the_given_order(pools):
    spec = full_spec(sets=1, marking=None, organisation="Example Ltd", logo=logo(), paper_size="Letter", explanations=False)
    made = build(spec, pools)
    assert list(made.files) == ["Question paper.pdf", "Question paper.docx", "Answer key.pdf", "Answer key.docx", "record.json"]
    with pdfplumber.open(io.BytesIO(made.files["Question paper.pdf"])) as pdf:
        assert (round(pdf.pages[0].width), round(pdf.pages[0].height)) == (612, 792)
        cover = pdf.pages[0].extract_text()
        assert "mark" not in cover and "set letter" not in cover and "Example Ltd" in cover
        assert re.search(r"Numbers 1–15 15\nWords 16–27 12\nFigures 28–35 8", cover)
    with pdfplumber.open(io.BytesIO(made.files["Answer key.pdf"])) as pdf:
        assert len(pdf.pages) == 1


def one_section(questions, **changes):
    spec = TestSpec(sections=[Section("All", [Source("a", len(questions))])], difficulty=None, seed=1, **changes)
    return build(spec, {"a": questions})


def test_two_to_six_options_and_any_starting_block():
    table = {"type": "table", "header_rows": 1, "rows": [["Name", "Total"], ["x", "1"]]}
    qs = [question(f"Q-{n}", [f"choice {n}{k}" for k in range(n)], "B", stem=[table] if n == 6 else None) for n in range(2, 7)]
    made = one_section(qs)
    questions, _ = read_paper(made.files["Question paper.pdf"])
    assert sorted(len(split_options(t)[1]) for t in questions.values()) == [2, 3, 4, 5, 6]


def test_markup_characters_are_printed_as_they_are():
    q = question("Q-1", ["a < b & c", "<b>not bold</b>"], "A", explanation="1 < 2 & 3 > 2")
    questions, _ = read_paper(one_section([q]).files["Question paper.pdf"])
    assert split_options(questions[1])[1] == {"A": "a < b & c", "B": "<b>not bold</b>"}


def test_too_long_a_question_or_cover_is_explained():
    with pytest.raises(AssemblerError, match="Question Q-1 is too long for one page"):
        one_section([question("Q-1", ["a", "b"], "A", stem=[{"type": "paragraph", "runs": [{"text": "word " * 2000}]}])])
    with pytest.raises(AssemblerError, match="cover page is .* too full") as error:
        one_section(numbers(1), instructions=["Read this. " * 30] * 12)
    assert error.value.problems[0].field == "instructions"


def test_a_long_key_fits_one_page():
    made = one_section([question(f"BANK-{n:08}", ["a", str(n)], "A") for n in range(150)], explanations=False)
    assert len(read_key(made.files["Answer key.pdf"])) == 150


def test_the_longest_key_fits_one_page_without_ids():
    made = one_section([question(f"BANK-{n:08}", ["a", str(n)], "A") for n in range(200)], explanations=False)
    with pdfplumber.open(io.BytesIO(made.files["Answer key.pdf"])) as pdf:
        assert len(pdf.pages) == 1
        text = pdf.pages[0].extract_text()
    assert sorted(int(n) for n in re.findall(r"(\d+) A\b", text)) == list(range(1, 201))
    assert "BANK" not in text


def test_too_few_questions_for_different_sets_gives_a_warning():
    made = one_section(numbers(1), sets=2)
    assert "same order" in made.warnings[0]


def test_questions_are_left_as_they_were(pools):
    before = [to_json(q) for q in pools["numerical"]]
    build(full_spec(sets=1), pools)
    assert [to_json(q) for q in pools["numerical"]] == before
