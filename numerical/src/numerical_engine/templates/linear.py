from fractions import Fraction as F

from ..drafting import Raw, template
from ..text import coef, num, plus


@template("linear_system", "Linear equations", "Easy", "Two equations in two unknowns")
def linear_system(rng, d):
    x, y = rng.randrange(2, 12), rng.randrange(2, 10)
    a, b = rng.choice([(2, 1), (3, 2), (1, 2), (2, 3), (3, 1), (1, 3)])
    p, q = rng.choice([(1, 1), (3, 1), (1, 2), (2, 1)])          # the second equation is px − qy
    if x == y:
        return None
    c, f = a * x + b * y, p * x - q * y
    d.fix(a=a, b=b, c=c, p=p, q=q, f=f)
    k, r = q * a + b * p, q * c + b * f

    def times(n, which):
        return f"the {which} equation" if n == 1 else f"{n} times the {which} equation"

    first = f"{c} − {x}" if a == 1 else f"{c} − {a} × {x}"
    first = first if b == 1 else f"({first}) ÷ {b}"
    return Raw(
        stem=[f"If {coef(a, 'x')}{plus(b, 'y')} = {c} and {coef(p, 'x')}{plus(-q, 'y')} = {num(f)}, what is the "
              f"value of x + y?"],
        answer=x + y, kind="int", negative_ok=True,
        wrong=[
            (x, "Gives the value of x instead of x + y."),
            (y, "Gives the value of y instead of x + y."),
            (x - y, "Gives x − y instead of x + y."),
            (x * y, "Multiplies x and y instead of adding them."),
            (c, "Takes the right-hand side of the first equation as x + y."),
            (c + f, "Adds the right-hand sides of the two equations and takes the result as x + y."),
        ],
        working=(f"Adding {times(q, 'first')} to {times(b, 'second')} removes y: {k}x = {num(r)}, so "
                 f"x = {num(r)} ÷ {k} = {x}. From the first equation, y = {first} = {y}. "
                 f"So x + y = {x} + {y} = {x + y}."),
    )


@template("two_item_revenue", "Linear equations", "Medium", "Quantities sold, from the revenue and a difference")
def two_item_revenue(rng, d):
    p1, p2 = rng.randrange(8, 21), rng.randrange(2, 8)
    more = rng.choice([2, 3, 4, 5, 6, 8, 10])
    n = rng.randrange(8, 60)
    revenue = (n + more) * p1 + n * p2
    d.fix(p1=p1, p2=p2, more=more, revenue=revenue)
    m = d.money
    shop = d.pick(["A bookshop", "A stationery shop", "A campus shop"])
    return Raw(
        stem=[f"{shop} sells diaries for {m(p1)} each and notebooks for {m(p2)} each. Last week it sold {more} more "
              f"diaries than notebooks, and its revenue from the two items was {m(revenue)}. How many diaries and "
              f"notebooks did it sell in total?"],
        answer=2 * n + more, kind="int",
        wrong=[
            (n, "Stops at the number of notebooks."),
            (n + more, "Stops at the number of diaries."),
            (2 * n, "Doubles the number of notebooks and forgets the extra diaries."),
            (2 * n + 2 * more, "Adds the difference twice."),
            (F(2 * revenue, p1 + p2), "Divides the revenue by the simple average of the two prices."),
            (F(revenue, p2), "Divides the whole revenue by the price of a notebook."),
            (F(revenue, p1), "Divides the whole revenue by the price of a diary."),
        ],
        working=(f"With n notebooks and n + {more} diaries, {p1}(n + {more}) + {p2}n = {num(revenue)}. "
                 f"So n = ({num(revenue)} − {p1} × {more}) ÷ ({p1} + {p2}) = {n}. "
                 f"Total = {n} + {n + more} = {2 * n + more}."),
    )


@template("shares_equation", "Linear equations", "Hard", "One share of a sum divided by linked rules")
def shares_equation(rng, d):
    x = rng.randrange(1000, 12001, 100)
    extra = rng.randrange(200, 4001, 200)
    second = 2 * x + extra
    third = second // 2
    total = x + second + third
    d.fix(total=total, extra=extra)
    m = d.money
    t1, t2, t3 = d.pick([("Sales", "Operations", "Support"), ("Design", "Engineering", "Marketing"),
                         ("Finance", "Logistics", "Research")])
    return Raw(
        stem=[f"A company divides a bonus pool of {m(total)} among three teams. {t2} receives {m(extra)} more than "
              f"twice what {t1} receives, and {t3} receives half of what {t2} receives. How much does {t3} "
              f"receive?"],
        answer=third, kind="money",
        wrong=[
            (x, f"Gives the amount that {t1} receives."),
            (second, f"Gives the amount that {t2} receives."),
            (F(total, 3), "Splits the pool equally."),
            (F(total, 2), "Takes half of the whole pool."),
            (F(total, 4), f"Ignores the extra {m(extra)} when setting up the equation."),
            (x + extra, f"Forgets to halve the extra {m(extra)}."),
        ],
        working=(f"If {t1} receives x, then {t2} receives 2x + {num(extra)} and {t3} receives x + {num(extra // 2)}. "
                 f"The shares add up to 4x + {num(extra + extra // 2)}, so x = ({num(total)} − "
                 f"{num(extra + extra // 2)}) ÷ 4 = {num(x)}. {t3} receives {m(x)} + {m(extra // 2)} = {m(third)}."),
    )
