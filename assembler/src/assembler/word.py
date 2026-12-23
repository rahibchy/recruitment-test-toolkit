"""The question papers and answer keys as editable Word files.

They follow the PDF's design with fonts that Word users have (Cambria and Arial). Questions are kept
whole with Word's "keep with next", so page breaks can fall in other places than in the PDF.
"""

from __future__ import annotations

import copy
import io
from datetime import datetime

import docx
from docx.document import Document
from docx.enum.table import WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

from . import layout as lay
from .layout import Page, lead_in, number_range
from .pdf import (
    BANNER,
    CANDIDATE_LABEL,
    KEY_ANSWER_X,
    KEY_ID_X,
    LOGO_BOX,
    SMALL_LOGO_BOX,
    SetContent,
    all_instructions,
    explanation_runs,
    info_cells,
    key_facts,
    key_layout,
    key_text,
)
from .questions import Question
from .spec import TestSpec
from .typeset import BLACK, CM, GREY, INK, RULE, TINT, WHITE, picture

BODY_FONT, HEAD_FONT = "Cambria", "Arial"
BODY_SIZE = 10.5

# The order the Word schema wants inside paragraph, run, table and cell properties.
_ORDER = {
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens "
    "kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing "
    "mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden "
    "color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath",
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders "
    "shd tblLayout tblCellMar tblLook tblCaption tblDescription tblPrChange",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
    "sectPr": "headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc pgBorders lnNumType pgNumType cols "
    "formProt vAlign noEndnote titlePg textDirection bidi rtlGutter docGrid printerSettings sectPrChange",
}  # fmt: skip


def _element(tag: str, **attributes):
    new = OxmlElement(f"w:{tag}")
    for name, value in attributes.items():
        new.set(qn(f"w:{name}"), str(value))
    return new


def _put(parent, child) -> None:
    """Adds `child` where the schema expects it, replacing one of the same kind."""
    kind, tag = (e.tag.split("}")[1] for e in (parent, child))
    for old in parent.findall(child.tag):
        parent.remove(old)
    order = _ORDER[kind].split()
    parent.insert_element_before(child, *(f"w:{t}" for t in order[order.index(tag) + 1 :]))


def _hex(colour: str) -> str:
    return colour.lstrip("#")


def _twips(points: float) -> int:
    return round(points * 20)


# --- Paragraphs and runs ----------------------------------------------------------------------


def _run(paragraph, text: str, *, font: str = BODY_FONT, size: float = BODY_SIZE, colour: str = INK, bold=None, italic=None,
         underline=None, caps: bool = False, tracking: float = 0, fill: str | None = None):  # fmt: skip
    run = paragraph.add_run(text)
    # Only what differs from the Normal style is written, which keeps the file small.
    if font != BODY_FONT:
        run.font.name = font
    if size != BODY_SIZE:
        run.font.size = Pt(size)
    if colour != INK:
        run.font.color.rgb = RGBColor.from_string(_hex(colour))
    if bold:
        run.font.bold = True
    if italic:
        run.font.italic = True
    if underline:
        run.font.underline = True
    properties = run._r.get_or_add_rPr() if tracking or fill else None
    if caps:
        run.font.all_caps = True
    if tracking:
        _put(properties, _element("spacing", val=_twips(tracking)))
    if fill:
        _put(properties, _element("shd", val="clear", color="auto", fill=_hex(fill)))
    return run


def _runs(paragraph, runs: list[dict], size: float = BODY_SIZE) -> None:
    for r in runs:
        _run(paragraph, r["text"], size=size, bold=r.get("bold"), italic=r.get("italic"), underline=r.get("underline"))


def _format(paragraph, *, before: float = 0, after: float = 0, left: float = 0, right: float = 0, hang: float = 0, line: float = 1.05,
            keep: bool = False, align=None):  # fmt: skip
    f = paragraph.paragraph_format
    f.space_before, f.space_after, f.line_spacing = Pt(before), Pt(after), line
    f.left_indent, f.right_indent, f.first_line_indent = Pt(left), Pt(right), Pt(-hang)
    if hang:
        f.tab_stops.add_tab_stop(Pt(left))
    f.keep_together = True
    f.keep_with_next = keep
    if align is not None:
        paragraph.alignment = align
    return paragraph


