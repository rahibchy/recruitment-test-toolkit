"""Figures -> drawing primitives -> SVG text and PNG.

A figure is turned into one list of primitives (Polygon, Ellipse, Line, Arrow)
in cell units (0-100, y down). The same list is written to SVG as text and
drawn with Pillow at three times the size, then downscaled for anti-aliasing. Strokes are
centred on the path with round joins and caps in both outputs.
"""
from __future__ import annotations

import io
import math
from dataclasses import dataclass
from functools import cache, lru_cache
from itertools import combinations
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .model import Element, Figure, load_visual

VIS = load_visual()

SUPERSAMPLE = 3
NDIGITS = 3            # coordinates are rounded so both outputs draw the same numbers
FRAME_MARGIN = 4       # elements (with stroke) must stay this far inside the cell edge
MIN_GAP = 3            # clear space required between elements, in cell units

Pt = tuple[float, float]


@dataclass(frozen=True)
class Polygon:
    points: tuple[Pt, ...]
    fill: str | None
    stroke: str | None
    width: float


@dataclass(frozen=True)
class Ellipse:
    cx: float
    cy: float
    rx: float
    ry: float
    fill: str | None
    stroke: str | None
    width: float


@dataclass(frozen=True)
class Line:
    """Open polyline."""
    points: tuple[Pt, ...]
    stroke: str
    width: float


@dataclass(frozen=True)
class Arrow:
    """Line arrow with a solid head; drawn as a Line shaft plus a Polygon head."""
    tail: Pt
    tip: Pt
    head_len: float
    head_width: float
    stroke: str
    width: float


@dataclass(frozen=True)
class Text:
    """A label outside the figures (option letters, "?"); centred on (x, y)."""
    x: float
    y: float
    text: str
    size: float
    fill: str


Primitive = Polygon | Ellipse | Line | Arrow | Text
FONT_FAMILY = "Arial, Helvetica, sans-serif"


# ---------------------------------------------------------------- geometry

def _r(v: float) -> float:
    v = round(v, NDIGITS)
    return 0.0 if v == 0 else v


def _pt(x: float, y: float) -> Pt:
    return (_r(x), _r(y))


