"""Layout of the Word document."""
from __future__ import annotations

import io

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x59, 0x59, 0x59)
INDENT = Cm(0.9)
# Printed above each run of one question type. The same wording as the test builder suggests.
DIRECTIONS = {
    "sentence-correction": "Part of each sentence is underlined. Choose the option that best replaces the underlined part. "
    "If the original is best, choose the option that repeats it.",
    "error-identification": "Each sentence has four underlined parts. Choose the part that contains an error. If the sentence is correct, choose “No error”.",
    "sentence-completion": "Each sentence has one or two words missing. Choose the option that best fits the meaning of the whole sentence.",
    "rhetorical-synthesis": "Each question gives a set of notes and a goal. Choose the sentence that best uses the notes to reach that goal.",
    "logic-puzzles": "Each question describes a situation and its conditions. Choose the answer that follows from them. A rough sketch may help.",
    "reading-comprehension": "Read each passage and answer the question that follows it, using only what the passage states or implies.",
    "critical-reasoning": "Each question is based on a short argument or set of facts. Choose the option that best answers the question.",
}


def build_document(questions, title):
    doc = Document()
    _set_up(doc, title)

    doc.add_paragraph(title, style="Title")
    n = len(questions)
    _muted(doc, f"{n} question{'' if n == 1 else 's'}. Choose one answer for each question.").paragraph_format.space_after = Pt(14)
    kind = None
    for number, question in enumerate(questions, 1):
        if question["type"] != kind:
            kind = question["type"]
            if kind in DIRECTIONS:
                doc.add_paragraph(DIRECTIONS[kind]).paragraph_format.keep_with_next = True
        _question(doc, number, question)

    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.footer.is_linked_to_previous = True
    doc.add_paragraph("Answer key", style="Heading 1").paragraph_format.space_before = Pt(0)
    _key_table(doc, questions)
    doc.add_paragraph("Worked solutions", style="Heading 1")
    for number, question in enumerate(questions, 1):
        _solution(doc, number, question)
    return doc


def _set_up(doc, title):
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.3)
    section.top_margin = section.bottom_margin = Cm(2.0)
    core = doc.core_properties
    core.title, core.author, core.comments = title, "", ""

    normal = doc.styles["Normal"]
    normal.font.size, normal.font.color.rgb = Pt(11), INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1
    for name, size in (("Normal", 11), ("Title", 20), ("Heading 1", 14)):
        style = doc.styles[name]
        style.font.name, style.font.size, style.font.color.rgb = "Calibri", Pt(size), INK
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        for theme in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn(f"w:{theme}"), None)
        fonts.set(qn("w:hAnsi"), "Calibri")
        if name != "Normal":
            style.font.bold = True
            style.paragraph_format.space_after = Pt(4 if name == "Title" else 8)
    heading = doc.styles["Heading 1"].paragraph_format
    heading.space_before, heading.keep_with_next = Pt(20), True
    border = doc.styles["Title"].element.pPr.find(qn("w:pBdr"))
    if border is not None:
        doc.styles["Title"].element.pPr.remove(border)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _page_number(footer)


def _page_number(paragraph):
    run = paragraph.add_run()
    run.font.size, run.font.color.rgb = Pt(9), MUTED
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            part = OxmlElement("w:fldChar")
            part.set(qn("w:fldCharType"), kind)
        else:
            part = OxmlElement("w:instrText")
            part.text = text
        run._r.append(part)


