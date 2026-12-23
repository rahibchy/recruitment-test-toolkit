import io
import xml.etree.ElementTree as ET

import pytest
from helpers import random_figures
from PIL import Image

from abstract_engine.model import FILLS, SIZES, TYPE_SPECS, TYPES, Element, Figure, load_visual, orientations
from abstract_engine.render import (
    SUPERSAMPLE,
    Arrow,
    Ellipse,
    Line,
    Polygon,
    arrow_parts,
    figure_primitives,
    figure_problems,
    rasterize,
    to_png,
    to_svg,
)

VIS = load_visual()
CELL = (100, 100)


def every_single_element():
    for t in TYPES:
        spec = TYPE_SPECS[t]
        for s in spec.sizes:
            for f in (FILLS if spec.fillable else (None,)):
                for o in orientations(t):
                    yield Element(t, "C", s, f, o)


def png(fig):
    return to_png(figure_primitives(fig), CELL)


def parse_svg(text):
    """Read an SVG back into primitives, to show that SVG and PNG are drawn from the same list."""
    def points(node):
        return tuple(tuple(float(v) for v in pair.split(",")) for pair in node.get("points").split())
    prims = []
    for node in ET.fromstring(text):
        tag, width = node.tag.rsplit("}", 1)[-1], float(node.get("stroke-width"))
        fill, stroke = (None if node.get(k) == "none" else node.get(k) for k in ("fill", "stroke"))
        if tag == "polygon":
            prims.append(Polygon(points(node), fill, stroke, width))
        elif tag == "ellipse":
            prims.append(Ellipse(*(float(node.get(k)) for k in ("cx", "cy", "rx", "ry")), fill, stroke, width))
        else:
            assert tag == "polyline"
            prims.append(Line(points(node), stroke, width))
    return prims


@pytest.mark.parametrize("e", list(every_single_element()), ids=str)
def test_every_element_renders_cleanly(e):
    fig = Figure((e,))
    assert len(figure_primitives(fig)) >= 2          # frame + element
    assert figure_problems(fig) == []


def test_svg_round_trip_matches_primitive_list():
    figs = [Figure((e,)) for e in every_single_element()] + random_figures(30, seed=7)
    for fig in figs:
        prims = figure_primitives(fig)
        flat = [q for p in prims for q in (arrow_parts(p) if isinstance(p, Arrow) else (p,))]
        assert parse_svg(to_svg(prims, CELL)) == flat


def test_svg_uses_only_configured_colours():
    allowed = set(VIS.fills.values()) | {"none"}
    for fig in random_figures(30, seed=7):
        svg = to_svg(figure_primitives(fig), CELL)
        for attr in ("fill", "stroke"):
            for part in svg.split(f' {attr}="')[1:]:
                assert part.split('"')[0] in allowed


def test_png_size_and_dpi():
    img = Image.open(io.BytesIO(png(random_figures(1, seed=7)[0])))
    assert img.size == (240, 240)
    assert tuple(round(v) for v in img.info["dpi"]) == (240, 240)


def test_hires_raster_has_only_black_white_grey():
    greys = {int(VIS.fills[f][1:3], 16) for f in FILLS}
    for fig in random_figures(10, seed=7):
        img = rasterize(figure_primitives(fig), CELL)
        assert img.size == (240 * SUPERSAMPLE, 240 * SUPERSAMPLE)
        assert {v for _, v in img.getcolors()} <= greys


def test_rendering_is_deterministic():
    a = random_figures(5, seed=11)
    b = random_figures(5, seed=11)
    assert a == b
    assert [png(f) for f in a] == [png(f) for f in b]


@pytest.mark.parametrize("t", [t for t in TYPES if len(orientations(t)) > 1])
def test_every_rotation_looks_different(t):
    fill = "grey" if TYPE_SPECS[t].fillable else None
    for size in TYPE_SPECS[t].sizes:
        images = {rasterize(figure_primitives(Figure((Element(t, "C", size, fill, o),))), CELL).tobytes()
                  for o in orientations(t)}
        assert len(images) == len(orientations(t))


def test_arrow_head_meets_minimum():
    for size in SIZES:
        (arrow,) = figure_primitives(Figure((Element("arrow", "C", size),)), frame=False)
        assert isinstance(arrow, Arrow)
        assert arrow.head_len >= VIS.arrow_head_min_units


def test_chevron_fits_its_size_and_keeps_its_notch():
    for size in TYPE_SPECS["chevron"].sizes:
        (poly,) = figure_primitives(Figure((Element("chevron", "C", size),)), frame=False)
        xs, ys = [x for x, _ in poly.points], [y for _, y in poly.points]
        assert max(max(xs) - min(xs), max(ys) - min(ys)) <= VIS.sizes[size] + 1e-6
        apex_in, inner_end = poly.points[3], poly.points[2]
        assert inner_end[1] - apex_in[1] >= 3            # notch at least 3 units deep


def test_layout_problems_detected():
    crowded = Figure((Element("square", "TL", "large"), Element("square", "T", "large")))
    assert any("gap" in p for p in figure_problems(crowded))
    corners = Figure(tuple(Element("circle", p, "large") for p in ("TL", "TR", "BL", "BR")))
    assert figure_problems(corners) == []
    for n in range(1, 7):
        assert figure_problems(Figure((Element("square", "C", "large", count=n),))) == []


def test_random_figures_are_clean():
    for fig in random_figures(50, seed=3):
        assert 1 <= sum(e.count for e in fig.elements) <= 6
        assert figure_problems(fig) == []
