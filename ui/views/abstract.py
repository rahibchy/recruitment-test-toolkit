"""The abstract reasoning generator on its own."""

from __future__ import annotations

from abstract_engine import catalogue, to_docx, to_json, to_png_zip, to_svg_zip

from .. import pools, show
from ..generator import Generator
from ..generator import render as render_generator


def render() -> None:
    render_generator(
        Generator(
            key="a",
            source=pools.ABSTRACT,
            title="Abstract reasoning questions",
            lead="Figures drawn from rules. Every question is checked by a separate solver, and dropped if it finds two answers.",
            topics_label="Formats (blank means all)",
            catalogue=catalogue(),
            word_title="Abstract reasoning questions",
            counts=(2, 4, 2),
            exports=[
                ("Word", ".docx", lambda qs, title: show.as_bytes(lambda out: to_docx(qs, out, title=title))),
                ("PNG pictures", " (PNG).zip", lambda qs, title: show.as_bytes(to_png_zip, qs)),
                ("SVG pictures", " (SVG).zip", lambda qs, title: show.as_bytes(to_svg_zip, qs)),
                ("JSON", ".json", lambda qs, title: show.as_bytes(to_json, qs)),
            ],
            cards=True,
        )
    )