def _shade(paragraph, colour: str) -> None:
    _put(paragraph._p.get_or_add_pPr(), _element("shd", val="clear", color="auto", fill=_hex(colour)))


def _borders(paragraph, **sides: tuple[float, str, int]) -> None:
    """side=(width in points, colour, space from the text in points)"""
    borders = _element("pBdr")
    for side in ("top", "left", "bottom", "right"):
        if side in sides:
            width, colour, space = sides[side]
            borders.append(_element(side, val="single", sz=round(width * 8), space=space, color=_hex(colour)))
    _put(paragraph._p.get_or_add_pPr(), borders)


def _picture(paragraph, data: bytes, width: float, height: float) -> None:
    paragraph.add_run().add_picture(io.BytesIO(picture(data).png), width=Pt(width), height=Pt(height))


def _field(paragraph, code: str, **style) -> None:
    for kind in ("begin", None, "separate", "text", "end"):
        run = _run(paragraph, "1" if kind == "text" else "", **style)
        if kind is None:
            instruction = _element("instrText")
            instruction.set(qn("xml:space"), "preserve")
            instruction.text = f" {code} "
            run._r.append(instruction)
        elif kind != "text":
            run._r.append(_element("fldChar", fldCharType=kind))


# --- Tables -----------------------------------------------------------------------------------


