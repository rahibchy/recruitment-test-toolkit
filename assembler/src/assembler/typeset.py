"""Fonts, text measuring and line breaking, and the few drawing operations the papers use.

Positions are in points from the top left of the page. Widths come from the embedded fonts, so
what is measured is exactly what is drawn.
"""

from __future__ import annotations

import io
import unicodedata
from functools import lru_cache
from importlib.resources import files

from PIL import Image, ImageChops, ImageOps
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

CM = 72 / 2.54

BLACK, INK, GREY, RULE, TINT, WHITE = "#000000", "#1A1A1A", "#595959", "#BFBFBF", "#F2F2F2", "#FFFFFF"

_FONT_FILES = {
    "Serif": "SourceSerifPro-Regular.ttf",
    "Serif-Bold": "SourceSerifPro-Bold.ttf",
    "Serif-Italic": "SourceSerifPro-It.ttf",
    "Serif-BoldItalic": "SourceSerifPro-BoldIt.ttf",
    "Sans": "SourceSansPro-Regular.ttf",
    "Sans-Bold": "SourceSansPro-Bold.ttf",
    "Symbols": "DejaVuSans.ttf",
}
# Where to look for a character the first font lacks.
_FALLBACK = {
    "Serif-Italic": ("Serif", "Symbols"),
    "Serif-BoldItalic": ("Serif-Bold", "Symbols"),
}


@lru_cache(maxsize=None)
def _glyphs(font: str) -> dict[int, int]:
    """The characters a font has. Registers the font on first use."""
    path = files("assembler").joinpath("fonts", _FONT_FILES[font])
    face = TTFont(font, io.BytesIO(path.read_bytes()))
    pdfmetrics.registerFont(face)
    return face.face.charToGlyph


@lru_cache(maxsize=None)
def _font_for(char: str, font: str) -> str:
    for name in (font, *_FALLBACK.get(font, ("Symbols",))):
        if ord(char) in _glyphs(name):
            return name
    return font


@lru_cache(maxsize=None)
def _char_width(char: str, font: str) -> float:
    _glyphs(font)
    return pdfmetrics.stringWidth(char, font, 1)


_REPLACE = {0x2010: "-", 0x2011: "-", 0x00AD: None, 0x200B: None, 0x200C: None, 0x200D: None, 0x2060: None, 0xFEFF: None,
            0x202F: "\u00a0", 0x2007: "\u00a0", 0x2009: " ", 0x200A: " ", 0x2002: " ", 0x2003: " ", 0x2028: "\n",
            0x2029: "\n", 0x0B: "\n", 0x09: " ", 0x0D: None}  # fmt: skip


def normalise(text: str) -> str:
    """Text with composed accents, and without the invisible or look-alike characters that
    come with copied text."""
    return unicodedata.normalize("NFC", text).translate(_REPLACE)


def unsupported(text: str) -> list[str]:
    """The characters in `text` that can't be printed: missing from the fonts, or belonging to
    scripts that need joining, reordering or right-to-left setting."""
    bad = []
    for char in dict.fromkeys(normalise(text)):
        if char == "\n":
            continue
        code = ord(char)
        shaped = 0x0590 <= code <= 0x08FF or 0xFB1D <= code <= 0xFEFC or unicodedata.category(char)[0] == "M"
        if shaped or not (code in _glyphs("Serif") or code in _glyphs("Symbols")):
            bad.append(char)
    return bad


class Text:
    """Runs of text broken into lines of at most `width`, ready to draw."""

    def __init__(self, runs, width: float, *, size: float, leading: float | None = None, font: str = "Serif",
                 colour: str = INK, tracking: float = 0, caps: bool = False, align: str = "left"):  # fmt: skip
        if isinstance(runs, str):
            runs = [{"text": runs}]
        self.width, self.size, self.colour, self.tracking, self.align = width, size, colour, tracking, align
        self.leading = leading or size * 1.28
        chars = []
        for run in runs:
            name = run.get("font") or font
            if name.startswith("Serif") and (run.get("bold") or run.get("italic")):
                name = "Serif-" + "Bold" * bool(run.get("bold")) + "Italic" * bool(run.get("italic"))
            underline = bool(run.get("underline"))
            scale = run.get("size", size)
            for char in run["text"].upper() if caps else run["text"]:
                if char == "\n":
                    chars.append((char, name, False, scale, 0.0))
                else:
                    actual = _font_for(char, name)
                    chars.append((char, actual, underline, scale, _char_width(char, actual) * scale + tracking))
        self.lines = [_segments(line) for line in _break(chars, width)]
        self.line_widths = [sum(s[4] for s in line) for line in self.lines]
        self.height = self.leading * len(self.lines)

    @property
    def natural_width(self) -> float:
        return max(self.line_widths, default=0.0)

    def draw(self, pen: Pen, x: float, y: float) -> None:
        baseline = y + self.leading / 2 + self.size * 0.33
        for line, width in zip(self.lines, self.line_widths):
            left = x + {"left": 0, "center": (self.width - width + self.tracking) / 2, "right": self.width - width + self.tracking}[self.align]
            pen.line_of_text(left, baseline, line, self.colour, self.tracking)
            baseline += self.leading


