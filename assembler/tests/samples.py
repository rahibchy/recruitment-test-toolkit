"""Made-up questions for the tests: numbers, tables, lists and placeholder figures."""

from __future__ import annotations

import io
import random
from functools import lru_cache

from PIL import Image, ImageDraw

LETTERS = "ABCDEF"


def run(text, **style):
    return {"text": text, **style}


def paragraph(text, **more):
    return {"type": "paragraph", "runs": [run(text)], "indent": False, **more}


def question(i, options, key, *, type="numerical", difficulty="Medium", topic="", template=None, stem=None, layout="list", images=None, explanation="", wrong=None):
    return {
        "id": i, "type": type, "topic": topic, "template": template, "difficulty": difficulty,
        "stem": stem or [paragraph(f"Question {i}?")],
        "options": [{"label": LETTERS[n], "runs": [run(o)] if o else []} for n, o in enumerate(options)],
        "options_layout": layout, "key": key, "explanation": explanation, "wrong_reasons": wrong or {},
        "images": images or {}, "source": "tests",
    }  # fmt: skip


def numbers(count, difficulty="Medium", prefix="NUM", seed=1, templates=True):
    """Number questions of varied shapes. The correct option of number n is worked out here, so
    tests can check it without the assembler."""
    rng = random.Random(f"{seed}{difficulty}{prefix}")
    out = []
    for n in range(count):
        a, b = rng.randint(12, 97), rng.randint(3, 9)
        shape = n % 5
        if shape == 0:
            stem = [paragraph(f"A shop sells notebooks at ${a}.50 for a box of {b}. A school orders {b * 4} notebooks for its library and pays with a gift card. How much does the order cost?")]
            values = [f"${v:,}" for v in (a * 4 + 2, a * 4, a * 5 + 2, a * 3 + 1, a * 4 + 22)]
        elif shape == 1:
            stem = [
                paragraph("The table shows the number of parcels sorted at three depots."),
                {"type": "table", "header_rows": 1, "rows": [["Depot", "Monday", "Tuesday", "Wednesday"], ["North", f"1,{a}5", "980", "1,120"], ["Riverside", "845", f"{a}0", "905"], ["West Gate", "1,300", "1,275", f"1,{b}10"]]},
                paragraph(f"By what percentage did the number at the North depot rise from Tuesday to Wednesday, to the nearest whole number, if {n} parcels are left out?"),
            ]
            values = [f"{v}%" for v in (14, 11, 13, 16, 20 + n)]
        elif shape == 2:
            stem = [paragraph(f"If x² − {a}x + {b} = 0 and √y ≤ {b}, which of the following must be true for y ≥ 0?")]
            values = [f"y ≤ {b * b}", f"y ≥ {b * b}", f"x = {a}", f"x + y ≤ {a}", f"y ÷ x ≥ {a + b} × π"]
        elif shape == 3:
            stem = [paragraph(f"Two trains leave stations {a * 5} km apart at the same time and travel towards each other."), {"type": "bullets", "items": [[run(f"The first travels at {a} km/h.")], [run(f"The second travels at {a + b} km/h and stops for 10 minutes after the first hour.")]]}, paragraph("Which statement is correct?")]
            values = [f"They meet after about {b} hours, nearer to the station the first train left from than to the middle of the line.", f"They meet after about {b + 1} hours.", "The second train reaches the other station before they meet.", f"They are still {a} km apart after two hours.", "They meet at the middle of the line."]
        else:
            stem = [paragraph(f"What is {a} × {b} − {b}² + {n}?")]
            values = [str(v) for v in (a * b - b * b + n, a * b + b * b + n, a * b - b + n, a * b + n, a * b - 2 * b + n + 1000)]
        right = values[0]
        rng.shuffle(values)
        key = LETTERS[values.index(right)]
        wrong = {LETTERS[k]: f"This comes from mistake number {k + 1}, made at the last step." for k in range(5) if LETTERS[k] != key}
        out.append(question(f"{prefix}-{difficulty[0]}{n:03}", values, key, difficulty=difficulty, topic=("Arithmetic", "Tables")[shape == 1],
                            template=f"{prefix}-{difficulty}-{n}" if templates else None, stem=stem,
                            explanation=f"Working through the figures gives {right}.", wrong=wrong))  # fmt: skip
    return out


@lru_cache(maxsize=None)
def figure(width, height, seed=0):
    """A placeholder for an abstract reasoning figure: a grid of boxes above lettered options."""
    rng = random.Random(seed)
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    size = 294

    def box(x, y):
        draw.rectangle((x, y, x + size, y + size), outline="black", width=6)
        for _ in range(3):
            cx, cy, r = x + rng.randint(50, 240), y + rng.randint(50, 240), rng.randint(18, 40)
            shape = rng.choice((draw.ellipse, draw.rectangle))
            shape((cx - r, cy - r, cx + r, cy + r), outline="black", width=5, fill=rng.choice(("white", "gray", "black")))

    rows = 3 if height > 1000 else 1
    per_row = 3 if rows == 3 else 5
    left = (width - per_row * 324) // 2
    for r in range(rows):
        for c in range(per_row):
            box(left + c * 324, 2 + r * 324)
    from PIL import ImageFont

    font = ImageFont.load_default(48)
    step = (width - size - 6) // 4
    for c in range(5):
        box(2 + c * step, height - size - 80)
        draw.text((2 + c * step + size // 2 - 16, height - 66), "ABCDE"[c], fill="black", font=font)
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()


def figures(count, difficulty="Medium", size=None, prefix="ABS"):
    out = []
    for n in range(count):
        w, h = size or ((1740, 1440) if n % 2 else (2047, 772))
        i = f"{prefix}-{difficulty[0]}{n:03}"
        out.append(question(i, [""] * 5, "ABCDE"[n % 5], type="abstract", difficulty=difficulty, topic="Series", template=f"{prefix}{difficulty}{n}",
                            stem=[paragraph("Which lettered figure comes next?"), {"type": "image", "name": f"{i}.png"}], layout="image",
                            images={f"{i}.png": figure(w, h, f"{i}{size}")}, explanation="The shapes turn a quarter each time."))  # fmt: skip
    return out


def all_levels(make, count, **more):
    return [q for d in ("Easy", "Medium", "Hard") for q in make(count, d, **more)]


def logo(width=900, height=260):
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((10, 10, height - 10, height - 10), fill=(0, 0, 0, 255))
    from PIL import ImageFont

    draw.text((height + 20, 60), "Sample Co", fill=(0, 0, 0, 255), font=ImageFont.load_default(120))
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()
