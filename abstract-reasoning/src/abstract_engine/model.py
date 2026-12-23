"""Element, Figure and attribute domains.

A figure is a list of elements; every attribute value is drawn from a fixed
domain and stored in canonical form, so two figures that look the same compare
equal (for example a line at 180° is stored as a line at 0°).
"""
from __future__ import annotations

import tomllib
from dataclasses import dataclass
from functools import cached_property, lru_cache
from importlib.resources import files

TYPES = ("circle", "square", "triangle", "diamond", "pentagon",
         "arrow", "line", "chevron", "bar")
# A dot is stored as a small black circle: at the 12-unit minimum size the two
# cannot be told apart, so they must never count as different types.
ALIASES = {"dot": {"type": "circle", "size": "small", "fill": "black"}}
FILLS = ("white", "grey", "black")
SIZES = ("small", "medium", "large")
ATTRS = ("position", "size", "fill", "orientation", "count")

# 3x3 grid of positions: corners, edge midpoints, centre.
POSITIONS = ("TL", "T", "TR", "L", "C", "R", "BL", "B", "BR")
# Tracks are ordered clockwise; movement rules step along them.
TRACKS = {
    "ring8": ("TL", "T", "TR", "R", "BR", "B", "BL", "L"),
    "corners4": ("TL", "TR", "BR", "BL"),
}

MAX_COUNT = 6          # repeated elements per cluster
MAX_ELEMENTS = 6       # elements per figure, counting cluster members


@dataclass(frozen=True)
class TypeSpec:
    rotation_step: int | None   # degrees between allowed orientations; None = never rotated
    period: int                 # the figure looks identical after this many degrees
    fillable: bool
    sizes: tuple[str, ...] = SIZES


# Orientation 0° points up; angles run clockwise.
TYPE_SPECS = {
    "circle":   TypeSpec(None, 360, True),
    "square":   TypeSpec(None, 360, True),   # 90° looks identical; 45° is a diamond
    "diamond":  TypeSpec(None, 360, True),   # likewise
    "triangle": TypeSpec(90, 360, True),     # 45° steps are hard to read
    "pentagon": TypeSpec(90, 360, True),
    "arrow":    TypeSpec(45, 360, False),
    "chevron":  TypeSpec(45, 360, True, ("medium", "large")),   # too small to read at 14 units
    "line":     TypeSpec(45, 180, False),
    "bar":      TypeSpec(45, 180, True),
}

# Cluster layouts for count 1-6, as offsets from the cell centre in units of
# Visual.count_spacing.
COUNT_LAYOUTS = {
    1: ((0, 0),),
    2: ((-0.5, 0), (0.5, 0)),
    3: ((-1, 0), (0, 0), (1, 0)),
    4: ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)),
    5: ((-1, -0.5), (0, -0.5), (1, -0.5), (-0.5, 0.5), (0.5, 0.5)),
    6: ((-1, -0.5), (0, -0.5), (1, -0.5), (-1, 0.5), (0, 0.5), (1, 0.5)),
}


# A pentagon's direction is easy to miss, so no question depends on it.
HARD_TO_READ_TURNED = ("pentagon",)


def orientations(type_: str) -> tuple[int, ...]:
    """Distinct orientations a type may take, in canonical form."""
    spec = TYPE_SPECS[type_]
    if spec.rotation_step is None:
        return (0,)
    return tuple(range(0, spec.period, spec.rotation_step))