def _table(container, rows: int, widths: list[float], *, indent: float = 0, borders: dict | None = None, pad=(0, 0, 0, 0)):
    """A fixed-width table. `borders` is side -> (points, colour); `pad` is top, right, bottom,
    left in points."""
    total = sum(widths)
    table = container.add_table(rows, len(widths))
    properties = table._tbl.tblPr
    _put(properties, _element("tblW", w=_twips(total), type="dxa"))
    _put(properties, _element("tblInd", w=_twips(indent + pad[3]), type="dxa"))
    _put(properties, _element("tblLayout", type="fixed"))
    edges = _element("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if side in (borders or {}):
            width, colour = borders[side]
            edges.append(_element(side, val="single", sz=round(width * 8), space=0, color=_hex(colour)))
        else:
            edges.append(_element(side, val="nil"))
    _put(properties, edges)
    margins = _element("tblCellMar")
    for side, points in zip(("top", "left", "bottom", "right"), (pad[0], pad[3], pad[2], pad[1])):
        margins.append(_element(side, w=_twips(points), type="dxa"))
    _put(properties, margins)
    for column, width in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        column.set(qn("w:w"), str(_twips(width)))
    for row in table.rows:
        row._tr.get_or_add_trPr().append(_element("cantSplit"))
        for cell, width in zip(row.cells, widths):
            cell.width = Pt(width)
    return table


def _fill_cell(cell, colour: str) -> None:
    _put(cell._tc.get_or_add_tcPr(), _element("shd", val="clear", color="auto", fill=_hex(colour)))


def _cell_borders(cell, **sides: tuple[float, str]) -> None:
    edges = _element("tcBorders")
    for side in ("top", "left", "bottom", "right"):
        if side in sides:
            width, colour = sides[side]
            edges.append(_element(side, val="single", sz=round(width * 8), space=0, color=_hex(colour)))
    _put(cell._tc.get_or_add_tcPr(), edges)


def _middle(cell) -> None:
    _put(cell._tc.get_or_add_tcPr(), _element("vAlign", val="center"))


# --- Documents --------------------------------------------------------------------------------


def _document(spec: TestSpec, title: str) -> tuple[Document, Page]:
    page = Page.of(spec.paper_size)
    document = docx.Document()
    section = document.sections[0]
    section.page_width, section.page_height = Pt(page.width), Pt(page.height)
    section.left_margin = section.right_margin = Pt(page.left)
    section.top_margin, section.bottom_margin = Pt(page.top), Pt(page.bottom)
    section.header_distance, section.footer_distance = Pt(1.0 * CM), Pt(0.9 * CM)
    normal = document.styles["Normal"]
    normal.font.name, normal.font.size, normal.font.color.rgb = BODY_FONT, Pt(BODY_SIZE), RGBColor.from_string(_hex(INK))
    normal.paragraph_format.space_after = Pt(0)
    core = document.core_properties
    core.title = title
    core.author = core.last_modified_by = core.comments = core.keywords = core.subject = core.category = ""
    core.created = core.modified = datetime(2000, 1, 1)
    return document, page


def _header_footer(document: Document, page: Page, spec: TestSpec, tag: str, foot_left: str) -> None:
    section = document.sections[0]
    right = Pt(page.text_width)
    header = section.header.paragraphs[0]
    header.style = document.styles["Normal"]
    header.paragraph_format.tab_stops.add_tab_stop(right, WD_TAB_ALIGNMENT.RIGHT)
    _borders(header, bottom=(0.75, BLACK, 4))
    if spec.logo:
        _picture(header, spec.logo, *picture(spec.logo).fit(*SMALL_LOGO_BOX))
    else:
        _run(header, spec.organisation or spec.title, font=HEAD_FONT, size=9, bold=True)
    _run(header, "\t", font=HEAD_FONT, size=9)
    if tag:
        _run(header, f"\u00a0{tag}\u00a0", font=HEAD_FONT, size=9, colour=WHITE, bold=True, caps=True, tracking=1.3, fill=BLACK)

    footer = section.footer.paragraphs[0]
    footer.style = document.styles["Normal"]
    footer.paragraph_format.tab_stops.add_tab_stop(right, WD_TAB_ALIGNMENT.RIGHT)
    _borders(footer, top=(0.5, RULE, 4))
    grey = dict(font=HEAD_FONT, size=7.5, colour=GREY)
    _run(footer, foot_left + "\tPage ", **grey)
    _field(footer, "PAGE", **grey)
    _run(footer, " of ", **grey)
    _field(footer, "NUMPAGES", **grey)


def _save(document: Document) -> bytes:
    out = io.BytesIO()
    document.save(out)
    return out.getvalue()


# --- The question paper -----------------------------------------------------------------------


def question_paper(spec: TestSpec, content: SetContent, reference: str) -> bytes:
    document, page = _document(spec, spec.title)
    foot_left = spec.title if spec.logo or spec.organisation else ""
    _header_footer(document, page, spec, f"Set {content.label}" if content.label else "", foot_left)
    section = document.sections[0]
    section.different_first_page_header_footer = True
    cover_foot = section.first_page_footer.paragraphs[0]
    cover_foot.style = document.styles["Normal"]
    _run(cover_foot, f"Reference {reference}", font=HEAD_FONT, size=7.5, colour=GREY)
    _cover(document, page, spec, content)
    _question_pages(document, page, spec, content)
    return _save(document)


def _heading(document: Document, text: str) -> None:
    p = _format(document.add_paragraph(), before=16, after=5, keep=True, line=1)
    _run(p, text, font=HEAD_FONT, size=8.5, bold=True, caps=True, tracking=1.8)
    _borders(p, bottom=(0.75, BLACK, 3))


def _cover(document: Document, page: Page, spec: TestSpec, content: SetContent) -> None:
    width = page.text_width
    if spec.logo:
        p = _format(document.add_paragraph(), after=14, line=1)
        _picture(p, spec.logo, *picture(spec.logo).fit(*LOGO_BOX))
    if spec.organisation:
        _run(_format(document.add_paragraph(), after=3, line=1), spec.organisation, font=HEAD_FONT, size=10.5, colour=GREY, bold=True)
    _run(_format(document.add_paragraph(), after=12, line=1), spec.title, font=HEAD_FONT, size=22, bold=True)

    cells = info_cells(spec, content.label)
    heavy = (1.5, BLACK)
    table = _table(document, 1, [width / len(cells)] * len(cells), borders=dict.fromkeys(("top", "left", "bottom", "right", "insideV"), heavy), pad=(5, 5, 5, 9))
    for cell, (name, value) in zip(table.rows[0].cells, cells):
        black = name == "Set"
        if black:
            _fill_cell(cell, BLACK)
        _middle(cell)
        _run(cell.paragraphs[0], name, font=HEAD_FONT, size=7.5, colour=WHITE if black else GREY, bold=True, caps=True, tracking=1.3)
        _run(cell.add_paragraph(), value, font=HEAD_FONT, size=20 if black else 13, colour=WHITE if black else INK, bold=True)

    if spec.candidate_fields:
        _heading(document, "Candidate details")
        line = (1, BLACK)
        table = _table(document, len(spec.candidate_fields), [CANDIDATE_LABEL, width - CANDIDATE_LABEL],
                       borders=dict.fromkeys(("top", "left", "bottom", "right", "insideH", "insideV"), line), pad=(2, 5, 2, 8))  # fmt: skip
        for row, name in zip(table.rows, spec.candidate_fields):
            row.height, row.height_rule = Pt(1.0 * CM), WD_ROW_HEIGHT_RULE.AT_LEAST
            _fill_cell(row.cells[0], TINT)
            _middle(row.cells[0])
            _run(row.cells[0].paragraphs[0], name, font=HEAD_FONT, size=9, bold=True)

    _heading(document, "In this paper")
    ranges = content.section_ranges(spec)
    narrow = 2.6 * CM
    hair = (0.5, RULE)
    table = _table(document, len(ranges) + 1, [width - 2 * narrow, narrow, narrow], borders={"bottom": hair, "insideH": hair}, pad=(2, 0, 2, 0))
    rows = [("Section", "Questions", "Number"), *((name, number_range(a, b), str(b - a + 1)) for name, a, b in ranges)]
    for r, (row, values) in enumerate(zip(table.rows, rows)):
        for c, (cell, value) in enumerate(zip(row.cells, values)):
            p = cell.paragraphs[0]
            if c:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if r == 0:
                _run(p, value, font=HEAD_FONT, size=7.5, colour=GREY, bold=True, caps=True, tracking=1)
            else:
                _run(p, value, font=HEAD_FONT if c else BODY_FONT, size=9.5 if c else 10.5)

    _heading(document, "Instructions")
    for n, text in enumerate(all_instructions(spec), start=1):
        p = _format(document.add_paragraph(), after=4, left=0.7 * CM, hang=0.7 * CM)
        _run(p, f"{n}.\t", font=HEAD_FONT, size=9, bold=True)
        _run(p, text)
    p = _format(document.add_paragraph(), before=20, line=1, align=WD_ALIGN_PARAGRAPH.CENTER)
    _shade(p, BLACK)
    _borders(p, top=(0.5, BLACK, 4), bottom=(0.5, BLACK, 4))
    _run(p, BANNER, font=HEAD_FONT, size=9.5, colour=WHITE, bold=True, caps=True, tracking=1.3)


def _question_pages(document: Document, page: Page, spec: TestSpec, content: SetContent) -> None:
    number = 1
    total = len(content.ids)
    for s, (section, blocks) in enumerate(content.order):
        section_last = number - 1 + sum(len(ids) for _, ids in blocks)
        for b, (block, ids) in enumerate(blocks):
            last = number + len(ids) - 1
            columns = content.paper.blocks[block].columns
            opening = []
            if b == 0:
                opening.append(_section_bar(document, page, spec.sections[section].name, number, section_last))
                if s == 0:
                    opening[0].paragraph_format.page_break_before = True
                if text := spec.sections[section].directions:
                    opening.append(_directions(document, text, number, section_last))
            if text := content.paper.blocks[block].directions:
                opening.append(_directions(document, text, number, last))
            if columns:
                # Only a paragraph can end a Word section; this one takes no visible space.
                _start_columns(document, opening[-1] if opening else _spacer(document), 2)
            for n, i in enumerate(ids, start=number):
                container = document
                if columns:
                    # Word can part a figure from its question at the foot of a column, whatever
                    # the paragraphs say. The row of a table never splits.
                    if n > number:
                        _spacer(document)
                    container = _table(document, 1, [page.column_width]).cell(0, 0)
                paragraphs = _question(container, page, content.questions[i], n, columns)
                if n == total and not columns:
                    paragraphs[-1].paragraph_format.keep_with_next = True
            if columns:
                _start_columns(document, _spacer(document), 1)
            number = last + 1
    p = _format(document.add_paragraph(), before=10, left=(page.text_width - 6.3 * CM) / 2, right=(page.text_width - 6.3 * CM) / 2, line=1, align=WD_ALIGN_PARAGRAPH.CENTER)
    _borders(p, top=(0.75, BLACK, 6), bottom=(0.75, BLACK, 6))
    _run(p, "End of test", font=HEAD_FONT, size=8.5, bold=True, caps=True, tracking=3)


def _spacer(container):
    p = _format(container.add_paragraph())
    p.paragraph_format.line_spacing = Pt(1)
    return p


def _start_columns(document: Document, paragraph, columns: int) -> None:
    """Ends the Word section at `paragraph`; what follows on the same page has `columns` columns."""
    body = document.element.body.sectPr
    _put(paragraph._p.get_or_add_pPr(), copy.deepcopy(body))
    for tag in ("w:headerReference", "w:footerReference", "w:titlePg"):
        for old in body.findall(qn(tag)):
            body.remove(old)
    _put(body, _element("type", val="continuous"))
    extra = {"num": columns, "sep": 1} if columns > 1 else {}
    _put(body, _element("cols", space=_twips(lay.COLUMN_GAP), **extra))


def _section_bar(document: Document, page: Page, name: str, first: int, last: int):
    p = _format(document.add_paragraph(), before=14, after=8, left=4.5, right=4.5, keep=True, line=1.2)
    p.paragraph_format.tab_stops.add_tab_stop(Pt(page.text_width - 4.5), WD_TAB_ALIGNMENT.RIGHT)
    _shade(p, BLACK)
    _borders(p, top=(0.5, BLACK, 3), left=(0.5, BLACK, 4), bottom=(0.5, BLACK, 3), right=(0.5, BLACK, 4))
    white = dict(font=HEAD_FONT, colour=WHITE, bold=True, caps=True, tracking=1)
    _run(p, name, size=10, **white)
    _run(p, f"\t{'Question' if first == last else 'Questions'} {number_range(first, last)}", size=8, **white)
    return p


def _directions(document: Document, text: str, first: int, last: int):
    p = _format(document.add_paragraph(), before=4, after=9, left=9, keep=True)
    _shade(p, TINT)
    _borders(p, top=(0.5, TINT, 4), left=(3, BLACK, 6), bottom=(0.5, TINT, 4))
    _run(p, lead_in(first, last) + " ", font=HEAD_FONT, size=9, bold=True)
    _run(p, text, size=9.5)
    return p


def _question(container, page: Page, q: Question, number: int, columns: bool) -> list:
    """Prints a question into a document or a table cell and returns its paragraphs."""
    width = page.column_width if columns else page.text_width
    text_width = width - lay.INDENT
    made: list = []

    def paragraph(left: float = lay.INDENT, hang: float = 0, after: float = 3, align=None):
        """The question's next paragraph. The first carries the number in the margin."""
        if not made:
            left, hang = lay.INDENT, lay.INDENT
        empty_cell = columns and not made  # a new cell already has one empty paragraph
        p = container.paragraphs[0] if empty_cell else container.add_paragraph()
        _format(p, left=left, hang=hang, after=after, keep=True, align=align)
        if not made:
            _run(p, f"{number}.\t", font=HEAD_FONT, size=9.5, bold=True)
        made.append(p)
        return p

    for n, block in enumerate(q["stem"]):
        if block["type"] == "paragraph":
            _runs(paragraph(lay.INDENT + (lay.CONDITION_INDENT if block.get("indent") else 0)), block["runs"])
        elif block["type"] == "bullets":
            if not made:
                paragraph()
            for item in block["items"]:
                p = paragraph(lay.INDENT + 0.8 * CM, hang=0.45 * CM)
                _run(p, "•\t")
                _runs(p, item)
        elif block["type"] == "table":
            if not made:
                paragraph()
            _data_table(container, block, text_width)
            made.append(_spacer(container))
            made[-1].paragraph_format.space_after = Pt(4)
            made[-1].paragraph_format.keep_with_next = True
        else:
            left = 0 if columns and made else lay.INDENT
            w, h = lay.figure_size(q, block["name"], width - left, columns)
            p = paragraph(left)
            p.paragraph_format.line_spacing = 1
            _picture(p, q["images"][block["name"]], w, h)

    if q["options_layout"] == "list":
        per_row, step = lay.option_rows(q, text_width)
        for start in range(0, len(q["options"]), per_row):
            if per_row == 1:
                p = paragraph(lay.INDENT + lay.OPTION_HANG, hang=lay.OPTION_HANG, after=1.5)
            else:
                p = paragraph(after=1.5)
                for k in range(1, per_row):
                    p.paragraph_format.tab_stops.add_tab_stop(Pt(lay.INDENT + k * step))
            if not start:
                p.paragraph_format.space_before = Pt(2)
            for k, option in enumerate(q["options"][start : start + per_row]):
                _run(p, ("\t" if k else "") + f"({option['label']})" + ("\t" if per_row == 1 else "\u00a0"))
                _runs(p, option["runs"])
    made[-1].paragraph_format.keep_with_next = False
    made[-1].paragraph_format.space_after = Pt(11)
    return made


def _data_table(container, block: dict, width: float) -> None:
    rows, header_rows = block["rows"], block.get("header_rows", 0)
    widths, aligns = lay.table_shape(rows, header_rows, width)
    table = _table(container, len(rows), widths, indent=lay.INDENT, borders={"top": (1, BLACK), "bottom": (0.75, BLACK), "insideH": (0.5, RULE)}, pad=(2, 5.5, 2, 5.5))
    for r, (row, values) in enumerate(zip(table.rows, rows)):
        for cell, value, align in zip(row.cells, values, aligns):
            p = cell.paragraphs[0]
            p.paragraph_format.keep_with_next = True
            if align == "right":
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if r < header_rows:
                _run(p, value, font=HEAD_FONT, size=8.5, bold=True)
                if r == header_rows - 1:
                    _cell_borders(cell, bottom=(0.75, BLACK))
            else:
                _run(p, value, size=10)


# --- The answer key ---------------------------------------------------------------------------


def answer_key(spec: TestSpec, content: SetContent, reference: str) -> bytes:
    document, page = _document(spec, f"{spec.title}: answer key")
    tag = f"Answer key · Set {content.label}" if content.label else "Answer key"
    _header_footer(document, page, spec, tag, "Confidential. Keep apart from the question papers.")
    _run(_format(document.add_paragraph(), after=5, line=1), spec.title, font=HEAD_FONT, size=17, bold=True)
    for line in key_facts(spec, content, reference):
        _run(_format(document.add_paragraph(), after=2), line, size=10)
    _spacer(document).paragraph_format.space_after = Pt(8)

    # One table holds the whole grid: each group of columns is number, answer, ID, then a gap.
    ids = content.ids
    groups, rows, group_width, gap, with_ids = key_layout(len(ids), page.text_width)
    unit = [KEY_ANSWER_X, KEY_ID_X - KEY_ANSWER_X, group_width - KEY_ID_X]
    widths = (unit + [gap]) * (groups - 1) + unit
    table = _table(document, rows + 1, widths, pad=(1, 0, 1, 0))
    grid = [row.cells for row in table.rows]
    small = dict(font=HEAD_FONT, size=7, colour=GREY, bold=True, caps=True)
    for g in range(groups):
        if g * rows >= len(ids):
            break
        for c, name in enumerate(("No.", "Key", "Question ID" if with_ids else "")):
            _run(grid[0][g * 4 + c].paragraphs[0], name, **small)
            _cell_borders(grid[0][g * 4 + c], bottom=(0.75, BLACK))
        for r in range(rows):
            n = g * rows + r
            if n >= len(ids):
                break
            cells = grid[r + 1][g * 4 : g * 4 + 3]
            _run(cells[0].paragraphs[0], str(n + 1), font=HEAD_FONT, size=9)
            _run(cells[1].paragraphs[0], content.questions[ids[n]]["key"], font=HEAD_FONT, size=10, bold=True)
            _run(cells[2].paragraphs[0], ids[n] if with_ids else "", font=HEAD_FONT, size=6.5, colour=GREY)
            for cell in cells:
                _middle(cell)
                _cell_borders(cell, bottom=(0.5, RULE))

    if spec.explanations and any(explanation_runs(content.questions[i]) for i in ids):
        title = _format(document.add_paragraph(), after=8, line=1, keep=True)
        title.paragraph_format.page_break_before = True
        _run(title, "Explanations", font=HEAD_FONT, size=13, bold=True)
        for n, i in enumerate(ids, start=1):
            q = content.questions[i]
            if not (paragraphs := explanation_runs(q)):
                continue
            p = _format(document.add_paragraph(), left=lay.INDENT, hang=lay.INDENT, after=2, keep=True)
            _run(p, f"{n}.\t", font=HEAD_FONT, size=9, bold=True)
            _runs(p, [{**r, "bold": True} for r in key_text(q)], size=9.8)
            for runs in paragraphs:
                p = _format(document.add_paragraph(), left=lay.INDENT, after=2, keep=True)
                _runs(p, runs, size=9.8)
            p.paragraph_format.keep_with_next = False
            p.paragraph_format.space_after = Pt(8)
    return _save(document)
