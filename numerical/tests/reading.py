"""Reads a finished question the way a person would: from its text only."""
import ast
import re
from fractions import Fraction as F

NUMBER = re.compile(r"−?\d+(?:,\d{3})*(?:\.\d+)?")


def text_of(question) -> str:
    """The wording of the stem, without its table."""
    return " ".join("".join(r["text"] for r in b["runs"]) for b in question["stem"] if b["type"] == "paragraph")


class Grid:
    """One printed table: its column headings, its row names and its cells."""

    def __init__(self, block):
        header, *body = block["rows"]
        self.columns, self.names = header[1:], [row[0] for row in body]
        self.rows = [[cell_value(cell) for cell in row[1:]] for row in body]

    def column(self, heading):
        """The cells under a heading, or under the one that starts with these words."""
        found = [i for i, c in enumerate(self.columns) if c == heading] or \
                [i for i, c in enumerate(self.columns) if c.startswith(heading)]
        assert len(found) == 1, (heading, self.columns)
        return [row[found[0]] for row in self.rows]

    def row(self, name):
        return self.rows[self.names.index(name)]

    def named_in(self, text):
        """The one row whose name appears in the text."""
        found = [n for n in self.names if re.search(rf"\b{re.escape(n)}\b", text, re.I)]
        assert len(found) == 1, (found, text)
        return found[0]


def cell_value(cell: str):
    """A number, a clock time in minutes, or a signed percent such as −15%."""
    if m := re.fullmatch(r"(\d\d):(\d\d)", cell):
        return F(int(m[1]) * 60 + int(m[2]))
    return value(cell.lstrip("+").rstrip("%"))


def tables_of(question) -> list:
    return [Grid(block) for block in question["stem"] if block["type"] == "table"]


def value(s: str) -> F:
    return F(s.replace(",", "").replace("−", "-"))


def numbers(s: str) -> list:
    return [value(n) for n in NUMBER.findall(s)]


def option_value(s: str):
    """What an option says: a number, a ratio as a fraction, or an inequality as (sign, number)."""
    if s in ("No change", "No profit or loss"):
        return F(0)
    if m := re.fullmatch(r"x ([<>≤≥]) (−?\d+)", s):
        return m[1], value(m[2])
    if m := re.fullmatch(r"(\d+) : (\d+)", s):
        return F(int(m[1]), int(m[2]))
    if m := re.fullmatch(r"(\d+)/(\d+)", s):
        return F(int(m[1]), int(m[2]))
    if s == "π":
        return F(1)
    found = numbers(s)
    if not found:                 # a name from a table
        return s
    assert len(found) == 1, s
    return -found[0] if s.startswith(("Loss", "Decrease")) else found[0]


# ------------------------------------------------------------------ checking the working
SYMBOLS = str.maketrans({"×": "*", "÷": "/", "−": "-", "²": "^", "$": "", ",": "", "%": ""})
UNITS = re.compile(r"\s+(?:litres|hours?|days|minutes|km/h|km|worker-days|deliveries|of these|of the order|of the job|"
                   r"percentage points?|staff|tonnes|units|tankers|ml|g|minutes|solans|marens|tavins|korets|drennas|velors)$")


def _number(piece: str):
    """The value of a piece of arithmetic, or None if it is not arithmetic."""
    piece = UNITS.sub("", piece.strip().rstrip(".")).translate(SYMBOLS).replace("^", "**2")
    piece = piece.replace(" : ", " / ")
    piece = re.sub(r"(\d)π", r"\1*(355/113)", piece).replace("π", "(355/113)")
    if not re.fullmatch(r"[\d.\s+\-*/()]+", piece):
        return None

    def run(node):
        if isinstance(node, ast.Constant):
            return F(str(node.value))
        if isinstance(node, ast.UnaryOp):
            return -run(node.operand)
        a, b = run(node.left), run(node.right)
        return {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b,
                ast.Div: lambda: a / b, ast.Pow: lambda: a**b}[type(node.op)]()

    try:
        return run(ast.parse(piece.strip(), mode="eval").body)
    except SyntaxError:           # half of something like (0, −4)
        return None


def check_working(text: str) -> int:
    """Recalculate every 'arithmetic = number' in a worked solution. Returns how many were checked."""
    checked = 0
    for sentence in re.split(r"\. |, | and |(?<! ): ", text):
        first, *rest = sentence.split(" = ")
        # "The first 50 deliveries pay 50 × $9" ends in arithmetic after some words
        first = re.sub(r"^.*(?:be|by|for|pay|has|takes|is) (?=[(\d−$][^a-zA-Z]*$)", "", first)
        pieces = [_number(p) for p in (first, *rest)]
        for left, right in zip(pieces, pieces[1:]):
            if left is not None and right is not None:
                assert left == right, f"{sentence!r} does not add up"
                checked += 1
    return checked