def _place(points, deg: float, cx: float, cy: float) -> tuple[Pt, ...]:
    """Rotate local points clockwise by `deg` (y down) and move them to (cx, cy)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return tuple(_pt(cx + x * c - y * s, cy + x * s + y * c) for x, y in points)


def _pentagon(s: float) -> list[Pt]:
    # Regular pentagon, point up, fitted to an s-wide box and centred on its box.
    r = s / (2 * math.sin(math.radians(72)))
    shift = r * (1 - math.cos(math.radians(36))) / 2
    return [(r * math.cos(math.radians(-90 + 72 * k)),
             r * math.sin(math.radians(-90 + 72 * k)) + shift) for k in range(5)]


CHEVRON_APEX_DEG = 60      # sharp enough that a 45° turn never reads as an L-corner
CHEVRON_ARM = (0.28, 5.0)  # arm thickness: fraction of size, minimum in units


def _chevron(s: float) -> list[Pt]:
    # Thick "^": two arms of thickness t meeting at the apex, ends cut square to
    # each arm, fitted inside an s x s box and centred on its bounding box.
    a = math.radians(CHEVRON_APEX_DEG / 2)
    t = max(CHEVRON_ARM[0] * s, CHEVRON_ARM[1])
    sa, ca = math.sin(a), math.cos(a)
    arm = min(s / (2 * sa), (s - t * sa) / ca)          # outer edge length
    ox, oy = arm * sa, arm * ca                          # outer arm end
    ix, iy = ox - t * ca, oy + t * sa                    # inner arm end
    apex_in = t / sa                                     # inner apex depth
    pts = [(0, 0), (ox, oy), (ix, iy), (0, apex_in), (-ix, iy), (-ox, oy)]
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return [(x - mx, y - my) for x, y in pts]


def _bar(s: float) -> list[Pt]:
    t = max(s / 3, 6)
    return [(-t / 2, -s / 2), (t / 2, -s / 2), (t / 2, s / 2), (-t / 2, s / 2)]


def _local_polygon(type_: str, s: float) -> list[Pt]:
    h = s / 2
    if type_ == "square":
        return [(-h, -h), (h, -h), (h, h), (-h, h)]
    if type_ == "diamond":
        return [(0, -h), (h, 0), (0, h), (-h, 0)]
    if type_ == "triangle":
        return [(0, -h), (h, h), (-h, h)]
    if type_ == "pentagon":
        return _pentagon(s)
    if type_ == "chevron":
        return _chevron(s)
    if type_ == "bar":
        return _bar(s)
    raise ValueError(f"{type_} is not a polygon type")


def _shape(e: Element, cx: float, cy: float) -> list[Primitive]:
    """Primitives for one member of an element, centred on (cx, cy)."""
    s = VIS.size_units(e)
    black = VIS.fills["black"]
    w = VIS.outline_width
    fill = VIS.fills[e.fill] if e.fill else None
    if e.type == "circle":
        return [Ellipse(_r(cx), _r(cy), _r(s / 2), _r(s / 2), fill, black, w)]
    if e.type == "line":
        return [Line(_place([(0, s / 2), (0, -s / 2)], e.orientation, cx, cy), black, w)]
    if e.type == "arrow":
        tail, tip = _place([(0, s / 2), (0, -s / 2)], e.orientation, cx, cy)
        head = max(0.35 * s, VIS.arrow_head_min_units)
        return [Arrow(tail, tip, _r(head), _r(0.8 * head), black, w)]
    pts = _place(_local_polygon(e.type, s), e.orientation, cx, cy)
    return [Polygon(pts, fill, black, w)]


def element_primitives(e: Element) -> list[Primitive]:
    prims: list[Primitive] = []
    for cx, cy in VIS.element_centres(e):
        prims += _shape(e, cx, cy)
    return prims


def frame_primitive() -> Polygon:
    m, u = VIS.outline_width / 2, VIS.cell_units
    return Polygon(((m, m), (u - m, m), (u - m, u - m), (m, u - m)),
                   VIS.fills["white"], VIS.fills["black"], VIS.outline_width)


def figure_primitives(fig: Figure, frame: bool = True) -> list[Primitive]:
    prims: list[Primitive] = [frame_primitive()] if frame else []
    for e in sorted(fig.elements, key=lambda e: -VIS.size_units(e)):   # containers before what sits inside
        prims += element_primitives(e)
    return prims


def arrow_parts(a: Arrow) -> tuple[Line, Polygon]:
    (x0, y0), (x1, y1) = a.tail, a.tip
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    bx, by = x1 - ux * a.head_len, y1 - uy * a.head_len
    nx, ny = -uy * a.head_width / 2, ux * a.head_width / 2
    shaft = Line((a.tail, _pt(bx, by)), a.stroke, a.width)
    head = Polygon((a.tip, _pt(bx + nx, by + ny), _pt(bx - nx, by - ny)), a.stroke, a.stroke, a.width)
    return shaft, head


def translate(prims: list[Primitive], dx: float, dy: float) -> list[Primitive]:
    def mv(pts):
        return tuple(_pt(x + dx, y + dy) for x, y in pts)
    out = []
    for p in prims:
        if isinstance(p, (Polygon, Line)):
            out.append(type(p)(mv(p.points), *[getattr(p, f) for f in p.__dataclass_fields__ if f != "points"]))
        elif isinstance(p, Ellipse):
            out.append(Ellipse(_r(p.cx + dx), _r(p.cy + dy), p.rx, p.ry, p.fill, p.stroke, p.width))
        elif isinstance(p, Arrow):
            (tail,), (tip,) = mv([p.tail]), mv([p.tip])
            out.append(Arrow(tail, tip, p.head_len, p.head_width, p.stroke, p.width))
        elif isinstance(p, Text):
            out.append(Text(_r(p.x + dx), _r(p.y + dy), p.text, p.size, p.fill))
        else:
            raise TypeError(f"unknown primitive {p!r}")
    return out


def bbox(p: Primitive) -> tuple[float, float, float, float]:
    """Bounding box including half the stroke width."""
    if isinstance(p, Ellipse):
        x0, y0, x1, y1 = p.cx - p.rx, p.cy - p.ry, p.cx + p.rx, p.cy + p.ry
    else:
        if isinstance(p, Arrow):
            shaft, head = arrow_parts(p)
            pts = shaft.points + head.points
        else:
            pts = p.points
        xs, ys = [x for x, _ in pts], [y for _, y in pts]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    h = p.width / 2
    return (x0 - h, y0 - h, x1 + h, y1 + h)


def _union(boxes):
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def _reach(prims: list[Primitive], cx: float, cy: float, square: bool) -> float:
    """How far the shapes reach from (cx, cy), stroke included: Euclidean, or Chebyshev for a square container."""
    far = 0.0
    for p in prims:
        if isinstance(p, Ellipse):
            d = max(abs(p.cx - cx), abs(p.cy - cy)) if square else math.hypot(p.cx - cx, p.cy - cy)
            far = max(far, d + p.rx + p.width / 2)
        else:
            pts = arrow_parts(p)[0].points + arrow_parts(p)[1].points if isinstance(p, Arrow) else p.points
            for x, y in pts:
                d = max(abs(x - cx), abs(y - cy)) if square else math.hypot(x - cx, y - cy)
                far = max(far, d + p.width / 2)
    return far


def contains(outer: list[Primitive], inner: list[Primitive]) -> bool:
    """True if `inner` sits inside the circle or upright square `outer` with MIN_GAP clearance."""
    if len(outer) != 1:
        return False
    o = outer[0]
    if isinstance(o, Ellipse) and o.rx == o.ry:
        return _reach(inner, o.cx, o.cy, False) + MIN_GAP <= o.rx - o.width / 2
    if isinstance(o, Polygon) and len(o.points) == 4:
        xs, ys = {x for x, _ in o.points}, {y for _, y in o.points}
        if len(xs) == 2 and len(ys) == 2 and max(xs) - min(xs) == max(ys) - min(ys):
            cx, cy, half = sum(xs) / 2, sum(ys) / 2, (max(xs) - min(xs)) / 2
            return _reach(inner, cx, cy, True) + MIN_GAP <= half - o.width / 2
    return False


@cache
def _parts(e: Element) -> tuple:
    """(bounding box, primitives) for each member of an element."""
    out = []
    for cx, cy in VIS.element_centres(e):
        prims = tuple(_shape(e, cx, cy))
        out.append((_union([bbox(p) for p in prims]), prims))
    return tuple(out)


@cache
def _element_problem(e: Element) -> str | None:
    lo, hi = FRAME_MARGIN, VIS.cell_units - FRAME_MARGIN
    if VIS.size_units(e) < VIS.min_element_units:
        return f"smaller than {VIS.min_element_units} units"
    if any(b[0] < lo or b[1] < lo or b[2] > hi or b[3] > hi for b, _ in _parts(e)):
        return f"closer than {FRAME_MARGIN} units to the frame"
    return None


def _clash(a: tuple, b: tuple, fill_a, fill_b) -> str | None:
    (ba, pa), (bb, pb) = a, b
    gap = max(bb[0] - ba[2], ba[0] - bb[2], bb[1] - ba[3], ba[1] - bb[3])
    if gap >= MIN_GAP:
        return None
    if contains(pa, pb) or contains(pb, pa):
        return "the inner shape has the same fill as its container" if fill_a == fill_b else None
    return f"gap {gap:.1f} < {MIN_GAP} units"


@lru_cache(maxsize=1 << 16)
def _pair_problem(a: Element, b: Element) -> str | None:
    for x in _parts(a):
        for y in _parts(b):
            problem = _clash(x, y, a.fill, b.fill)
            if problem:
                return problem
    return None


@cache
def _cluster_problem(e: Element) -> str | None:
    return next((c for x, y in combinations(_parts(e), 2) if (c := _clash(x, y, e.fill, e.fill))), None)


def figure_problems(fig: Figure) -> list[str]:
    """Layout problems: undersized elements, elements too close to the frame or each other.
    A shape may sit inside a circle or square (set classification's "inside" property) if it
    clears the rim and differs from the container's fill. Results per element and per pair are cached:
    there are few distinct elements and the option search asks about the same ones many times."""
    problems = []
    for i, e in enumerate(fig.elements):
        problem = _element_problem(e) or (_cluster_problem(e) if e.count > 1 else None)
        if problem:
            problems.append(f"#{i} {e.type}@{e.position}: {problem}")
    for (i, a), (j, b) in combinations(enumerate(fig.elements), 2):
        problem = _pair_problem(a, b)
        if problem:
            problems.append(f"#{i} {a.type}@{a.position} and #{j} {b.type}@{b.position}: {problem}")
    return problems


# ---------------------------------------------------------------- SVG

def _fmt(v: float) -> str:
    s = f"{v:.{NDIGITS}f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def _points(pts) -> str:
    return " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in pts)


def _paint(fill, stroke, width) -> str:
    return f'fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{_fmt(width)}"'


def _svg_prim(p: Primitive) -> str:
    if isinstance(p, Polygon):
        return f'<polygon points="{_points(p.points)}" {_paint(p.fill, p.stroke, p.width)}/>'
    if isinstance(p, Ellipse):
        return (f'<ellipse cx="{_fmt(p.cx)}" cy="{_fmt(p.cy)}" rx="{_fmt(p.rx)}" ry="{_fmt(p.ry)}" '
                f'{_paint(p.fill, p.stroke, p.width)}/>')
    if isinstance(p, Line):
        return f'<polyline points="{_points(p.points)}" {_paint(None, p.stroke, p.width)}/>'
    if isinstance(p, Arrow):
        return "\n".join(_svg_prim(part) for part in arrow_parts(p))
    if isinstance(p, Text):
        text = p.text.replace("&", "&amp;").replace("<", "&lt;")
        return (f'<text x="{_fmt(p.x)}" y="{_fmt(p.y)}" font-size="{_fmt(p.size)}" font-family="{FONT_FAMILY}" '
                f'text-anchor="middle" dominant-baseline="central" fill="{p.fill}" stroke="none">{text}</text>')
    raise TypeError(f"unknown primitive {p!r}")


def to_svg(prims: list[Primitive], size: tuple[float, float]) -> str:
    w, h = size
    inch = VIS.cell_print_inches / VIS.cell_units
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_fmt(w)} {_fmt(h)}" '
             f'width="{_fmt(w * inch)}in" height="{_fmt(h * inch)}in" '
             f'stroke-linejoin="round" stroke-linecap="round">']
    lines += [_svg_prim(p) for p in prims]
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- PNG

def _grey(colour: str) -> int:
    r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
    if not r == g == b:
        raise ValueError(f"{colour} is not black, white or grey")
    return r


def _stroke_path(d: ImageDraw.ImageDraw, pts, colour: int, width: float, closed: bool):
    seq = list(pts) + ([pts[0]] if closed else [])
    for a, b in zip(seq, seq[1:]):
        d.line([a, b], fill=colour, width=max(1, round(width)))
    r = width / 2                       # round joins and caps
    for x, y in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=colour)


def _draw(d: ImageDraw.ImageDraw, p: Primitive, k: float):
    if isinstance(p, Polygon):
        pts = [(x * k, y * k) for x, y in p.points]
        if p.fill:
            d.polygon(pts, fill=_grey(p.fill))
        if p.stroke:
            _stroke_path(d, pts, _grey(p.stroke), p.width * k, closed=True)
    elif isinstance(p, Ellipse):
        cx, cy, rx, ry = p.cx * k, p.cy * k, p.rx * k, p.ry * k
        if p.fill:
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=_grey(p.fill))
        if p.stroke:
            h = p.width * k / 2
            d.ellipse([cx - rx - h, cy - ry - h, cx + rx + h, cy + ry + h],
                      outline=_grey(p.stroke), width=max(1, round(p.width * k)))
    elif isinstance(p, Line):
        _stroke_path(d, [(x * k, y * k) for x, y in p.points], _grey(p.stroke), p.width * k, closed=False)
    elif isinstance(p, Arrow):
        for part in arrow_parts(p):
            _draw(d, part, k)
    elif isinstance(p, Text):
        d.text((p.x * k, p.y * k), p.text, fill=_grey(p.fill), font=_font(round(p.size * k)), anchor="mm")
    else:
        raise TypeError(f"unknown primitive {p!r}")


@cache
def _font(px: int):
    """Arial if the system has it (matches the SVG font), else Pillow's built-in font."""
    for path in (Path("C:/Windows/Fonts/arial.ttf"), Path("/Library/Fonts/Arial.ttf"),
                 Path("/usr/share/fonts/truetype/msttcorefonts/Arial.ttf")):
        if path.exists():
            return ImageFont.truetype(str(path), px)
    return ImageFont.load_default(size=px)


def rasterize(prims: list[Primitive], size: tuple[float, float]) -> Image.Image:
    """Draw at SUPERSAMPLE x the final size, without anti-aliasing (pure black, grey and white)."""
    k = VIS.px_per_cell * SUPERSAMPLE / VIS.cell_units
    w, h = (round(v * VIS.px_per_cell / VIS.cell_units) * SUPERSAMPLE for v in size)
    img = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(img)
    for p in prims:
        _draw(d, p, k)
    return img


def to_png(prims: list[Primitive], size: tuple[float, float]) -> bytes:
    big = rasterize(prims, size)
    small = big.resize((big.width // SUPERSAMPLE, big.height // SUPERSAMPLE), Image.Resampling.BOX)
    buf = io.BytesIO()
    small.save(buf, format="PNG", dpi=(VIS.png_dpi, VIS.png_dpi))
    return buf.getvalue()
