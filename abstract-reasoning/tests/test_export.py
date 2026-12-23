import csv
import io
import json
import xml.etree.ElementTree as ET
import zipfile

import pytest
from docx import Document

from abstract_engine import generate, question_png, to_docx, to_json, to_png_zip, to_svg_zip
from abstract_engine.__main__ import main


@pytest.fixture(scope="module")
def questions():
    return generate({"Easy": 2, "Medium": 2}, seed=21)


def test_docx(questions, tmp_path):
    path = tmp_path / "t.docx"
    to_docx(questions, path, title="My test")
    doc = Document(path)
    assert doc.paragraphs[0].text == "My test" and len(doc.inline_shapes) == 4
    width = doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin
    assert all(s.width <= width for s in doc.inline_shapes)
    (key,) = doc.tables
    assert [r.cells[1].text for r in key.rows[1:]] == [q["key"] for q in questions]
    assert questions[0]["explanation"] in key.rows[1].cells[2].text
    before_key = [p.text for p in doc.paragraphs]
    assert not any(q["explanation"] in t for q in questions for t in before_key)

    buf = io.BytesIO()
    to_docx(questions, buf, answer_key=False)
    assert Document(io.BytesIO(buf.getvalue())).tables == []


def test_zips(questions):
    for save, suffix in ((to_png_zip, ".png"), (to_svg_zip, ".svg")):
        buf = io.BytesIO()
        save(questions, buf)
        with zipfile.ZipFile(buf) as z:
            names = [n for n in z.namelist() if n.endswith(suffix)]
            assert len(names) == 4
            rows = list(csv.DictReader(io.StringIO(z.read("answers.csv").decode())))
            assert [r["answer"] for r in rows] == [q["key"] for q in questions]
            if suffix == ".svg":
                assert ET.fromstring(z.read(names[0])).tag.endswith("svg")


def test_json_can_be_exported_again(questions):
    buf = io.BytesIO()
    to_json(questions, buf)
    back = json.loads(buf.getvalue())
    assert [q["id"] for q in back] == [q["id"] for q in questions]
    assert question_png(back[0]) == next(iter(questions[0]["images"].values()))
    out = io.BytesIO()
    to_docx(back, out)
    assert len(Document(io.BytesIO(out.getvalue())).inline_shapes) == 4


def test_command_line(tmp_path, capsys):
    out = tmp_path / "q.docx"
    assert main(["--series", "1", "--matrix", "2", "--difficulty", "Medium", "--seed", "4", "--out", str(out)]) == 0
    assert len(Document(out).inline_shapes) == 3
    assert main(["--sets", "1", "--out", str(tmp_path / "q.zip"), "--svg"]) == 0
    capsys.readouterr()
    assert main(["--list"]) == 0
    assert "Set classification" in capsys.readouterr().out
    for bad in ([], ["--series", "1", "--out", "q.txt"], ["--series", "-1"]):
        with pytest.raises(SystemExit):
            main(bad)
