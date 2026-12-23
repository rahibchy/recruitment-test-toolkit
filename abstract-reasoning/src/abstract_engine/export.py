"""Save questions as a Word document, as picture files or as JSON.

Every function takes the questions and a path or a writable binary buffer.
"""
from __future__ import annotations

import io
import json
import os
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from .api import question_png, question_svg

FONT = "Calibri"
GREY = RGBColor(0x59, 0x59, 0x59)
FIGURE_SCALE = 0.85              # printed size of a figure, as a share of its natural 1 inch
KEY_WIDTHS = (Cm(1.6), Cm(1.8), Cm(13.6))


def _write(data: bytes, target) -> None:
    if isinstance(target, (str, os.PathLike)):
        Path(target).write_bytes(data)
    else:
        target.write(data)


def _picture(question: dict) -> bytes:
    """The stored PNG, or a fresh one for a question that came back from JSON."""
    names = [b["name"] for b in question["stem"] if b["type"] == "image"]
    images = question.get("images") or {}
    return images[names[0]] if names and names[0] in images else question_png(question)


def _instruction(question: dict) -> str:
    return " ".join(r["text"] for b in question["stem"] if b["type"] == "paragraph" for r in b["runs"])


# ---------------------------------------------------------------- pictures and data

def _zip(questions: list[dict], target, suffix: str, draw) -> None:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for i, q in enumerate(questions, 1):
            z.writestr(f"{i:03d}_{q['id']}.{suffix}", draw(q))
        rows = ["number,id,topic,difficulty,answer"]
        rows += [f"{i},{q['id']},{q['topic']},{q['difficulty']},{q['key']}" for i, q in enumerate(questions, 1)]
        z.writestr("answers.csv", "\n".join(rows) + "\n")
    _write(buf.getvalue(), target)


def to_png_zip(questions: list[dict], path_or_buffer) -> None:
    """One PNG per question, plus answers.csv."""
    _zip(questions, path_or_buffer, "png", _picture)


def to_svg_zip(questions: list[dict], path_or_buffer) -> None:
    """One SVG per question, plus answers.csv."""
    _zip(questions, path_or_buffer, "svg", question_svg)


def to_json(questions: list[dict], path_or_buffer) -> None:
    """Everything except the PNG bytes; question_png() and question_svg() draw them again."""
    data = [{**q, "images": {}} for q in questions]
    _write(json.dumps(data, indent=1, ensure_ascii=False).encode("utf-8"), path_or_buffer)


# ---------------------------------------------------------------- Word

def _style(doc) -> None:
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = FONT, Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    for name, size, before in (("Title", 20, 0), ("Heading 1", 15, 0)):
        s = doc.styles[name]
        s.font.name, s.font.size, s.font.bold, s.font.color.rgb = FONT, Pt(size), True, RGBColor(0, 0, 0)
        s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(6)
        fonts = s.element.get_or_add_rPr().get_or_add_rFonts()
        for attr in list(fonts.attrib):                    # drop the theme fonts, which override the name
            if attr.endswith("Theme"):
                del fonts.attrib[attr]
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(attr), FONT)
        for border in s.element.iter(qn("w:pBdr")):
            border.getparent().remove(border)
            break


def _page_number(section) -> None:
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        el = OxmlElement("w:fldChar" if kind else "w:instrText")
        if kind:
            el.set(qn("w:fldCharType"), kind)
        else:
            el.text = text
        r._r.append(el)
    r.font.size, r.font.color.rgb = Pt(9), GREY


def _plain_table(rows: int, doc):
    t = doc.add_table(rows=rows, cols=3)
    t.alignment, t.autofit = WD_TABLE_ALIGNMENT.CENTER, False
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "bottom", "insideH"):
        b = OxmlElement(f"w:{side}")
        for k, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "BFBFBF")):
            b.set(qn(f"w:{k}"), v)
        borders.append(b)
    t._tbl.tblPr.append(borders)
    for row in t.rows:
        no_split = OxmlElement("w:cantSplit")
        row._tr.get_or_add_trPr().append(no_split)
        for cell, w in zip(row.cells, KEY_WIDTHS, strict=True):
            cell.width = w
    head = OxmlElement("w:tblHeader")
    t.rows[0]._tr.get_or_add_trPr().append(head)
    return t


def _cell(cell, text: str, bold=False, size=10, color=None, new=False):
    p = cell.add_paragraph() if new else cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0 if new else 4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.bold, r.font.size = bold, Pt(size)
    if color is not None:
        r.font.color.rgb = color
    return p


def to_docx(questions: list[dict], path_or_buffer, *, title: str = "Abstract reasoning test",
            answer_key: bool = True) -> None:
    """The questions as a test taker sees them, then an answer key that starts on a new page."""
    doc = Document()
    _style(doc)
    doc.core_properties.title, doc.core_properties.author = title, ""
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2)
    _page_number(sec)

    doc.add_paragraph(title, style="Title")
    n = len(questions)
    p = doc.add_paragraph(f"{n} question{'' if n == 1 else 's'}. Each has one correct answer, A to E.")
    p.paragraph_format.space_after = Pt(14)
    for i, q in enumerate(questions, 1):
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        p.add_run(f"{i}.  ").bold = True
        p.add_run(_instruction(q))
        data = _picture(q)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(20)
        shape = p.add_run().add_picture(io.BytesIO(data))
        shape.width, shape.height = int(shape.width * FIGURE_SCALE), int(shape.height * FIGURE_SCALE)
        shape._inline.docPr.set("descr", f"Figures for question {i} with options A to E")

    if answer_key and questions:
        doc.add_paragraph("Answer key", style="Heading 1").paragraph_format.page_break_before = True
        table = _plain_table(n + 1, doc)
        for cell, text in zip(table.rows[0].cells, ("No.", "Answer", "Explanation"), strict=True):
            _cell(cell, text, bold=True)
        for i, q in enumerate(questions, 1):
            num, ans, why = table.rows[i].cells
            _cell(num, str(i))
            _cell(ans, q["key"], bold=True)
            _cell(why, q["explanation"])
            for letter, reason in sorted(q["wrong_reasons"].items()):
                p = _cell(why, f"{letter}  ", bold=True, size=9, color=GREY, new=True)
                p.paragraph_format.space_after = Pt(1)
                r = p.add_run(reason)
                r.font.size, r.font.color.rgb = Pt(9), GREY
            _cell(why, f"{q['topic']}, {q['difficulty']}, {q['id']}", size=8, color=GREY, new=True)
    buf = io.BytesIO()
    doc.save(buf)
    _write(buf.getvalue(), path_or_buffer)
