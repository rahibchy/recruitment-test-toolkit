from ..drafting import Raw, template
from ..text import br, num


@template("greatest_integer", "Inequalities", "Easy", "Greatest whole number that satisfies an inequality")
def greatest_integer(rng, d):
    a, v, c = rng.randrange(2, 7), rng.randrange(3, 15), rng.randrange(1, 20)
    b = a * v + c                          # ax + c < b exactly when x < v
    d.fix(a=a, b=b, c=c)
    return Raw(
        stem=[f"If {a}x + {c} < {b}, what is the greatest possible integer value of x?"],
        answer=v - 1, kind="int", negative_ok=True,
        wrong=[
            (v, "Includes the value that makes the two sides equal."),
            ((b + c) // a, f"Adds {c} to the right-hand side instead of subtracting it."),
            (b // a, f"Ignores the {c}."),
            (v + 1, "Goes one above the boundary instead of one below it."),
            (b // (a + c), f"Combines {a}x + {c} into {a + c}x."),
            (b - c - a, f"Subtracts {a} instead of dividing by it."),
            (v - 2, f"Goes one too low, because x = {v - 1} also satisfies the inequality."),
        ],
        working=(f"Subtract {c} from both sides: {b} − {c} = {b - c}, so {a}x < {b - c}. "
                 f"Divide by {a}: {b - c} ÷ {a} = {v}, so x < {v}. The greatest integer below {v} is {v - 1}."),
    )


@template("solve_inequality", "Inequalities", "Medium", "Solving an inequality with a negative coefficient")
def solve_inequality(rng, d):
    k, v, n = rng.randrange(2, 7), rng.randrange(-6, 9), rng.randrange(-15, 20)
    m = n + k * v                          # m − kx > n exactly when x < v
    if v == 0 or m == 0:
        return None
    strict = rng.random() < 0.5
    d.fix(k=k, m=m, n=n, strict=strict)
    less, more = ("<", ">") if strict else ("≤", "≥")
    wrong = [
        (f"x {more} {num(v)}", "Does not reverse the inequality when dividing by a negative number."),
        (f"x {more} {num(-v)}", f"Divides by {k} instead of −{k}."),
        (f"x {less} {num(-v)}", f"Reverses the inequality but divides by {k} instead of −{k}."),
        (f"x {less} {num(v * k)}", f"Forgets to divide by {k}."),
    ]
    if (m + n) % k == 0 and n:
        wrong.append((f"x {less} {num((m + n) // k)}", "Makes a sign error when moving the constant."))
    first = f"Subtract {m} from both sides" if m > 0 else f"Add {-m} to both sides"
    return Raw(
        stem=[f"Which of the following describes all values of x for which {num(m)} − {k}x {more} {num(n)}?"],
        answer=f"x {less} {num(v)}", kind="text", wrong=wrong,
        working=(f"{first}: {num(n)} {'−' if m > 0 else '+'} {abs(m)} = {num(n - m)}, so −{k}x {more} {num(n - m)}. "
                 f"Divide both sides by −{k} and reverse the inequality: {br(n - m)} ÷ (−{k}) = {num(v)}, so "
                 f"x {less} {num(v)}."),
    )


@template("range_difference", "Inequalities", "Medium", "Greatest difference between two numbers with known ranges")
def range_difference(rng, d):
    a1, b1 = rng.randrange(-5, 5), rng.randrange(-8, 3)
    a2, b2 = a1 + rng.randrange(3, 9), b1 + rng.randrange(3, 9)
    d.fix(a1=a1, a2=a2, b1=b1, b2=b2)
    return Raw(
        stem=[f"If {num(a1)} ≤ a ≤ {num(a2)} and {num(b1)} ≤ b ≤ {num(b2)}, what is the greatest possible value of "
              f"a − b?"],
        answer=a2 - b1, kind="int", negative_ok=True,
        wrong=[
            (a2 - b2, "Uses the greatest values of both a and b."),
            (a1 - b1, "Uses the least values of both a and b."),
            (a2 + b2, "Adds the greatest values instead of subtracting b."),
            (a1 - b2, "Gives the least possible value of a − b."),
            ((a2 - a1) + (b2 - b1), "Adds the widths of the two ranges."),
        ],
        working=(f"a − b is greatest when a is as large as possible and b is as small as possible. "
                 f"Greatest value = {num(a2)} − {br(b1)} = {num(a2 - b1)}."),
    )


@template("product_range", "Inequalities", "Hard", "Greatest product of two numbers that may be negative")
def product_range(rng, d):
    a1, a2 = -rng.randrange(3, 9), rng.randrange(1, 6)
    b1, b2 = -rng.randrange(3, 9), rng.randrange(1, 6)
    if a1 * b1 <= a2 * b2:
        return None
    d.fix(a1=a1, a2=a2, b1=b1, b2=b2)
    return Raw(
        stem=[f"If {num(a1)} ≤ a ≤ {num(a2)} and {num(b1)} ≤ b ≤ {num(b2)}, what is the greatest possible value of "
              f"ab?"],
        answer=a1 * b1, kind="int", negative_ok=True,
        wrong=[
            (a2 * b2, "Multiplies the two greatest values and misses that two negatives can give a larger product."),
            (a1 * b2, "Pairs a negative value with a positive one."),
            (a2 * b1, "Pairs a positive value with a negative one."),
            ((a2 - a1) * (b2 - b1), "Multiplies the widths of the two ranges."),
            (a1 * b1 + a2 * b2, "Adds the two largest products instead of choosing between them."),
            (-a1 - b1, "Adds the two sizes instead of multiplying them."),
        ],
        working=(f"A positive product needs two positive or two negative numbers. The largest products of each kind "
                 f"are {a2} × {b2} = {a2 * b2} and {br(a1)} × {br(b1)} = {a1 * b1}. The greater is {a1 * b1}."),
    )
