"""Small pieces of HTML the pages share. Text goes through html.escape and st.html, never through
Markdown, because Streamlit's Markdown would turn "$5 or $10" into a formula."""

from __future__ import annotations

import base64
import io
import re
from collections import OrderedDict
from html import escape
from pathlib import Path

import streamlit as st
from abstract_engine import figure_parts

HERE = Path(__file__).parent


def style() -> None:
    st.html(f"<style>{(HERE / 'style.css').read_text(encoding='utf-8')}</style>")


def heading(title: str, text: str = "") -> None:
    st.html(f"<h1 class='page'>{escape(title)}</h1>" + (f"<p class='lead'>{escape(text)}</p>" if text else ""))


def subheading(title: str, text: str = "") -> None:
    st.html(f"<h2 class='part'>{escape(title)}</h2>" + (f"<p class='quiet'>{escape(text)}</p>" if text else ""))


def quiet(text: str) -> None:
    st.html(f"<p class='quiet'>{escape(text)}</p>")


def problem(*messages: str) -> None:
    """What is wrong, for the space under a field."""
    for message in messages:
        st.html(f"<p class='problem' role='alert'><b>To fix:</b> {escape(message)}</p>")


def note(title: str, lines: list[str] | None = None, kind: str = "plain") -> None:
    """A message with a rule down its side. `kind` is plain, good or bad."""
    items = "".join(f"<li>{escape(line)}</li>" for line in lines or [])
    st.html(f"<div class='note {kind}' role='status'><p>{escape(title)}</p>{f'<ul>{items}</ul>' if items else ''}</div>")


def table(head: list[str], rows: list[list[str]], *, label: str) -> None:
    columns = "".join(f"<th scope='col'>{escape(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in row) + "</tr>" for row in rows)
    st.html(f"<div class='scroll' tabindex='0' role='region' aria-label='{escape(label)}'><table class='rows'><thead><tr>{columns}</tr></thead><tbody>{body}</tbody></table></div>")


def bring_into_view(selector: str) -> None:
    """Scrolls to something that has just appeared. Where it sits beside the settings, both go to the top."""
    script = f"document.querySelector(matchMedia('(min-width: 1001px)').matches ? '.st-key-desk' : '{selector}')?.scrollIntoView({{block: 'start'}})"
    st.html(f"<script>{script}</script>", unsafe_allow_javascript=True)


def count(n: int, noun: str) -> str:
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def size(data: bytes) -> str:
    return f"{len(data) / 1_000_000:.1f} MB" if len(data) >= 100_000 else f"{max(1, round(len(data) / 1000))} KB"


def file_name(title: str, ending: str) -> str:
    """A title as a file name that every system accepts."""
    name = " ".join(re.sub(r'[\\/:*?"<>|\x00-\x1f]+', " ", title).split()).strip(". ")
    return f"{name[:80] or 'Untitled'}{ending}"


def as_bytes(save, *args, **kwargs) -> bytes:
    """The bytes an engine's to_...() function writes."""
    out = io.BytesIO()
    save(*args, out, **kwargs)
    return out.getvalue()


# --- Questions --------------------------------------------------------------------------------


def _runs(runs: list[dict]) -> str:
    html = ""
    for run in runs:
        text = escape(run["text"])
        for style_name, tag in (("bold", "b"), ("italic", "i"), ("underline", "u")):
            if run.get(style_name):
                text = f"<{tag}>{text}</{tag}>"
        html += text
    return html


def _source(data: bytes, kind: str) -> str:
    return f"data:image/{kind};base64,{base64.b64encode(data).decode()}"


_drawn: OrderedDict[str, str] = OrderedDict()  # question ID -> its figures, for all sessions together


def _figures(q: dict) -> str:
    """An abstract question as separate pictures, so that they stay large enough on a phone."""
    mark = f"{q['id']}{q['key']}"
    html = _drawn.get(mark)
    if html is None:
        parts = {name: _source(svg.encode(), "svg+xml") for name, svg in figure_parts(q, "svg").items()}
        options = "".join(f"<figure><img src='{parts[o['label']]}' alt='Figure {o['label']}'><figcaption>{o['label']}</figcaption></figure>" for o in q["options"])
        html = _drawn[mark] = f"<img class='stem' src='{parts['stem']}' alt='The figures of the question'><div class='figures'>{options}</div>"
        if len(_drawn) > 400:
            _drawn.popitem(last=False)
    return html


def _stem(q: dict) -> str:
    html = ""
    for block in q["stem"]:
        if block["type"] == "paragraph":
            html += f"<p>{_runs(block['runs'])}</p>"
        elif block["type"] == "bullets":
            html += "<ul>" + "".join(f"<li>{_runs(item)}</li>" for item in block["items"]) + "</ul>"
        elif block["type"] == "table":
            rows = ""
            for n, row in enumerate(block["rows"]):
                tag = "th" if n < block.get("header_rows", 0) else "td"
                rows += "<tr>" + "".join(f"<{tag}>{escape(str(cell))}</{tag}>" for cell in row) + "</tr>"
            html += f"<div class='scroll'><table class='data'>{rows}</table></div>"
        elif block["type"] == "image" and "figure" in q:
            html += _figures(q)
        elif block["type"] == "image":
            data = q["images"][block["name"]]
            kind = "png" if data[:4] == b"\x89PNG" else "gif" if data[:3] == b"GIF" else "jpeg"
            alt = "Figure. The lettered options are drawn in it." if q["options_layout"] == "image" else "Picture for this question."
            html += f"<img src='{_source(data, kind)}' alt='{alt}'>"
    return html


def question(q: dict, number: int, *, answers: bool, extra: list[str] | None = None) -> str:
    """One question as HTML. `answers` adds the key, the explanation and why the others are wrong."""
    where = " · ".join(escape(part) for part in (q["topic"], q["difficulty"], *(extra or [])) if part)
    drawn = q["options_layout"] != "list"  # the letters are in the figure or in the sentence
    lines = ""
    for option in q["options"]:
        letter, right = option["label"], option["label"] == q["key"]
        why = q["wrong_reasons"].get(letter, "") if answers else ""
        if drawn and not (answers and (right or why)):
            continue
        text = "" if drawn else f"<span>{_runs(option['runs'])}</span>"
        mark = "<strong>Correct answer</strong>" if answers and right else ""
        reason = f"<small>{escape(why)}</small>" if why else ""
        lines += f"<li class='{'right' if mark else ''}'><b>{letter}</b><div>{text}{mark}{reason}</div></li>"
    explained = f"<p class='why'>{escape(q['explanation'])}</p>" if answers and q["explanation"] else ""
    head = f"<b>{number}</b>"
    return (
        f"<article class='q'><header>{head}<span>{where}</span></header>{_stem(q)}"
        f"{f'<ol>{lines}</ol>' if lines else ''}{explained}</article>"
    )


def questions(items: list[dict], *, answers: bool, first: int = 1, cards: bool = False) -> None:
    html = "".join(question(q, n, answers=answers) for n, q in enumerate(items, start=first))
    st.html(f"<div class='{'cards' if cards else 'list'}'>{html}</div>")


def record(title: str, lines: list[str]) -> str:
    return f"<div class='test'><h3 class='section'>{escape(title)}</h3>" + "".join(f"<p class='quiet'>{escape(line)}</p>" for line in lines) + "</div>"
