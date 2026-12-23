from fractions import Fraction as F
from math import gcd

from ..drafting import Raw, Table, template
from ..text import is_int, num


@template("unit_rate_scaling", "Ratio and proportion", "Easy", "Cost of a different quantity at the same unit price")
def unit_rate_scaling(rng, d):
    q1, q2 = rng.choice([4, 5, 6, 8, 12, 15]), rng.choice([7, 9, 10, 14, 18, 20, 25])
    price = rng.choice([5, 6, 7, 8, 9, 11, 12, 14, 15, 18, 24])
    total = q1 * price
    d.fix(q1=q1, total=total, q2=q2)
    m = d.money
    goods, one = d.pick([("reams of paper", "ream"), ("boxes of pens", "box"), ("packs of labels", "pack"),
                         ("boxes of folders", "box")])
    return Raw(
        stem=[f"An office pays {m(total)} for {q1} {goods}. At the same price per {one}, how much would {q2} "
              f"{goods} cost?"],
        answer=q2 * price, kind="money",
        wrong=[
            (price, f"Stops at the price of one {one}."),
            (F(total * q1, q2), "Uses the ratio of the quantities the wrong way round."),
            (total + (q2 - q1), "Adds the difference in quantity to the cost instead of using the unit price."),
            (total * q2, "Multiplies the total cost by the new quantity."),
            ((q2 - q1) * price, "Gives the cost of only the extra quantity."),
            ((q1 + q2) * price, "Adds the cost of the first quantity to the cost of the second."),
        ],
        working=(f"Price per {one} = {m(total)} ÷ {q1} = {m(price)}. "
                 f"Cost of {q2} = {q2} × {m(price)} = {m(q2 * price)}."),
    )


