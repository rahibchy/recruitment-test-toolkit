import csv
import io
import json
from pathlib import Path

import pytest
from docx import Document

from numerical_engine import catalogue, generate, to_csv, to_docx, to_json
from numerical_engine.cli import main

QUESTIONS = generate({"Easy": 9, "Medium": 9, "Hard": 9}, topics=["Percents", "Statistics and data interpretation"], seed=77)
README = Path(__file__).resolve().parents[1] / "README.md"


def test_json(tmp_path):
    to_json(QUESTIONS, tmp_path / "q.json")
    assert json.loads((tmp_path / "q.json").read_text(encoding="utf-8")) == QUESTIONS
    for buffer in (io.StringIO(), io.BytesIO()):
        to_json(QUESTIONS, buffer)
        assert json.loads(buffer.getvalue()) == QUESTIONS


def test_csv(tmp_path):
    to_csv(QUESTIONS, tmp_path / "q.csv")
    assert (tmp_path / "q.csv").read_bytes().startswith(b"\xef\xbb\xbf")
    with open(tmp_path / "q.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert [r["id"] for r in rows] == [q["id"] for q in QUESTIONS]
    for row, q in zip(rows, QUESTIONS):
        assert [row[c] for c in "ABCDE"] == [o["runs"][0]["text"] for o in q["options"]]
        assert row["key"] == q["key"] and row["explanation"] == q["explanation"]
        assert row[f"why {q['key']} is wrong"] == ""
    text, data = io.StringIO(), io.BytesIO()
    to_csv(QUESTIONS, text)
    to_csv(QUESTIONS, data)
    assert data.getvalue().decode("utf-8-sig") == text.getvalue()


def test_docx(tmp_path):
    buffer = io.BytesIO()
    to_docx(QUESTIONS, buffer, title="Practice test")
    to_docx(QUESTIONS, tmp_path / "q.docx")
    assert (tmp_path / "q.docx").stat().st_size > 0
    doc = Document(io.BytesIO(buffer.getvalue()))
    lines = [p.text for p in doc.paragraphs]
    assert lines[0] == doc.core_properties.title == "Practice test"
    assert doc.core_properties.author == ""
    split = lines.index("Answer key")
    before, after = "\n".join(lines[:split]), "\n".join(lines[split:])
    for number, q in enumerate(QUESTIONS, 1):
        assert f"{number}.\t{q['stem'][0]['runs'][0]['text']}" in before
        assert q["explanation"] in after and q["explanation"] not in before
        assert q["id"] not in before
    *data, key = doc.tables
    assert len(data) == sum(b["type"] == "table" for q in QUESTIONS for b in q["stem"])
    assert [row.cells[1].text for row in key.rows[1:]] == [q["key"] for q in QUESTIONS]


@pytest.mark.parametrize("name", ["q.docx", "q.csv", "q.json"])
def test_command_line(tmp_path, capsys, name):
    assert main(["--easy", "2", "--hard", "1", "--seed", "6", "--out", str(tmp_path / name)]) == 0
    assert "3 questions saved" in capsys.readouterr().out and (tmp_path / name).stat().st_size > 0


def test_command_line_list_and_errors(tmp_path, capsys):
    assert main(["--list"]) == 0
    assert len(capsys.readouterr().out.splitlines()) == len(catalogue())
    assert main(["--easy", "1", "--topic", "Astrology", "--out", str(tmp_path / "q.docx")]) == 1
    assert "Unknown topic" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        main([])
    with pytest.raises(SystemExit):
        main(["--easy", "1", "--out", "q.txt"])


def readme_table() -> str:
    """The topic table in the README, built from the catalogue."""
    topics = {}
    for t in catalogue():
        topics.setdefault(t["topic"], {}).setdefault(t["difficulty"], []).append(t["description"])
    rows = ["| Topic | Easy | Medium | Hard |", "|---|---|---|---|"]
    rows += [f"| {topic} | " + " | ".join("<br>".join(levels[d]) for d in ("Easy", "Medium", "Hard")) + " |"
             for topic, levels in topics.items()]
    return "\n".join(rows)


def test_readme_table_is_up_to_date():
    assert readme_table() in README.read_text(encoding="utf-8")


def test_csv_keeps_excel_from_making_dates_and_times():
    q = {**QUESTIONS[0], "options": [{"label": x, "runs": [{"text": t}]} for x, t in zip("ABCDE", ("3/32", "1 : 3", "12%", "-4", "1,200"))]}
    text = io.StringIO()
    to_csv([q], text)
    row = next(csv.DictReader(io.StringIO(text.getvalue().lstrip("\ufeff"))))
    assert [row[x] for x in "ABCDE"] == ['="3/32"', '="1 : 3"', "12%", "-4", "1,200"]