def text_width(runs, size: float, font: str = "Serif") -> float:
    return Text(runs, float("inf"), size=size, font=font).natural_width


def _break(chars: list, width: float) -> list[list]:
    """Greedy line breaking: at spaces, after a hyphen or dash between letters, and inside a
    word only when the word is longer than a whole line. A ratio such as 3 : 7 stays together."""
    lines, start, used, last_break = [], 0, 0.0, None
    i = 0
    while i < len(chars):
        char, *_, w = chars[i]
        if char == "\n":
            lines.append(chars[start:i])
            start, used, last_break = i + 1, 0.0, None
        elif char != " " and used + w > width + 1e-6 and i > start:
            end = last_break if last_break is not None else i
            lines.append(chars[start:end])
            start = end
            while start < len(chars) and chars[start][0] == " ":
                start += 1
            i, used, last_break = start - 1, 0.0, None
        else:
            used += w
            ratio = char == " " and ":" in (chars[i - 1][0] if i > 1 and chars[i - 2][0] == " " else "", chars[i + 1][0] if i + 1 < len(chars) else "")
            if (char == " " and not ratio) or (char in "-–—/" and 0 < i < len(chars) - 1 and chars[i - 1][0].isalpha() and chars[i + 1][0].isalpha()):
                last_break = i + 1
        i += 1
    lines.append(chars[start:])
    return [_strip(line) for line in lines]


def _strip(line: list) -> list:
    end = len(line)
    while end and line[end - 1][0] == " ":
        end -= 1
    return line[:end]


def _segments(line: list) -> list[tuple]:
    """Characters grouped into (text, font, underline, size, width)."""
    out: list[list] = []
    for char, font, underline, size, w in line:
        if out and out[-1][1:4] == [font, underline, size]:
            out[-1][0] += char
            out[-1][4] += w
        else:
            out.append([char, font, underline, size, w])
    return [tuple(s) for s in out]


class Pen:
    """Draws on a ReportLab canvas, measuring down from the top of the page."""

    def __init__(self, canvas, page_height: float):
        self.canvas, self.page_height = canvas, page_height

    def line_of_text(self, x: float, baseline: float, segments: list[tuple], colour: str, tracking: float = 0) -> None:
        c, y = self.canvas, self.page_height - baseline
        c.setFillColor(HexColor(colour))
        text = c.beginText(x, y)
        text.setCharSpace(tracking)
        underlines = []
        for content, font, underline, size, width in segments:
            text.setFont(font, size)
            text.textOut(content)
            if underline:
                underlines.append((x, x + width, size))
            x += width
        text.setCharSpace(0)
        c.drawText(text)
        for left, right, size in underlines:
            self.rule(left, baseline + size * 0.17, right, colour=colour, weight=0.6)

    def rule(self, x: float, y: float, x2: float, *, y2: float | None = None, colour: str = BLACK, weight: float = 0.75) -> None:
        self.canvas.setStrokeColor(HexColor(colour))
        self.canvas.setLineWidth(weight)
        self.canvas.line(x, self.page_height - y, x2, self.page_height - (y if y2 is None else y2))

    def box(self, x: float, y: float, width: float, height: float, *, fill: str | None = None, stroke: str | None = None, weight: float = 1) -> None:
        c = self.canvas
        if fill:
            c.setFillColor(HexColor(fill))
        if stroke:
            c.setStrokeColor(HexColor(stroke))
            c.setLineWidth(weight)
        c.rect(x, self.page_height - y - height, width, height, fill=int(bool(fill)), stroke=int(bool(stroke)))

    def image(self, picture: Picture, x: float, y: float, width: float, height: float) -> None:
        self.canvas.drawImage(ImageReader(picture.image), x, self.page_height - y - height, width, height)


class Picture:
    """A picture made ready for print: on white, in grey tones when it has no colour, and no
    larger than print needs."""

    MAX_PIXELS = 1600

    def __init__(self, data: bytes):
        image = Image.open(io.BytesIO(data))
        image.load()
        image = ImageOps.exif_transpose(image)  # phones save photos sideways, with a note to turn them
        if image.mode in ("RGBA", "LA", "PA") or "transparency" in image.info:
            image = image.convert("RGBA")
            white = Image.new("RGBA", image.size, "white")
            image = Image.alpha_composite(white, image)
        image = image.convert("RGB")
        red, green, blue = image.split()
        if not ImageChops.difference(red, green).getbbox() and not ImageChops.difference(green, blue).getbbox():
            image = red
        image.thumbnail((self.MAX_PIXELS, self.MAX_PIXELS))
        self.image = image
        self.width, self.height = image.size
        out = io.BytesIO()
        image.save(out, "PNG")
        self.png = out.getvalue()

    def fit(self, max_width: float, max_height: float) -> tuple[float, float]:
        """The largest size in points within the given box."""
        scale = min(max_width / self.width, max_height / self.height)
        return self.width * scale, self.height * scale


@lru_cache(maxsize=256)
def picture(data: bytes) -> Picture:
    return Picture(data)
