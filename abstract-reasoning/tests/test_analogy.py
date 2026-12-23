from abstract_engine.checks import element_diff
from abstract_engine.model import Element, Figure
from abstract_engine.rules import apply_sequence, apply_transform, as_tuples, from_tuples
from abstract_engine.solvers import solve_analogy


def T(*els):
    return as_tuples(Figure(tuple(els)))


def test_geometric_transforms():
    arrow = T(Element("arrow", "TL", orientation=0))
    assert apply_transform("rotate90", None, arrow) == T(Element("arrow", "TR", orientation=90))
    assert apply_transform("reflectLR", None, T(Element("arrow", "TL", orientation=90))) == \
        T(Element("arrow", "TR", orientation=270))
    assert apply_transform("reflectTB", None, arrow) == T(Element("arrow", "BL", orientation=180))
    # A turn then a mirror is a diagonal mirror.
    both = apply_sequence((("rotate90", None), ("reflectLR", None)), arrow)
    assert both == apply_transform("reflectD1", None, arrow)          # mirror on the TL-BR diagonal
    assert both == T(Element("arrow", "TL", orientation=270))
    # Shapes that never rotate keep orientation 0.
    assert apply_transform("rotate90", None, T(Element("square", "T"))) == T(Element("square", "R"))


def test_other_transforms():
    fig = T(Element("circle", "TL", "small", "white"), Element("square", "BR", "medium", "grey"))
    assert apply_transform("invert", None, fig) == T(Element("circle", "TL", "small", "black"),
                                                     Element("square", "BR", "medium", "grey"))
    assert apply_transform("size", 1, fig) == T(Element("circle", "TL", "medium", "white"),
                                                Element("square", "BR", "large", "grey"))
    assert apply_transform("size", -1, fig) is None                      # small cannot shrink
    assert apply_transform("remove", ("type", "circle"), fig) == T(Element("square", "BR", "medium", "grey"))
    assert apply_transform("swap", ("circle", "square"), fig) == T(Element("circle", "BR", "small", "white"),
                                                                   Element("square", "TL", "medium", "grey"))
    added = apply_transform("add", ("triangle", "C", "small", "black", 0), fig)
    assert ("triangle", "C", "small", "black", 0) in added and len(added) == 3
    assert apply_transform("add", ("circle", "C", "small", "black", 0), fig) is None   # type already there
    assert apply_transform("add", ("triangle", "TL", "small", "black", 0), fig) is None  # place taken


def test_solver_finds_unique_answer():
    A = Figure((Element("arrow", "TL", orientation=0), Element("line", "T")))
    B = from_tuples(apply_transform("rotate90", None, as_tuples(A)))
    C = Figure((Element("line", "L"), Element("arrow", "B", orientation=270)))
    sol = solve_analogy(A, B, C)
    assert sol["prediction"] == from_tuples(apply_transform("rotate90", None, as_tuples(C)))


def test_solver_rejects_symmetric_stem():
    # A is a circle in the centre, so any turn or mirror leaves it unchanged: "invert" and
    # "invert then turn" both fit A -> B but give different answers for C.
    A = Figure((Element("circle", "C", fill="white"),))
    B = Figure((Element("circle", "C", fill="black"),))
    C = Figure((Element("square", "TL", fill="white"),))
    sol = solve_analogy(A, B, C)
    assert sol["prediction"] is None and sol["ambiguous"]


def test_element_diff_counts_missing_elements_once():
    a = Figure((Element("circle", "TL"), Element("square", "BR")))
    b = Figure((Element("circle", "TL", fill="black"),))
    assert element_diff(a, b) == 2


def answer(A, B, C):
    return solve_analogy(Figure(A), Figure(B), Figure(C))["prediction"]


def test_solver_rejects_pairs_that_can_be_read_in_two_ways():
    # An arrow turning in the centre: does it turn on the spot, or does the whole figure turn?
    arrow, turned = Element("arrow", "C"), Element("arrow", "C", orientation=90)
    assert answer((arrow,), (turned,), (Element("arrow", "TL"),)) is None
    # A white shape turns black: do the shades swap, or does everything turn black?
    grey = Element("square", "BR", fill="grey")
    A, B = (Element("circle", "TL", fill="white"), grey), (Element("circle", "TL", fill="black"), grey)
    assert answer(A, B, (Element("triangle", "TL", fill="black"), grey)) is None
    # Both shades shown swapping, with an arrow that stays put: only one reading is left.
    still = Element("arrow", "R")
    A = (Element("circle", "TL", fill="white"), Element("square", "T", fill="black"), still)
    B = (Element("circle", "TL", fill="black"), Element("square", "T", fill="white"), still)
    white = Figure((Element("triangle", "TL", fill="white"),))
    assert answer(A, B, (Element("triangle", "TL", fill="black"),)) == white
    # Small shape becomes medium: one size larger, or always medium?
    A, B = (Element("circle", "TL", "small"),), (Element("circle", "TL", "medium"),)
    assert answer(A, B, (Element("square", "BR", "medium"),)) is None
    # Two shapes swap places: the two kinds of shape, or whatever stands in the two places?
    A = (Element("circle", "TL"), Element("square", "BR"))
    B = (Element("circle", "BR"), Element("square", "TL"))
    C = (Element("circle", "TL"), Element("square", "T"), Element("diamond", "BR"))
    assert answer(A, B, C) is None


def test_solver_rejects_changes_that_depend_on_another_shape():
    # A square is added at the top: always at the top, or above the circle?
    circle, square = Element("circle", "C"), Element("square", "T", "small", "black")
    assert answer((circle,), (circle, square), (Element("circle", "L"), Element("diamond", "BR"))) is None
    # Two shapes trade places across the figure: with each other, or each to the opposite side?
    A = (Element("circle", "L"), Element("square", "R"), Element("diamond", "T"))
    B = (Element("circle", "R"), Element("square", "L"), Element("diamond", "T"))
    assert answer(A, B, (Element("circle", "L"), Element("square", "T"), Element("diamond", "C"))) is None
    # The diamond goes: the diamond, or the smallest shape?
    A = (Element("circle", "L", "large"), Element("square", "R", "medium"), Element("diamond", "T", "small"))
    C = (Element("circle", "L", "small"), Element("square", "R", "medium"), Element("diamond", "T", "large"))
    assert answer(A, A[:2], C) is None
