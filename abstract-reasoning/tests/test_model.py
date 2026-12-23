import json

import pytest

from abstract_engine.model import FILLS, SIZES, TYPE_SPECS, TYPES, Element, Figure, load_visual, orientations


def test_orientation_domains():
    assert orientations("arrow") == (0, 45, 90, 135, 180, 225, 270, 315)
    assert orientations("chevron") == orientations("arrow")
    assert orientations("line") == (0, 45, 90, 135)
    assert orientations("bar") == (0, 45, 90, 135)
    assert orientations("triangle") == (0, 90, 180, 270)
    assert orientations("pentagon") == (0, 90, 180, 270)
    for t in ("circle", "square", "diamond"):
        assert orientations(t) == (0,)


def test_orientation_is_canonical():
    assert Element("line", orientation=180) == Element("line", orientation=0)
    assert Element("bar", orientation=225).orientation == 45
    assert Element("arrow", orientation=360).orientation == 0
    assert Element("arrow", orientation=-90).orientation == 270


def test_defaults_per_type():
    e = Element("circle")
    assert (e.size, e.fill, e.position) == ("medium", "white", "C")
    assert Element("line").fill is None
    assert Element("arrow").fill is None


def test_dot_is_a_small_black_circle():
    assert Element("dot", "TL") == Element("circle", "TL", "small", "black")
    assert Element("dot", size="small", fill="black") == Element("dot")
    assert Element("dot", count=3).to_dict()["type"] == "circle"
    assert "dot" not in TYPES


def test_chevron_has_no_small_size():
    assert TYPE_SPECS["chevron"].sizes == ("medium", "large")
    with pytest.raises(ValueError):
        Element("chevron", size="small")


@pytest.mark.parametrize("kwargs", [
    {"type": "hexagon"},
    {"type": "circle", "position": "X"},
    {"type": "circle", "size": "huge"},
    {"type": "circle", "fill": "striped"},
    {"type": "square", "orientation": 45},      # would be a diamond
    {"type": "square", "orientation": 90},      # looks identical
    {"type": "circle", "orientation": 90},
    {"type": "triangle", "orientation": 45},
    {"type": "arrow", "orientation": 30},
    {"type": "line", "fill": "black"},
    {"type": "arrow", "fill": "white"},
    {"type": "dot", "size": "large"},
    {"type": "dot", "fill": "grey"},
    {"type": "circle", "count": 0},
    {"type": "circle", "count": 7},
    {"type": "circle", "position": "TL", "count": 2},
])
def test_invalid_elements_rejected(kwargs):
    with pytest.raises(ValueError):
        Element(**kwargs)


def test_figure_element_limit():
    Figure(tuple(Element("dot", p) for p in ("TL", "T", "TR", "L", "C", "R")))
    with pytest.raises(ValueError):
        Figure(tuple(Element("dot", p) for p in ("TL", "T", "TR", "L", "C", "R", "BL")))
    with pytest.raises(ValueError):
        Figure((Element("dot", "C", count=6), Element("dot", "TL")))


def test_json_round_trip_and_identity():
    fig = Figure((Element("arrow", "C", "large", None, 135),
                  Element("triangle", "TR", "small", "grey", 270),
                  Element("square", "C", "medium", "black", count=4)))
    back = Figure.from_dict(json.loads(json.dumps(fig.to_dict())))
    assert back == fig
    assert back.canonical() == fig.canonical()
    reordered = Figure(tuple(reversed(fig.elements)))
    assert reordered.canonical() == fig.canonical()
    changed = Figure(fig.elements[:1] + (Element("triangle", "TR", "small", "black", 270),) + fig.elements[2:])
    assert changed.canonical() != fig.canonical()


def test_visual_constants():
    vis = load_visual()
    assert set(vis.sizes) == set(SIZES)
    assert set(vis.fills) == set(FILLS)
    assert min(vis.sizes.values()) >= vis.min_element_units
    assert vis.px_per_cell == 240
    assert vis.position_xy("TL") == (20, 20) and vis.position_xy("BR") == (80, 80)
    assert set(TYPE_SPECS) == set(TYPES)
