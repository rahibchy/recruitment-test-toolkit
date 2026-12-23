"""Shared by the tests."""
import random

from abstract_engine.model import FILLS, POSITIONS, TYPE_SPECS, TYPES, Element, Figure, orientations
from abstract_engine.render import figure_problems


def random_figures(n: int, seed: int) -> list[Figure]:
    """Random figures without layout problems."""
    rng, out = random.Random(seed), []
    while len(out) < n:
        k = rng.randint(1, 5)
        fig = Figure(tuple(
            Element(t, p, rng.choice(TYPE_SPECS[t].sizes), rng.choice(FILLS) if TYPE_SPECS[t].fillable else None,
                    rng.choice(orientations(t)))
            for t, p in zip(rng.sample(TYPES, k), rng.sample(POSITIONS, k), strict=True)))
        if not figure_problems(fig):
            out.append(fig)
    return out
