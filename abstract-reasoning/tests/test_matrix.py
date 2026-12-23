"""Matrix rules, solver and builder, with one question written by hand."""

from abstract_engine.checks import LETTERS, check_matrix, matrix_vector, mode_scores
from abstract_engine.model import Element, Figure
from abstract_engine.rules import MatrixRule, cell_figure, grid_values, matrix_cells
from abstract_engine.solvers import solve_matrix


def example2():
    rules = (MatrixRule("distribution", "type", (("circle", "square", "triangle"), 1)),
             MatrixRule("progression", "count", (1, (1, 1, 1))),
             MatrixRule("row_constant", "fill", ("white", "grey", "black")),
             MatrixRule("constant", "size", ("medium",)))
    cells = [cell_figure("cluster", f) for f in matrix_cells("cluster", rules)]
    missing = 3                                          # row 2, column 1

    def opt(t, fill, n):
        return Figure((Element(t, "C", "medium", fill, 0, n),))

    options = [opt("square", "grey", 2), opt("circle", "grey", 1), opt("square", "grey", 1),
               opt("square", "white", 2), opt("circle", "grey", 2)]
    rec = {"id": "EX2", "format": "matrix", "difficulty": "Medium",
           "model": {"layout": "cluster", "rules": [r.to_dict() for r in rules], "missing_cell": missing},
           "stem": [c.to_dict() if i != missing else None for i, c in enumerate(cells)],
           "options": [o.to_dict() for o in options], "key": "C",
           "dcodes": {"A": "D02", "B": "D01", "D": "D02+D01", "E": "D02+D01"}, "why": {}}
    return rec, cells, missing


def test_example2_grid():
    _, cells, _ = example2()
    first = [(c.elements[0].type, c.elements[0].fill, c.elements[0].count) for c in cells]
    assert first[:3] == [("circle", "white", 1), ("square", "white", 2), ("triangle", "white", 3)]
    assert first[4:6] == [("triangle", "grey", 2), ("circle", "grey", 3)]
    assert first[6:] == [("triangle", "black", 1), ("circle", "black", 2), ("square", "black", 3)]


def test_example2_solver_and_checks():
    rec, cells, missing = example2()
    stem = [c if i != missing else None for i, c in enumerate(cells)]
    pred = solve_matrix(stem, missing)["prediction"]
    assert pred.canonical() == Figure.from_dict(rec["options"][2]).canonical()
    res = check_matrix(rec)
    assert res["passed"], res


def test_example2_mode_scores():
    rec, _, _ = example2()
    opts = [Figure.from_dict(d) for d in rec["options"]]
    scores = mode_scores(opts, lambda f: matrix_vector(f, "cluster"))
    assert dict(zip(LETTERS, scores)) == {"A": 7, "B": 5, "C": 6, "D": 4, "E": 6}


def test_set_rules():
    rows = ((("TL", "C"), ("C", "BR")),) * 3
    union = grid_values(MatrixRule("union", "positions", rows))
    xor = grid_values(MatrixRule("xor", "positions", rows))
    assert union[0][2] == {"TL", "C", "BR"} and xor[0][2] == {"TL", "BR"}


def _set_matrix(op, missing):
    rows = ((("TL", "C"), ("C", "BR")), (("T", "L"), ("L", "R")), (("TR", "B"), ("B", "BL")))
    rules = (MatrixRule(op, "positions", rows), MatrixRule("constant", "type", ("circle",)),
             MatrixRule("constant", "fill", ("black",)), MatrixRule("constant", "size", ("small",)))
    cells = [cell_figure("grid", f) for f in matrix_cells("grid", rules)]
    return [c if i != missing else None for i, c in enumerate(cells)], cells[missing]


def test_xor_is_determined_in_any_column():
    for missing in range(9):
        stem, key = _set_matrix("xor", missing)
        assert solve_matrix(stem, missing)["prediction"].canonical() == key.canonical()


def test_union_is_ambiguous_outside_the_third_column():
    stem, key = _set_matrix("union", 5)
    assert solve_matrix(stem, 5)["prediction"].canonical() == key.canonical()
    stem, _ = _set_matrix("union", 3)
    assert solve_matrix(stem, 3)["prediction"] is None


def test_equal_totals_are_a_second_reading():
    """1 + 2 = 3 and 2 + 1 = 3, but every row also has six shapes; the two rules fill the gap differently."""
    counts = [1, 2, 3, 2, 1, 3, 1, 1, None]
    cells = [n and cell_figure("cluster", {"type": "circle", "size": "small", "fill": "black", "count": n})
             for n in counts]
    assert solve_matrix(cells, 8)["prediction"] is None
    cells[:6] = [cell_figure("cluster", {"type": "circle", "size": "small", "fill": "black", "count": n})
                 for n in (1, 2, 3, 2, 2, 4)]
    assert solve_matrix(cells, 8)["prediction"].elements[0].count == 2
