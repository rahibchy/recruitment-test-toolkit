from fractions import Fraction as F
from math import isqrt

from ..drafting import Raw, template
from ..text import br, coef, num, plus


@template("function_eval", "Functions", "Easy", "Value of a quadratic function at a negative number")
def function_eval(rng, d):
    a, b, m = rng.randrange(2, 8), rng.randrange(1, 12), rng.randrange(2, 7)
    d.fix(a=a, b=b, m=m)
    return Raw(
        stem=[f"If f(x) = x² − {a}x + {b}, what is the value of f(−{m})?"],
        answer=m * m + a * m + b, kind="int", negative_ok=True,
        wrong=[
            (-m * m + a * m + b, f"Takes the square of −{m} as negative."),
            (m * m - a * m + b, "Loses the minus sign of x in the middle term."),
            (m * m + a * m, "Forgets the constant term."),
            (-m * m - a * m + b, "Makes sign errors in both the squared term and the middle term."),
            (m * m + a * m - b, "Subtracts the constant term instead of adding it."),
            (a * (m * m + m) + b, f"Multiplies the squared term by {a} as well."),
            (m * m + a * (m + b), f"Multiplies the constant term by {a} as well."),
            (2 * m + a * m + b, f"Doubles {m} instead of squaring it."),
        ],
        working=f"f(−{m}) = (−{m})² − {a} × (−{m}) + {b} = {m * m} + {a * m} + {b} = {m * m + a * m + b}.",
    )


@template("function_composition", "Functions", "Medium", "Value of one function inside another")
def function_composition(rng, d):
    a, b = rng.randrange(2, 6), rng.choice([-5, -3, -2, -1, 1, 2, 3, 4])
    c, e = rng.randrange(1, 4), rng.choice([-4, -2, -1, 1, 3, 5])
    k = rng.randrange(1, 5)

    def f(x):
        return a * x + b

    def g(x):
        return c * x * x + e

    answer = f(g(k))
    if answer == g(f(k)):
        return None
    d.fix(a=a, b=b, c=c, e=e, k=k)
    square = f"{k}²" if c == 1 else f"{c} × {k}²"
    return Raw(
        stem=[f"If f(x) = {coef(a, 'x')}{plus(b)} and g(x) = {coef(c, 'x²')}{plus(e)}, what is the value of "
              f"f(g({k}))?"],
        answer=answer, kind="int", negative_ok=True,
        wrong=[
            (g(f(k)), f"Applies the functions in the wrong order, giving g(f({k}))."),
            (f(k) * g(k), f"Multiplies f({k}) by g({k})."),
            (f(k) + g(k), f"Adds f({k}) and g({k})."),
            (a * g(k), "Forgets the constant term of f."),
            (f(c * k + e), f"Forgets to square {k} in g."),
        ],
        working=f"g({k}) = {square}{plus(e)} = {num(g(k))}. f({num(g(k))}) = {a} × {br(g(k))}{plus(b)} = {num(answer)}.",
    )


@template("composition_solve", "Functions", "Hard", "Unknown coefficient, from a function applied twice")
def composition_solve(rng, d):
    k, c, m = rng.randrange(2, 13), rng.randrange(1, 16), rng.randrange(1, 6)
    total = m * k * k + c * k + c          # f(f(m)) when f(x) = kx + c
    d.fix(c=c, m=m, total=total)
    wrong = [
        (F(total - c, m), f"Treats f(f({m})) as f({m})."),
        (F(total - 2 * c, m), "Takes away the constant twice and then solves as if f were applied once."),
        (k + c, "Adds the constant to the value of k."),
        (k * k, "Gives k² instead of k."),
    ]
    root = F(total, m)
    if root.denominator == 1 and isqrt(int(root)) ** 2 == root:
        wrong.append((isqrt(int(root)), "Ignores the constants when solving."))
    other = F(-c, m) - k                   # the other root of mk² + ck + c = total
    if other.denominator == 1:
        wrong.append((other, "Gives the negative solution, although k is positive."))
    return Raw(
        stem=[f"The function f is defined by f(x) = kx + {c}, where k is a positive constant. If f(f({m})) = "
              f"{num(total)}, what is the value of k?"],
        answer=k, kind="int", negative_ok=True, wrong=wrong,
        working=(f"f({m}) = {coef(m, 'k')} + {c}, so f(f({m})) = k({coef(m, 'k')} + {c}) + {c} = "
                 f"{coef(m, 'k²')} + {coef(c, 'k')} + {c}. Setting this equal to {num(total)} gives "
                 f"{coef(m, 'k²')} + {coef(c, 'k')} − {num(total - c)} = 0, and its only positive solution is k = {k}. "
                 f"Check: {m} × {k}² + {c} × {k} + {c} = {num(total)}."),
    )