@template("ratio_chain", "Ratio and proportion", "Medium", "Joining two ratios that share a term")
def ratio_chain(rng, d):
    a, b = rng.randrange(1, 10), rng.randrange(2, 11)
    c, e = rng.randrange(1, 10), rng.randrange(2, 11)
    if a == b or c == e or gcd(a, b) != 1 or gcd(c, e) != 1:
        return None
    d.fix(a=a, b=b, c=c, e=e)
    x, y, z = d.pick([("shirts", "trousers", "jackets"), ("laptops", "tablets", "monitors"),
                      ("chairs", "tables", "cabinets"), ("printers", "scanners", "projectors")])
    top, bottom = c * a, e * b
    g = gcd(top, bottom)
    answer = (top // g, bottom // g)
    reduced = f" = {answer[0]} : {answer[1]}" if g > 1 else ""
    return Raw(
        stem=[f"In a warehouse, the ratio of {x} to {y} is {a} : {b}, and the ratio of {z} to {x} is {c} : {e}. "
              f"What is the ratio of {z} to {y}?"],
        answer=answer, kind="ratio",
        wrong=[
            ((bottom, top), "Gives the ratio the wrong way round."),
            ((c, b), "Joins the two ratios without matching the shared term."),
            ((c * b, e * a), "Divides one ratio by the other instead of multiplying them."),
            ((c + a, e + b), "Adds the terms of the two ratios instead of multiplying."),
            ((a * e, b * c), "Turns the second ratio upside down before joining."),
        ],
        working=(f"Multiply the ratio of {z} to {x} by the ratio of {x} to {y}. "
                 f"Ratio of {z} to {y} = ({c} × {a}) : ({e} × {b}) = {top} : {bottom}{reduced}."),
    )


@template("mixture_concentration", "Ratio and proportion", "Hard", "Pure concentrate needed to strengthen a solution")
def mixture_concentration(rng, d):
    volume = rng.randrange(20, 501, 10)
    c1 = rng.randrange(5, 61, 5)
    c2 = c1 + rng.randrange(5, 41, 5)
    if c2 >= 90:
        return None
    x = F(volume * (c2 - c1), 100 - c2)
    if not is_int(x):
        return None
    d.fix(volume=volume, c1=c1, c2=c2)
    start = F(volume * c1, 100)
    share = num(F(c2, 100))
    owner = d.pick(["A cleaning company", "A laundry", "A hotel", "A car wash"])
    return Raw(
        stem=[f"{owner} has {volume} litres of a cleaning solution that is {c1}% concentrate. How many litres of "
              f"pure concentrate must be added to make a solution that is {c2}% concentrate?"],
        answer=x, kind="num", unit="litres",
        wrong=[
            (F(volume * (c2 - c1), 100), "Forgets that adding concentrate also increases the total volume."),
            (F(volume * (c2 - c1), c2), f"Divides by {c2} (the target percentage) instead of {100 - c2}."),
            (F(volume * (c2 - c1), 100 - c1), f"Divides by {100 - c1} (from the starting percentage) instead of {100 - c2}."),
            (volume * (F(c2, c1) - 1), "Scales the whole volume by the ratio of the two percentages."),
            (F(volume * c2, 100), "Gives the concentrate needed for the starting volume and ignores what is already there."),
        ],
        working=(f"Concentrate at the start = {volume} × {c1} ÷ 100 = {num(start)} litres. Adding x litres must give "
                 f"{num(start)} + x = {share} × ({volume} + x). "
                 f"So x = ({share} × {volume} − {num(start)}) ÷ (1 − {share}) = {num(x)} litres."),
    )


@template("table_ratio", "Ratio and proportion", "Medium", "Ratio of two row totals in a table")
def table_ratio(rng, d):
    a, b = rng.randrange(2, 12), rng.randrange(2, 12)
    k = rng.randrange(8, 40)
    if a == b or gcd(a, b) > 1:
        return None
    rows = []
    for total in (a * k, b * k, rng.randrange(60, 300)):
        cut = sorted(rng.sample(range(5, max(total - 4, 8)), 2))
        rows.append([cut[0], cut[1] - cut[0], total - cut[1]])
    if min(map(min, rows)) < 4 or sum(rows[2]) in (a * k, b * k):
        return None
    d.fix(rows=rows)
    names, columns, what = d.pick([
        (("Nurses", "Doctors", "Porters"), ("Morning", "Evening", "Night"), "staff on each shift at a hospital"),
        (("Oak", "Maple", "Pine"), ("Park", "Riverbank", "School"), "trees planted in three places"),
        (("Vans", "Cars", "Trucks"), ("Monday", "Tuesday", "Wednesday"), "vehicles checked at a garage"),
        (("Apples", "Pears", "Plums"), ("Stall 1", "Stall 2", "Stall 3"), "crates of fruit sold at a market")])
    x, y = rows[0], rows[1]
    one, two = names[0].lower(), names[1].lower()
    if not columns[0].startswith("Stall") and names[0] in ("Oak",):
        one, two = "oak trees", "maple trees"
    return Raw(
        stem=[f"The table shows the number of {what}.",
              Table([["", *columns]] + [[n, *map(str, r)] for n, r in zip(names, rows)]),
              f"Over the three columns together, what is the ratio of {one} to {two}?"],
        answer=(a, b), kind="ratio",
        wrong=[
            ((b, a), "Gives the ratio the wrong way round."),
            ((x[0], y[0]), f"Uses only the first column, {columns[0]}."),
            ((x[2], y[2]), f"Uses only the last column, {columns[2]}."),
            ((sum(x), sum(rows[2])), f"Compares with {names[2].lower()} instead of {two}."),
            ((a, a + b), f"Compares {one} with the total of the two groups."),
            ((x[0] + x[1], y[0] + y[1]), "Adds only the first two columns."),
            ((x[1], y[1]), f"Uses only the middle column, {columns[1]}."),
        ],
        working=(f"{names[0]}: {' + '.join(map(str, x))} = {sum(x)}. {names[1]}: {' + '.join(map(str, y))} = {sum(y)}. "
                 f"Divide both by {k}. Ratio = {sum(x)} : {sum(y)} = {a} : {b}."),
    )
