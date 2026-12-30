"""Public interface: catalogue(), generate() and drawing functions.

Questions follow the toolkit's shared question format, with one extra key. "figure" holds the figures
and the rule model as plain data, so a question saved as JSON can be drawn again and checked again.
"""
from __future__ import annotations

import hashlib
import random
import secrets
from collections.abc import Callable, Iterable, Mapping, Sequence
from itertools import combinations

from .builders import build
from .builders.analogy import KINDS
from .builders.series import HARD_LEFT_OUT
from .checks import LETTERS, check_item, failed_checks
from .layout import Drawing, option_drawing, question_drawing, stem_drawing
from .model import Figure
from .render import to_png, to_svg

LEVELS = ("Easy", "Medium", "Hard")
TOPICS = {"Series": "series", "Matrix": "matrix", "Analogy": "analogy", "Set classification": "setclass"}
NAMES = {v: k for k, v in TOPICS.items()}
INSTRUCTIONS = {
    "series": "Which figure comes next in the series?",
    "matrix": "Which figure completes the grid?",
    "analogy": "The first figure changes into the second. "
               "If the third figure changes in the same way, which option is the result?",
    "setclass": "The figures in Set A follow a rule that no figure in Set B follows. "
                "Which option belongs to Set A?",
}
SOURCE = "abstract-engine"
RETRIES = 50                      # fresh designs tried for one question before giving up


# ---------------------------------------------------------------- catalogue

def _families() -> dict[tuple[str, str, str], str]:
    """(format, difficulty, family) -> description, for every family the builders can produce."""
    out = {}
    series = {"turn": "shapes turn", "move": "shapes move around the frame",
              "switch": "shapes switch between two looks",
              "cycle": "a shape goes through three shades or three sizes in turn"}
    for level, most in (("Easy", 2), ("Medium", 3), ("Hard", 4)):
        for combo in [c for n in range(1, most + 1) for c in combinations(sorted(series), n)]:
            if "cycle" in combo:
                if level != "Easy" and len(combo) > 1:          # alone, it would repeat a figure already shown
                    out["series", level, "_".join(combo)] = _sentence(series[k] for k in combo)
                continue
            if level != "Easy" and combo == ("switch",):
                continue        # switches repeat within the five figures, so the answer would already be shown
            text = _sentence(series[k] for k in combo)
            out["series", level, "_".join(combo)] = text
            if level != "Easy":
                out["series", level, "_".join(combo) + "_slow"] = text + "; one change comes only at every second step"
                out["series", level, "_".join(combo) + "_growing"] = text + "; one step gets longer each time"
    for family in HARD_LEFT_OUT:
        del out["series", "Hard", family]
    count = "the number of shapes goes up or down by one"
    out["series", "Easy", "count"] = _sentence([count])
    out["series", "Easy", "count_turn"] = _sentence([count, "the shapes turn"])
    out["series", "Easy", "count_switch"] = _sentence([count, "the shapes switch between two looks"])

    steps = {"count": "the number of shapes", "fill": "the shading", "size": "the size"}
    for combo in (("count",), ("fill",), ("size",), ("count", "fill"), ("count", "size"), ("fill", "size")):
        out["matrix", "Easy", "_".join(combo)] = _sentence([" and ".join(steps[f] for f in combo)]) \
            + (" change" if len(combo) > 1 else " changes") + " by one step along each row"
    each = "one of each {} in every row and column"
    for combo in (("count", "type"), ("size", "type"), ("count", "fill", "type"), ("fill", "size", "type")):
        step = "count" if "count" in combo else "size"
        dist = "shape and each shade" if "fill" in combo else "shape"
        out["matrix", "Medium", "_".join(combo)] = _sentence([each.format(dist), steps[step] + " changes by one step"])
    out |= {
        ("matrix", "Hard", "combine_fill"): "The third cell combines the first two; " + each.format("shade"),
        ("matrix", "Hard", "cancel_fill"): "Places filled in both of the first two cells cancel out; "
                                           + each.format("shade"),
        ("matrix", "Hard", "arithmetic_type"): "Numbers of shapes add or subtract along the row; "
                                               + each.format("shape"),
        ("matrix", "Hard", "arithmetic_fill_type"): "Numbers of shapes add or subtract along the row; "
                                                    + each.format("shape and each shade"),
        ("matrix", "Hard", "count_fill_type"): _sentence([each.format("shape and each shade"),
                                                          "the number of shapes changes by one step"]),
    }

    changes = {"turn": "the whole figure turns", "mirror": "the whole figure is mirrored",
               "invert": "black and white swap", "size": "every shape gets larger or smaller",
               "remove": "one shape is removed", "add": "one shape is added", "swap": "two shapes swap places"}
    for level, table in KINDS.items():
        for kinds in table:
            for g in ("turn", "mirror") if "geometric" in kinds else ("",):
                combo = [g if k == "geometric" else k for k in kinds]
                out["analogy", level, "_".join(combo)] = _sentence(changes[k] for k in combo)

    out |= {
        ("setclass", "Easy", "count"): "Set A has a fixed number of shapes; Set B has other numbers",
        ("setclass", "Medium", "black"): "Set A has a fixed number of black shapes; Set B has other numbers",
        ("setclass", "Medium", "contains_vs_count"): "Set A always contains one kind of shape; "
                                                     "Set B has a fixed number of shapes",
        ("setclass", "Medium", "contains_vs_black"): "Set A always contains one kind of shape; "
                                                     "Set B has a fixed number of black shapes",
        ("setclass", "Hard", "black_equals_white"): "Set A has as many black shapes as white; Set B does not",
        ("setclass", "Hard", "corners"): "Set A has a fixed total number of corners; Set B has other totals",
        ("setclass", "Hard", "inside_shade"): "The inner of two nested shapes has a fixed shade in Set A and other shades "
                                              "in Set B",
        ("setclass", "Hard", "inside_kind"): "The inner of two nested shapes is of a fixed kind in Set A and of other kinds "
                                             "in Set B",
        ("setclass", "Hard", "symmetry"): "Set A mirrors left to right and Set B top to bottom, or the other way round",
    }
    return out