def _muted(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.color.rgb, run.font.size = MUTED, Pt(10)
    return p


def _add_runs(paragraph, runs):
    for part in runs:
        run = paragraph.add_run(part["text"])
        run.bold, run.italic, run.underline = part.get("bold"), part.get("italic"), part.get("underline")


def _hang(paragraph, indent, hang):
    fmt = paragraph.paragraph_format
    fmt.left_indent, fmt.first_line_indent = indent, -hang
    fmt.tab_stops.add_tab_stop(indent)


def _question(doc, number, question):
    """One question, kept together on a page."""
    label = f"{number}."
    for block in question["stem"]:
        if block["type"] == "table":
            _data_table(doc, block)
            continue
        if block["type"] == "image":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = INDENT
            p.add_run().add_picture(io.BytesIO(question["images"][block["name"]]), width=Cm(14))
            p.paragraph_format.keep_with_next = True
            continue
        items = [block["runs"]] if block["type"] == "paragraph" else block["items"]
        for runs in items:
            p = doc.add_paragraph()
            if label:
                _hang(p, INDENT, INDENT)
                p.paragraph_format.space_before = Pt(12)
                p.add_run(label + "\t").bold = True
                label = ""
            else:
                p.paragraph_format.left_indent = INDENT
            if block["type"] == "bullets":
                p.add_run("• ")
            _add_runs(p, runs)
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.keep_together = True
    if question["options_layout"] != "list":
        doc.paragraphs[-1].paragraph_format.keep_with_next = False
        return
    for option in question["options"]:
        p = doc.add_paragraph()
        _hang(p, INDENT + Cm(0.8), Cm(0.8))
        p.paragraph_format.space_after = Pt(1)
        p.add_run(option["label"] + "\t")
        _add_runs(p, option["runs"])
        p.paragraph_format.keep_with_next = option is not question["options"][-1]


def _borders(cell, **sides):
    """Rules on the given sides of a cell, in eighths of a point."""
    box = OxmlElement("w:tcBorders")
    for side in ("top", "bottom"):
        if side in sides:
            line = OxmlElement(f"w:{side}")
            for key, value in (("val", "single"), ("sz", str(sides[side])), ("space", "0"), ("color", "7F7F7F")):
                line.set(qn(f"w:{key}"), value)
            box.append(line)
    cell._tc.get_or_add_tcPr().append(box)


def _table(doc, rows, widths, header_rows, size, right_from):
    """A table with rules above, below the header and below; columns from `right_from` are right-aligned."""
    table = doc.add_table(rows=len(rows), cols=len(widths))
    table.autofit = False
    for column, width in zip(table.columns, widths):
        column.width = width
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.width = widths[j]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(2.5)
            if j >= right_from:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = p.add_run(str(value))
            run.font.size, run.bold = Pt(size), i < header_rows
            if i == 0 and header_rows:
                _borders(cell, top=8, bottom=6)
            elif i == len(rows) - 1:
                _borders(cell, bottom=8)
    for row in table.rows[:header_rows]:
        repeat = OxmlElement("w:tblHeader")
        repeat.set(qn("w:val"), "true")
        row._tr.get_or_add_trPr().append(repeat)
    for row in table.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    return table


def _data_table(doc, block):
    rows = block["rows"]
    widths = [Cm(4.8)] + [Cm(2.9)] * (len(rows[0]) - 1)
    table = _table(doc, rows, widths, block["header_rows"], 10.5, right_from=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row in table.rows:
        for cell in row.cells:
            cell.paragraphs[0].paragraph_format.keep_with_next = True
    gap = doc.add_paragraph()
    gap.paragraph_format.space_after = Pt(0)
    gap.paragraph_format.line_spacing = Pt(8)
    gap.paragraph_format.keep_with_next = True


def _key_table(doc, questions):
    rows = [["No.", "Answer", "Difficulty", "Topic", "ID"]]
    rows += [[i, q["key"], q["difficulty"], q["topic"], q["id"]] for i, q in enumerate(questions, 1)]
    _table(doc, rows, [Cm(1.3), Cm(1.8), Cm(2.3), Cm(7.6), Cm(3.4)], 1, 10, right_from=99)


def _solution(doc, number, question):
    p = doc.add_paragraph()
    _hang(p, INDENT, INDENT)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = bool(question["wrong_reasons"])
    p.add_run(f"{number}.\t{question['key']}").bold = True
    if question["explanation"]:
        p.add_run("  " + question["explanation"])
    reasons = sorted(question["wrong_reasons"].items())
    for i, (label, reason) in enumerate(reasons):
        p = doc.add_paragraph()
        _hang(p, INDENT + Cm(0.7), Cm(0.7))
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = i < len(reasons) - 1
        run = p.add_run(f"{label}\t{reason}")
        run.font.size, run.font.color.rgb = Pt(9.5), MUTED
