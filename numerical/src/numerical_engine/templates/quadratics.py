from fractions import Fraction as F

from ..drafting import Raw, template
from ..text import br, coef, is_int, num, plus

TOPIC = "Quadratics and polynomials"


@template("quadratic_larger_root", TOPIC, "Easy", "Larger solution of a quadratic equation")
def quadratic_larger_root(rng, d):
    r1 = rng.randrange(-12, 13)
    r2 = r1 + rng.randrange(1, 15)
    s, p = r1 + r2, r1 * r2
    if s == 0 or p == 0:
        return None
    d.fix(s=s, p=p)
    return Raw(
        stem=[f"What is the larger of the two solutions of x²{plus(-s, 'x')}{plus(p)} = 0?"],
        answer=r2, kind="int", negative_ok=True,
        wrong=[
            (r1, "Gives the smaller solution."),
            (s, "Gives the sum of the solutions."),
            (p, "Gives the product of the solutions."),
            (-r2, "Reads the solution from its factor with the wrong sign."),
            (-r1, "Takes the smaller solution and gets its sign wrong."),
        ],
        working=(f"The equation factorises as (x{plus(-r1)})(x{plus(-r2)}) = 0, because {br(r1)} + {br(r2)} = {num(s)} "
                 f"and {br(r1)} × {br(r2)} = {num(p)}. The solutions are {num(r1)} and {num(r2)}. The larger is "
                 f"{num(r2)}."),
    )


@template("quadratic_roots_product", TOPIC, "Medium", "Product of the solutions of a squared bracket")
def quadratic_roots_product(rng, d):
    a, b = rng.randrange(2, 21), rng.randrange(1, 16)
    if a == b:
        return None
    d.fix(a=a, b=b)
    return Raw(
        stem=[f"If (x − {a})² = {b * b}, what is the product of all possible values of x?"],
        answer=a * a - b * b, kind="int", negative_ok=True,
        wrong=[
            (a + b, "Finds only one value of x, from the positive square root."),
            (a - b, "Finds only one value of x, from the negative square root."),
            (2 * a, "Gives the sum of the values instead of the product."),
            (a * a + b * b, f"Makes a sign error when multiplying ({a} + {b}) by ({a} − {b})."),
            ((a + b) ** 2, "Squares one value instead of multiplying the two."),
            (b * b, "Gives the right-hand side of the equation."),
            (a * a, f"Squares {a} and forgets to subtract {b * b}."),
        ],
        working=(f"Either x − {a} = {b} or x − {a} = −{b}, so x is {a + b} or {num(a - b)}. "
                 f"Product = {a + b} × {br(a - b)} = {num(a * a - b * b)}."),
    )


@template("quadratic_max", TOPIC, "Hard", "Greatest value of a quadratic profit model")
def quadratic_max(rng, d):
    a = rng.choice([1, 2, 3, 4, 5])
    h = rng.randrange(6, 31)               # the best price
    b = 2 * a * h
    c = rng.randrange(20, 401, 10)
    best = a * h * h - c
    if best < 50:
        return None
    d.fix(a=a, b=b, c=c)
    m = d.money
    who = d.pick(["a company sells a product", "a museum sells its tickets", "a boat club rents out kayaks",
                  "a cafe sells its set lunch"])
    half = F(3, 4) * a * h * h - c         # the profit at half the best price
    wrong = [
        (h, "Gives the price that produces the greatest profit, not the profit itself."),
        (a * h * h + c, f"Adds {c} instead of subtracting it."),
        (a * h * h, f"Leaves out the {c}."),
        (b * h - c, "Forgets the squared term."),
        (best - c, f"Subtracts the {c} twice."),
    ]
    if half > 0:
        wrong.append((half, f"Uses x = {b} ÷ (4 × {a}) instead of x = {b} ÷ (2 × {a})."))
    return Raw(
        stem=[f"When {who} at a price of {m('x')}, its weekly profit is {m('P')}, where P = {coef(-a, 'x²')} + {b}x − {c}. What "
              f"is the greatest weekly profit it can make?"],
        answer=best, kind="money", wrong=wrong,
        working=(f"The profit is greatest when x = {b} ÷ (2 × {a}) = {h}. "
                 f"Profit = −{a} × {h}² + {b} × {h} − {c} = {m(best)}."),
    )