def _sentence(parts: Iterable[str]) -> str:
    text = ", ".join(parts)
    return text[0].upper() + text[1:]


def _template(fmt: str, level: str, family: str) -> str:
    return f"{fmt}_{level.lower()}_{family}"


def catalogue() -> list[dict]:
    """One entry per rule family: {"template", "topic", "difficulty", "description"}."""
    rows = [{"template": _template(fmt, level, family), "topic": NAMES[fmt], "difficulty": level, "description": text}
            for (fmt, level, family), text in _families().items()]
    topics = list(TOPICS)
    return sorted(rows, key=lambda r: (topics.index(r["topic"]), LEVELS.index(r["difficulty"]), r["template"]))


# ---------------------------------------------------------------- generating

def generate(counts: Mapping[str, int], *, topics: Sequence[str] | None = None, seed: int | str | None = None,
             exclude: Iterable[str] = (), on_progress: Callable[[int, int], None] | None = None) -> list[dict]:
    """Questions for {"Easy": 6, "Medium": 10, "Hard": 4}, spread evenly over the topics.

    topics       only these formats: "Series", "Matrix", "Analogy", "Set classification"; None means all
    seed         the same seed and arguments give the same questions; None picks one at random
    exclude      IDs that must not come back
    on_progress  called as on_progress(done, total) after each question

    Raises ValueError with a plain message if the request cannot be met."""
    if not isinstance(counts, Mapping):
        raise ValueError('Give the counts per difficulty, for example {"Easy": 5, "Medium": 5}.')
    for level in counts:
        if level not in LEVELS:
            raise ValueError(f"Unknown difficulty {level!r}. Use Easy, Medium or Hard.")
    names = _topic_names(topics)
    seed = secrets.randbits(48) if seed is None else seed
    offset = _number(seed, "topics") % len(names)
    levels = [level for level in LEVELS for _ in range(_whole_number(counts.get(level, 0), level))]
    plan = [(names[(offset + i) % len(names)], level) for i, level in enumerate(levels)]
    return generate_plan(plan, seed=seed, exclude=exclude, on_progress=on_progress)


def generate_plan(plan: Sequence[tuple[str, str]], *, seed: int | str | None = None, exclude: Iterable[str] = (),
                  on_progress: Callable[[int, int], None] | None = None) -> list[dict]:
    """One question per (topic, difficulty) pair, in that order. For when generate()'s even spread over
    topics is not what you want."""
    for topic, level in plan:
        _topic_names([topic])
        if level not in LEVELS:
            raise ValueError(f"Unknown difficulty {level!r}. Use Easy, Medium or Hard.")
    plan = [tuple(pair) for pair in plan]
    if isinstance(exclude, str):
        raise ValueError("exclude must be a list of question IDs, not a single text.")
    seed = secrets.randbits(48) if seed is None else seed
    letters = _shuffled_blocks(LETTERS, len(plan), _number(seed, "letters", plan))
    random.Random(_number(seed, "order", plan)).shuffle(letters)  # else every five in a row use A to E once
    gaps = iter(_shuffled_blocks(range(9), len(plan), _number(seed, "gaps", plan)))
    skip, out = set(exclude), []
    seen = {_figures_part(i) for i in skip}  # figures already used, whatever options they came with
    for i, ((topic, level), letter) in enumerate(zip(plan, letters, strict=True)):
        fmt = TOPICS[topic]
        gap = next(gaps) if fmt == "matrix" else 8
        for retry in range(RETRIES):
            try:
                rec = build(fmt, _number(seed, i, retry), level, letter, gap)
            except RuntimeError:
                continue
            qid = _question_id(rec)
            if qid not in skip and _figures_part(qid) not in seen and _old_question_id(rec) not in skip:
                break
        else:
            raise ValueError(f"Could not make enough different {level} {topic} questions. "
                             "Ask for fewer, or exclude fewer.")
        seen.add(_figures_part(qid))
        out.append(_question(rec, qid))
        if on_progress:
            on_progress(i + 1, len(plan))
    return out


