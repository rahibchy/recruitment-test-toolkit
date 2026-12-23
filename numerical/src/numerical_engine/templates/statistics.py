from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, Table, template
from ..text import is_int, num

TOPIC = "Statistics and data interpretation"


def split(rng, total, parts, low):
    """Split a whole number into random parts of at least `low`, or None if it is too small."""
    spare = total - parts * low
    if spare < 0:
        return None
    cuts = sorted(rng.randrange(spare + 1) for _ in range(parts - 1))
    return [end - start + low for start, end in zip([0, *cuts], [*cuts, spare])]


@template("table_growth", TOPIC, "Easy", "Growth of a total, read from a table")
def table_growth(rng, d):
    t0 = rng.choice([75, 80, 100, 120, 125, 150, 160, 175, 200, 225, 240, 250])
    growth = F(rng.choice([8, 12, 14, 16, 18, 22, 24, 25, 26, 28, 32, 35, 36, 44]))
    t2 = t0 * (1 + growth / 100)
    if not is_int(t2):
        return None
    t2 = int(t2)
    first = split(rng, t0, 3, 12)
    # each division grows at roughly the overall rate
    last = [round(F(v * t2, t0)) + rng.randrange(-4, 5) for v in first]
    last[last.index(max(last))] += t2 - sum(last)
    middle = [(a + b) // 2 + rng.randrange(-3, 4) for a, b in zip(first, last)]
    if min(last + middle) < 5:
        return None
    d.fix(first=first, middle=middle, last=last)
    names, months = d.pick(C.DIVISIONS), d.pick(C.MONTHS)
    each = [F(b - a, a) * 100 for a, b in zip(first, last)]
    top = first.index(max(first))
    wrong = [
        (F(t2 - t0, t2) * 100, "Divides the change by the final total instead of the starting total."),
        (sum(each) / 3, "Averages the three growth rates without weighting them."),
        (F(sum(middle) - t0, t0) * 100, f"Uses {months[1]} instead of {months[2]}."),
        (t2 - t0, "Gives the change in revenue in thousands, not the percent change."),
    ]
    if first.count(max(first)) == 1:
        wrong.append((each[top], f"Gives the growth of {names[top]}, the largest division, only."))
    wrong += [(sum(each), "Adds the three growth rates."), (growth / 2, "Gives the average growth per month instead of the whole growth."),
              (F(2 * (t2 - t0), t0 + t2) * 100, "Divides the change by the average of the two totals.")]
    return Raw(
        stem=["The table shows a company's monthly revenue from its three divisions.",
              Table([[f"Revenue ({d.money.label} thousand)", *months]]
                    + [[n, str(a), str(b), str(c)] for n, a, b, c in zip(names, first, middle, last)]),
              f"By what percent did total revenue grow from {months[0]} to {months[2]}?"],
        answer=growth, kind="pct", wrong=wrong,
        working=(f"{months[0]} total = {' + '.join(map(str, first))} = {t0}. "
                 f"{months[2]} total = {' + '.join(map(str, last))} = {t2}. "
                 f"Growth = ({t2} − {t0}) ÷ {t0} × 100 = {num(growth)}%."),
    )


@template("table_per_unit", TOPIC, "Medium", "Average revenue per unit, read from a table")
def table_per_unit(rng, d):
    units = rng.sample([100, 150, 200, 250, 300, 400, 500], 3)
    prices = rng.sample([8, 10, 12, 14, 15, 16, 18, 20, 24, 25, 30, 32], 3)
    revenue = [u * p for u, p in zip(units, prices)]
    avg = F(sum(revenue), sum(units))
    if not is_int(avg):
        return None
    d.fix(units=units, revenue=revenue)
    m = d.money
    names, chain = d.pick(C.BRANCHES), d.pick(["a bakery", "a bookshop", "a flower shop", "a toy shop"])
    return Raw(
        stem=[f"The table shows the units sold and the revenue of three branches of {chain} in one month.",
              Table([["Branch", "Units sold", f"Revenue ({m.label})"]]
                    + [[n, num(u), num(r)] for n, u, r in zip(names, units, revenue)]),
              "What was the average revenue per unit across all three branches?"],
        answer=avg, kind="money",
        wrong=[
            (F(sum(prices), 3), "Averages the three branches' revenue per unit without weighting by units."),
            (F(sum(revenue), 3), "Gives the average revenue per branch."),
            (prices[units.index(max(units))], "Uses only the branch that sold the most units."),
            (F(max(revenue), max(units)), "Divides the largest revenue by the largest number of units."),
            (max(prices), "Gives the highest revenue per unit of any branch."),
            (min(prices), "Gives the lowest revenue per unit of any branch."),
        ],
        working=(f"Total revenue = {' + '.join(map(num, revenue))} = {num(sum(revenue))}. "
                 f"Total units = {' + '.join(map(num, units))} = {num(sum(units))}. "
                 f"Average per unit = {num(sum(revenue))} ÷ {num(sum(units))} = {m(avg)}."),
    )


@template("median_list", TOPIC, "Medium", "Median of an unsorted list")
def median_list(rng, d):
    n = rng.choice([6, 8])
    values = rng.sample(range(12, 60), n)
    ordered = sorted(values)
    low, high = ordered[n // 2 - 1], ordered[n // 2]
    median = F(low + high, 2)
    unsorted = F(values[n // 2 - 1] + values[n // 2], 2)
    if not is_int(median) or unsorted == median or F(sum(values), n) == median:
        return None
    d.fix(values=values)
    listed = ', '.join(map(str, values))
    return Raw(
        stem=[d.pick([
            f"A support team recorded the time, in minutes, taken to resolve {n} customer complaints: {listed}. What is the "
            f"median resolution time?",
            f"A clinic noted how long, in minutes, {n} patients waited: {listed}. What is the median waiting time?",
            f"A running club timed {n} members over the same route, in minutes: {listed}. What is the median time?",
            f"The lengths of {n} short films at a festival, in minutes, are {listed}. What is the median length?"])],
        answer=median, kind="num", unit="minutes",
        wrong=[
            (F(sum(values), n), "Gives the mean instead of the median."),
            (unsorted, "Takes the two middle values without sorting the list first."),
            (low, "Takes only the lower of the two middle values."),
            (high, "Takes only the higher of the two middle values."),
            (ordered[-1] - ordered[0], "Gives the range instead of the median."),
        ],
        working=(f"In order, the values are {', '.join(map(str, ordered))}. The two middle values are {low} and {high}. "
                 f"Median = ({low} + {high}) ÷ 2 = {num(median)} minutes."),
    )


@template("table_share_points", TOPIC, "Hard", "Change in a share of the total, in percentage points")
def table_share_points(rng, d):
    t1 = rng.choice([100, 200, 250, 400, 500])
    t2 = int(t1 * rng.choice([F(21, 20), F(11, 10), F(6, 5), F(5, 4), F(3, 2)]))
    s1 = rng.choice([20, 25, 30, 35, 40])
    s2 = s1 + rng.choice([4, 5, 6, 8, 10, 12, 15, 18, 20, 24])
    x1, x2 = F(t1 * s1, 100), F(t2 * s2, 100)
    if not is_int(x1) or not is_int(x2):
        return None
    x1, x2 = int(x1), int(x2)
    column1, column2 = split(rng, t1 - x1, 2, 10), split(rng, t2 - x2, 2, 10)
    row = rng.randrange(3)
    column1.insert(row, x1)
    column2.insert(row, x2)
    d.fix(column1=column1, column2=column2, row=row)
    names, months = d.pick(C.DIVISIONS), d.pick(C.MONTHS)
    name = names[row]
    return Raw(
        stem=["The table shows a company's revenue from its three divisions in two months.",
              Table([[f"Revenue ({d.money.label} thousand)", months[0], months[2]]]
                    + [[n, str(a), str(b)] for n, a, b in zip(names, column1, column2)]),
              f"By how many percentage points did the {name} division's share of total revenue increase from "
              f"{months[0]} to {months[2]}?"],
        answer=s2 - s1, kind="num",
        wrong=[
            (F(s2 - s1, s1) * 100, "Gives the percent change in the share instead of the change in percentage points."),
            (F(x2 - x1, x1) * 100, f"Gives the percent growth of {name}'s revenue."),
            (F(x2 - x1, t1) * 100, f"Divides the rise in {name}'s revenue by the first month's total."),
            (s1, f"Gives {name}'s share in {months[0]} only."),
            (s2, f"Gives {name}'s share in {months[2]} only."),
            (F(t2 - t1, t1) * 100, "Gives the growth of total revenue."),
            (x2 - x1, f"Gives the rise in {name}'s revenue in thousands."),
            (F(s2 - s1, 2), "Halves the change, as if it were an average for the two months."),
        ],
        working=(f"{months[0]} share = {x1} ÷ ({' + '.join(map(str, column1))}) × 100 = {s1}%. "
                 f"{months[2]} share = {x2} ÷ ({' + '.join(map(str, column2))}) × 100 = {s2}%. "
                 f"Increase = {s2} − {s1} = {s2 - s1} percentage points."),
    )