@dataclass(frozen=True)
class Element:
    type: str
    position: str = "C"
    size: str | None = None     # None: "medium"
    fill: str | None = None     # None: "white", or no fill for line and arrow
    orientation: int = 0
    count: int = 1

    def __post_init__(self):
        alias = ALIASES.get(self.type)
        if alias:
            for attr in ("size", "fill"):
                if getattr(self, attr) not in (None, alias[attr]):
                    raise ValueError(f"a {self.type} is always {alias['size']} and {alias['fill']}")
            for attr, value in alias.items():
                object.__setattr__(self, attr, value)
        spec = TYPE_SPECS.get(self.type)
        if spec is None:
            raise ValueError(f"unknown element type {self.type!r}")
        if self.position not in POSITIONS:
            raise ValueError(f"unknown position {self.position!r}")

        size = self.size or "medium"
        if size not in spec.sizes:
            raise ValueError(f"{self.type} comes in sizes {spec.sizes}, got {size!r}")

        if spec.fillable:
            fill = self.fill or "white"
            if fill not in FILLS:
                raise ValueError(f"unknown fill {fill!r}")
        elif self.fill is not None:
            raise ValueError(f"{self.type} has no fill")
        else:
            fill = None

        if not isinstance(self.orientation, int) or isinstance(self.orientation, bool):
            raise ValueError(f"orientation must be an int, got {self.orientation!r}")
        orient = self.orientation % 360
        if spec.rotation_step is None:
            if orient:
                raise ValueError(f"{self.type} is never rotated")
        elif orient % spec.rotation_step:
            raise ValueError(f"{self.type} rotates in {spec.rotation_step}° steps, got {orient}°")
        orient %= spec.period

        if not isinstance(self.count, int) or not 1 <= self.count <= MAX_COUNT:
            raise ValueError(f"count must be 1-{MAX_COUNT}, got {self.count!r}")
        if self.count > 1 and self.position != "C":
            raise ValueError("clusters (count > 1) are laid out from the centre")

        object.__setattr__(self, "size", size)
        object.__setattr__(self, "fill", fill)
        object.__setattr__(self, "orientation", orient)

    def to_dict(self) -> dict:
        return {"type": self.type, "position": self.position, "size": self.size,
                "fill": self.fill, "orientation": self.orientation, "count": self.count}

    @classmethod
    def from_dict(cls, d: dict) -> Element:
        return cls(**d)

    def sort_key(self) -> tuple:
        return (self.type, self.position, self.size or "", self.fill or "",
                self.orientation, self.count)


@dataclass(frozen=True)
class Figure:
    elements: tuple[Element, ...] = ()

    def __post_init__(self):
        elements = tuple(self.elements)
        for e in elements:
            if not isinstance(e, Element):
                raise TypeError(f"not an Element: {e!r}")
        total = sum(e.count for e in elements)
        if total > MAX_ELEMENTS:
            raise ValueError(f"a figure holds at most {MAX_ELEMENTS} elements, got {total}")
        object.__setattr__(self, "elements", elements)

    def to_dict(self) -> dict:
        return {"elements": [e.to_dict() for e in self.elements]}

    @classmethod
    def from_dict(cls, d: dict) -> Figure:
        return cls(tuple(Element.from_dict(e) for e in d["elements"]))

    @cached_property
    def _canonical(self) -> tuple:
        return tuple(sorted(e.sort_key() for e in self.elements))

    def canonical(self) -> tuple:
        """Order-independent identity: figures with the same elements match."""
        return self._canonical


@dataclass(frozen=True)
class Visual:
    """Drawing constants from visual.toml."""
    cell_units: float
    png_dpi: int
    outline_width: float
    inner_width: float
    min_element_units: float
    fills: dict
    sizes: dict
    grid: tuple
    arrow_head_min_units: float
    cell_print_inches: float

    @property
    def px_per_cell(self) -> int:
        return round(self.cell_print_inches * self.png_dpi)

    @property
    def count_spacing(self) -> float:
        # Large elements plus stroke, with a clear gap between cluster members.
        return self.sizes["large"] + 6

    def position_xy(self, position: str) -> tuple[float, float]:
        i = POSITIONS.index(position)
        return (self.grid[i % 3], self.grid[i // 3])

    def size_units(self, e: Element) -> float:
        return self.sizes[e.size]

    def element_centres(self, e: Element) -> list[tuple[float, float]]:
        cx, cy = self.position_xy(e.position)
        s = self.count_spacing
        return [(cx + dx * s, cy + dy * s) for dx, dy in COUNT_LAYOUTS[e.count]]


@lru_cache(maxsize=1)
def load_visual() -> Visual:
    v = tomllib.loads((files(__package__) / "visual.toml").read_text(encoding="utf-8"))
    return Visual(**{**v, "grid": tuple(v["grid"])})