def _topic_names(topics) -> list[str]:
    if topics is None:
        return list(TOPICS)
    if isinstance(topics, str):
        topics = [topics]
    names = list(dict.fromkeys(topics))
    if not names:
        raise ValueError("Choose at least one topic.")
    for t in names:
        if t not in TOPICS:
            raise ValueError(f"Unknown topic {t!r}. Use one of: {', '.join(TOPICS)}.")
    return [t for t in TOPICS if t in names]


def _whole_number(n, level: str) -> int:
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError(f"The number of {level} questions must be a whole number, 0 or more; got {n!r}.")
    return n


def _number(*parts) -> int:
    """A seed for one purpose, so that changing one question leaves the others as they were."""
    parts = (str(parts[0]), *parts[1:])              # so that 7 and "7" are the same seed
    return int.from_bytes(hashlib.sha256(repr(parts).encode()).digest()[:8], "big")


def _shuffled_blocks(values, n: int, seed: int) -> list:
    """Shuffled runs of all the values, so each is used equally often and never far apart."""
    rng, out = random.Random(seed), []
    while len(out) < n:
        out += rng.sample(list(values), len(values))
    return out[:n]


def _canonical(rec: dict) -> tuple[list, list]:
    stem = [None if d is None else Figure.from_dict(d).canonical() for d in rec["stem"]]
    return stem, sorted(repr(Figure.from_dict(d).canonical()) for d in rec["options"])


def _old_question_id(rec: dict) -> str:
    """The ID as version 1.1 made it, so that `exclude` still knows questions saved then."""
    return "ABS-" + hashlib.sha256(repr((rec["format"], *_canonical(rec))).encode()).hexdigest()[:8].upper()


def _question_id(rec: dict) -> str:
    """Four characters for the question figures, then four for the options, whose order does not matter."""
    stem, options = _canonical(rec)
    return "ABS-" + "".join(hashlib.sha256(repr(part).encode()).hexdigest()[:4] for part in ((rec["format"], stem), options)).upper()


def _figures_part(question_id: str) -> str:
    return question_id[:8]


def _question(rec: dict, qid: str) -> dict:
    image = f"{qid}.png"
    q = {
        "id": qid,
        "type": "abstract",
        "topic": NAMES[rec["format"]],
        "template": _template(rec["format"], rec["difficulty"], rec["family"]),
        "difficulty": rec["difficulty"],
        "stem": [{"type": "paragraph", "runs": [{"text": INSTRUCTIONS[rec["format"]]}], "indent": False},
                 {"type": "image", "name": image}],
        "options": [{"label": x, "runs": []} for x in LETTERS],
        "options_layout": "image",
        "key": rec["key"],
        "explanation": rec["explanation"],
        "wrong_reasons": rec["why"],
        "images": {},
        "source": SOURCE,
        "figure": {k: rec[k] for k in ("format", "model", "stem", "options", "dcodes")},
    }
    q["images"][image] = question_png(q)
    return q


# ---------------------------------------------------------------- drawing and checking a question

def _figures(question: dict) -> tuple[str, list, list]:
    try:
        f = question["figure"]
    except KeyError:
        raise ValueError("This question was not made by abstract_engine: it has no figure data.") from None
    return f["format"], [d and Figure.from_dict(d) for d in f["stem"]], [Figure.from_dict(d) for d in f["options"]]


def _drawing(question: dict) -> Drawing:
    fmt, stem, options = _figures(question)
    return question_drawing(fmt, stem, options)


def question_svg(question: dict) -> str:
    """The question figures and the five lettered options as one SVG."""
    return to_svg(*_drawing(question))


def question_png(question: dict) -> bytes:
    """The same picture as question_svg, as the PNG stored in question["images"]."""
    return to_png(*_drawing(question))


def figure_parts(question: dict, kind: str = "png") -> dict[str, bytes | str]:
    """The picture in parts, for a page that lays out the options itself: {"stem": ..., "A": ..., "E": ...}.
    The option figures carry no letter. kind is "png" (bytes) or "svg" (text)."""
    if kind not in ("png", "svg"):
        raise ValueError('kind must be "png" or "svg".')
    draw = to_png if kind == "png" else to_svg
    fmt, stem, options = _figures(question)
    return {"stem": draw(*stem_drawing(fmt, stem)),
            **{x: draw(*option_drawing(f)) for x, f in zip(LETTERS, options, strict=True)}}


def check_question(question: dict) -> list[str]:
    """Run every check again on a question; an empty list means it passed."""
    _figures(question)
    rec = {**question["figure"], "difficulty": question["difficulty"], "key": question["key"]}
    return failed_checks(check_item(rec))


__all__ = ["LEVELS", "TOPICS", "catalogue", "check_question", "figure_parts", "generate", "generate_plan",
           "question_png", "question_svg"]
