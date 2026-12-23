import io
from html import unescape

import openpyxl
import pytest
from assembler import blank_template
from PIL import Image
from streamlit.testing.v1 import AppTest

from ui import storage


def page(name: str) -> AppTest:
    """One page of the app on its own. AppTest can't move between st.navigation pages."""
    return AppTest.from_string(f"from ui.views import {name}\n{name}.render()", default_timeout=60)


def words(at: AppTest) -> str:
    return unescape("\n".join(element.proto.body for element in at.get("html")))


def ok(at: AppTest) -> AppTest:
    assert not at.exception, at.exception
    return at


@pytest.fixture(autouse=True)
def nothing_saved(monkeypatch, tmp_path):
    """No test may touch the real data folder or start in saving mode."""
    monkeypatch.setattr(storage, "DATA", tmp_path / "local_data")
    monkeypatch.setattr("sys.argv", ["app.py"])


@pytest.fixture
def picture() -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (300, 100), "#446688").save(out, "PNG")
    return out.getvalue()


def workbook(*rows: dict) -> bytes:
    """The template filled in with these rows, below its two examples."""
    book = openpyxl.load_workbook(io.BytesIO(blank_template()))
    sheet = book["Questions"]
    column = {cell.value: cell.column for cell in sheet[1]}
    for n, row in enumerate(rows, start=4):
        for name, value in row.items():
            sheet.cell(n, column[name], value)
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def good_row(n: int, **changes) -> dict:
    return {
        "type": "general", "topic": "Adding", "difficulty": "Easy", "question": f"A pen costs $5 and a pad costs ${n}. What do both cost?",
        "option A": f"${n + 5}", "option B": f"${n + 6}", "option C": f"${n + 7}", "answer": "A", **changes,
    }  # fmt: skip
