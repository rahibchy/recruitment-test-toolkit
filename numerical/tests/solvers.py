"""A second solution for every template, written separately from the templates.

Each solver sees only the printed question: n is the list of numbers in the wording, in order, t is
the list of its tables (see Grid in reading.py) and text is the wording. Where it is practical a solver counts, simulates or
searches instead of using the formula in the template.
"""
import re
from fractions import Fraction as F
from itertools import combinations, count, permutations, product
from math import factorial, prod


def only(values):
    values = list(values)
    assert len(values) == 1, values
    return values[0]


def expression(s):
    """Turn printed algebra such as '3x² − 2x + 1' into a function of its letter(s)."""
    code = s.replace("−", "-").replace("²", "**2").replace(",", "")
    code = re.sub(r"(\d)([a-z(])", r"\1*\2", code)
    code = compile(code, "stem", "eval")
    return lambda **letters: eval(code, {"__builtins__": {}}, letters)



# ------------------------------------------------------------------ percents, profit, averages
def pct_change(n, t, text):
    old, new = n
    assert ("increase" in text) == (new > old)
    return abs(new - old) * 100 / old


def successive_change(n, t, text):
    a, b = n
    one, two = re.findall(r"(raised|reduced)", text)
    price = F(100)
    for word, p in ((one, a), (two, b)):
        price += price * p / 100 * (1 if word == "raised" else -1)
    return price - 100


def reverse_successive(n, t, text):
    a, b, paid = map(int, n)
    return only(p for p in range(1, 3000) if p * (100 + a) * (100 - b) == paid * 10_000)


def pct_points(n, t, text):
    return (n[1] / n[0] - 1) * 100


def mixed_sale_profit(n, t, text):
    amount, cost, top, bottom, gain, loss = n
    first = amount * top / bottom
    revenue = first * cost * (100 + gain) / 100 + (amount - first) * cost * (100 - loss) / 100
    return (revenue - amount * cost) / (amount * cost) * 100


def markup_discount(n, t, text):
    cost, off, profit = map(int, n)
    return only(m for m in range(1, 6000) if m * (100 - off) == cost * (100 + profit))


def break_even(n, t, text):
    fixed, cost, price = map(int, n)
    return only(u for u in range(1, 5001) if u * price == fixed + u * cost)


def average_new_value(n, t, text):
    days, old, all_days, new = map(int, n)
    assert all_days == days + 1
    return only(x for x in range(1, 9000) if (days * old + x) == new * all_days)


def weighted_average(n, t, text):
    n1, a1, n2, a2, everyone = n
    people = [a1] * int(n1) + [a2] * int(n2)
    assert len(people) == everyone
    return F(sum(people), len(people))


def weighted_average_reverse(n, t, text):
    staff, morning, evening, again, average = n
    assert staff == again
    return only(k for k in range(int(staff) + 1) if k * morning + (staff - k) * evening == average * staff)


# ------------------------------------------------------------------ ratio, number, linear
def unit_rate_scaling(n, t, text):
    total, q1, q2 = n
    return total * q2 / q1


def table_ratio(n, t, text):
    one, two = re.search(r"ratio of ([\w ]+) to ([\w ]+)\?", text).groups()

    def total(name):
        return sum(next(row for label, row in zip(t[0].names, t[0].rows) if name.startswith(label.lower())))

    return total(one) / total(two)


def ratio_chain(n, t, text):
    a, b, c, d = n
    x = 5040 * b * d                  # any amount of the shared item will do
    return (x * c / d) / (x * b / a)


def mixture_concentration(n, t, text):
    volume, c1, c2 = map(int, n)
    return only(x for x in range(1, 5000) if volume * c1 + 100 * x == c2 * (volume + x))


def count_multiples(n, t, text):
    k, a, b = map(int, n)
    return sum(i % k == 0 for i in range(a, b + 1))


def lcm_schedule(n, t, text):
    return next(day for day in count(1) if all(day % k == 0 for k in map(int, n)))


def sum_range(n, t, text):
    return sum(range(int(n[0]), int(n[1]) + 1))


def factorial_zeros(n, t, text):
    assert n[0] == n[2] and n[1] == 1
    value, zeros = factorial(int(n[0])), 0
    while value % 10 == 0:
        value //= 10
        zeros += 1
    return zeros


def linear_system(n, t, text):
    left1, right1, left2, right2 = re.fullmatch(
        r"If (.+) = (.+) and (.+) = (.+), what is the value of x \+ y\?", text).groups()
    e1, e2 = expression(left1), expression(left2)
    r1, r2 = (int(r.replace("−", "-")) for r in (right1, right2))
    x, y = only((x, y) for x in range(-15, 16) for y in range(-15, 16) if e1(x=x, y=y) == r1 and e2(x=x, y=y) == r2)
    return x + y


def two_item_revenue(n, t, text):
    p1, p2, more, revenue = n
    k = only(k for k in range(1000) if (k + more) * p1 + k * p2 == revenue)
    return 2 * k + more


def shares_equation(n, t, text):
    total, extra = n
    first = only(x for x in range(0, int(total), 100) if x + (2 * x + extra) + (2 * x + extra) / 2 == total)
    return (2 * first + extra) / 2


# ------------------------------------------------------------------ rates and interest
def first_unit_pricing(n, t, text):
    first, extra, kg = n
    return sum(first if i == 0 else extra for i in range(int(kg)))


def fixed_variable_cost(n, t, text):
    fixed, q1, t1, q2 = n
    return fixed + (t1 - fixed) / q1 * q2


def tiered_pay_orders(n, t, text):
    r1, limit, r2, pay = n
    earned = made = 0
    while earned < pay:
        earned += r1 if made < limit else r2
        made += 1
    assert earned == pay
    return made


def tiered_rate_find(n, t, text):
    r1, limit, again, sales, commission = n
    assert limit == again
    return only(F(x, 10) for x in range(1, 500) if limit * r1 / 100 + (sales - limit) * F(x, 1000) == commission)


def simple_interest_rate(n, t, text):
    loan, repaid, years = n
    return only(F(r, 10) for r in range(1, 1000) if loan + loan * F(r, 1000) * years == repaid)


def ci_minus_si(n, t, text):
    deposit, years, rate = n
    compound = deposit
    for _ in range(int(years)):
        compound += compound * rate / 100
    return compound - (deposit + deposit * rate / 100 * years)


def half_yearly_compound(n, t, text):
    amount, rate = n
    for _ in range(2):
        amount += amount * rate / 2 / 100
    return amount


# ------------------------------------------------------------------ speed and work
def meeting_time(n, t, text):
    km, v1, v2 = n
    # step through the journey in hundredths of an hour
    return only(F(i, 100) for i in range(1, 1201) if v1 * F(i, 100) == km - v2 * F(i, 100))


def avg_speed_round_trip(n, t, text):
    km, v1, v2 = n
    return 2 * km / (km / v1 + km / v2)


def speed_needed(n, t, text):
    km, target, first, v1, rest = n
    assert first + rest == km
    return only(v for v in range(1, 300) if first / v1 + rest / v == km / target)


def output_rate(n, t, text):
    made, h1, h2 = n
    return made * h2 / h1


def workers_days(n, t, text):
    w1, d1, w2 = n
    left, days = w1 * d1, 0
    while left > 0:
        left -= w2
        days += 1
    assert left == 0
    return days


def joint_work(n, t, text):
    a, b = n
    order = a * b                     # give the order as many units as makes both rates whole
    return order / (order / a + order / b)


def work_find_one(n, t, text):
    together, one = n
    return only(b for b in range(1, 300) if together * (1 / one + F(1, b)) == 1)


# ------------------------------------------------------------------ tables and probability
def table_growth(n, t, text):
    start, _, end = (sum(column) for column in zip(*t[0].rows))
    return (end / start - 1) * 100


def table_per_unit(n, t, text):
    return sum(t[0].column("Revenue")) / sum(t[0].column("Units sold"))


def median_list(n, t, text):
    how_many, *times = n
    assert len(times) == how_many
    while len(times) > 2:
        times.remove(max(times))
        times.remove(min(times))
    return sum(times) / 2


def table_share_points(n, t, text):
    row = t[0].names.index(re.search(r"did the (\w+) division", text)[1])
    before, after = zip(*t[0].rows)
    return (after[row] / sum(after) - before[row] / sum(before)) * 100


def code_count(n, t, text):
    k, digits, low, high = map(int, n)
    letters = "ABCDEFGHIJ"[:"ABCDEFGHIJ".index(re.search(r"from A to ([A-J])", text)[1]) + 1]
    assert low == 0
    total = len(letters)**k * (high + 1)**digits
    if total <= 3000:                 # list them all when that is quick
        total = len(set(product(*[letters] * k, *[range(high + 1)] * digits)))
    return total


def committee_two_groups(n, t, text):
    k1, n1, k2, n2 = map(int, n)
    return sum(1 for _ in combinations(range(n1), k1)) * sum(1 for _ in combinations(range(n2), k2))


def prob_at_least_one(n, t, text):
    a, b = n
    return a + (100 - a) * b / 100


def prob_no_replacement(n, t, text):
    size, bad = map(int, n)
    draws = list(permutations(range(size), 2))
    return F(sum(all(i < bad for i in d) for d in draws), len(draws))


def prob_at_least_one_batch(n, t, text):
    size, bad, picks = map(int, n)
    samples = list(combinations(range(size), picks))
    return F(sum(any(i < bad for i in s) for s in samples), len(samples))


# ------------------------------------------------------------------ algebra and geometry
def function_eval(n, t, text):
    body, at = re.fullmatch(r"If f\(x\) = (.+), what is the value of f\((.+)\)\?", text).groups()
    return expression(body)(x=int(at.replace("−", "-")))


def function_composition(n, t, text):
    f, g, at = re.fullmatch(r"If f\(x\) = (.+) and g\(x\) = (.+), what is the value of f\(g\((\d+)\)\)\?", text).groups()
    return expression(f)(x=expression(g)(x=int(at)))


def composition_solve(n, t, text):
    c, at, total = n
    assert "k is a positive constant" in text
    return only(k for k in range(1, 100) if k * (k * at + c) + c == total)


def quadratic_larger_root(n, t, text):
    f = expression(re.search(r"solutions of (.+) = 0", text)[1])
    roots = [x for x in range(-60, 61) if f(x=x) == 0]
    assert len(roots) == 2
    return max(roots)


def quadratic_roots_product(n, t, text):
    a, square = n[0], n[-1]
    roots = [x for x in range(-60, 61) if (x - a) ** 2 == square]
    assert len(roots) == 2
    return prod(roots)


def quadratic_max(n, t, text):
    f = expression(re.search(r"P = (.+)\. What", text)[1])
    best = max(range(0, 200), key=lambda x: f(x=x))
    assert f(x=best + F(1, 100)) < f(x=best) > f(x=best - F(1, 100))
    return f(x=best)


def greatest_integer(n, t, text):
    left, right = re.search(r"If (.+) < (\d+),", text).groups()
    f = expression(left)
    return max(x for x in range(-200, 200) if f(x=x) < int(right))


def solve_inequality(n, t, text):
    left, sign, right = re.search(r"for which (.+) ([<>≤≥]) (.+)\?", text).groups()
    f, right = expression(left), int(right.replace("−", "-"))
    holds = {">": lambda v: v > right, "≥": lambda v: v >= right}[sign]
    true = [x for x in range(-200, 201) if holds(f(x=x))]
    assert true == list(range(-200, max(true) + 1))
    edge = max(true)
    return ("≤", edge) if sign == "≥" else ("<", edge + 1)


def _ranges(n):
    a1, a2, b1, b2 = map(int, n)
    return product(range(a1, a2 + 1), range(b1, b2 + 1))


def range_difference(n, t, text):
    return max(a - b for a, b in _ranges(n))


def product_range(n, t, text):
    return max(a * b for a, b in _ranges(n))


def line_x_for_y(n, t, text):
    slope, intercept, y = n
    return only(x for x in range(-50, 50) if slope * x + intercept == y)


def circle_area_diameter(n, t, text):
    x1, y1, x2, y2 = n
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    return (x1 - cx) ** 2 + (y1 - cy) ** 2


def triangle_intercepts(n, t, text):
    left, right = re.search(r"the line (.+) = (−?\d+(?:,\d+)*) and", text).groups()
    f, right = expression(left), int(right.replace("−", "-").replace(",", ""))
    x = only(x for x in range(-300, 301) if f(x=x, y=0) == right)
    y = only(y for y in range(-300, 301) if f(x=0, y=y) == right)
    return abs(x) + abs(y) + only(h for h in range(1, 600) if h * h == x * x + y * y)


# ------------------------------------------------------------------ sets
def two_set_neither(n, t, text):
    people, a, b, both = n
    only_a, only_b = a - both, b - both
    return people - people * (only_a + only_b + both) / 100


def exactly_one(n, t, text):
    people, a, b, neither = n
    both = only(k for k in range(int(min(a, b)) + 1) if (a - k) + (b - k) + k + neither == people)
    return (a - both) + (b - both)


def three_set_exactly_two(n, t, text):
    people, a, b, c, all3, neither = n
    # each person in exactly two groups is counted twice in a + b + c
    return only(two for two in range(int(people)) if
                (a + b + c - 2 * two - 3 * all3) + two + all3 + neither == people)


# ------------------------------------------------------------------ questions answered from tables
def table_share(n, t, text):
    name, month = re.search(r"in (\w+) did ([\w ]+) account for", text).groups()[::-1]
    column = t[0].column(month)
    return column[t[0].names.index(name)] / sum(column) * 100


def steady_trend(n, t, text):
    values = [row[0] for row in t[0].rows]
    steps = {b - a for a, b in zip(values, values[1:])}
    while len(values) < n[-1]:
        values.append(values[-1] + only(steps))
    return values[-1]


def two_table_revenue(n, t, text):
    branch = re.search(r"What was the ([\w ]+) branch's", text)[1]
    price = dict(zip(t[1].names, t[1].column("Price")))
    return sum(price[item] * sold for item, sold in zip(t[0].names, t[0].column(branch)))


def greatest_growth(n, t, text):
    ratio = [b / a for a, b in t[0].rows]
    assert ratio.count(max(ratio)) == 1
    return t[0].names[ratio.index(max(ratio))]


def index_value(n, t, text):
    known, amount, asked = re.search(r"In (Year \d) the actual figure was ([\d,]+) \w+\. What was it in (Year \d)", text).groups()
    index = dict(zip(t[0].names, t[0].column("Index")))
    return only(x for x in range(1, 60_000) if x * index[known] == int(amount.replace(",", "")) * index[asked])


def index_ratio(n, t, text):
    year = re.search(r"to (Year \d)", text)[1]
    top, bottom = t[0].column(year)
    assert t[0].column("Year 1") == [100, 100]
    before, after = F(7 * 100, 3 * 100), 7 * top / (3 * bottom)     # any starting sizes will do
    return (after - before) / before * 100


def combined_rate(n, t, text):
    who = [size * rate / 100 for (size,), (rate,) in zip(t[0].rows, t[1].rows)]
    assert t[0].names == t[1].names and all(w.denominator == 1 for w in who)
    return sum(who) / sum(size for size, in t[0].rows) * 100


def total_last_year(n, t, text):
    before = [only(x for x in range(1, 2000) if x * (100 + change) == 100 * now) for now, change in t[0].rows]
    return sum(before)


def frequency_mean(n, t, text):
    scores = [int(name) for name, (count_,) in zip(t[0].names, t[0].rows) for _ in range(int(count_))]
    return F(sum(scores), len(scores))


def table_margin(n, t, text):
    spent = sum(c * k for c, _, k in t[0].rows)
    return sum((p - c) * k for c, p, k in t[0].rows) / spent * 100


def timetable_speed(n, t, text):
    a, b = re.search(r"speed from (\w+) to (\w+)\?", text).groups()
    (t1, k1), (t2, k2) = t[0].row(a), t[0].row(b)
    return (k2 - k1) / ((t2 - t1) / 60)


def shift_output(n, t, text):
    order, done, hours = n[-1], 0, 0
    while done < order:
        done += sum(made / worked for made, worked in t[0].rows)
        hours += 1
    assert done == order
    return hours


def rounded_total(n, t, text):
    return sum(min(range(0, 11_000, 100), key=lambda r: abs(r - cost)) for cost, in t[0].rows)


def two_way_table(n, t, text):
    question = text.split("chosen at random")[1]
    who, col = t[0].named_in(text.split("group. ")[1]), [i for i, c in enumerate(t[0].columns) if _column_word(c) in question]
    people = [(name, i) for name, row in zip(t[0].names, t[0].rows) for i, k in enumerate(row) for _ in range(int(k))]
    if "whole table" not in question:
        people = [p for p in people if p[0] == who]
    return F(sum(p == (who, only(col)) for p in people), len(people))


def _column_word(heading):
    return f" {heading.lower()}"


# ------------------------------------------------------------------ conversions
def _coin_rates(t):
    return {name.lower(): row[0] for name, row in zip(t[0].names, t[0].rows)}


def exchange_amount(n, t, text):
    rates = _coin_rates(t)
    coin = only(c for c in rates if c in text)
    return n[-1] / rates[coin] if "bank pay" in text else n[-1] * rates[coin]


def containers_filled(n, t, text):
    left, filled = n[0] * 1000, 0
    while left >= n[1]:
        left -= n[1]
        filled += 1
    assert left == 0
    return filled


def cross_rate(n, t, text):
    rates = _coin_rates(t)
    have, want = re.search(r"has [\d,]+ (\w+)\. How many (\w+) is", text).groups()
    return n[-1] * rates[want] / rates[have]


def fuel_per_100(n, t, text):
    km, _, litres = t[0].row(re.search(r"did ([\w ]+) use", text)[1])
    return litres / km * 100


def exchange_round_trip(n, t, text):
    amount, out, one, spent, back, again = n
    assert one == again == 1
    return (amount * out - spent) / back


def tile_boxes(n, t, text):
    length, width, side, per, price = n
    tiles = len(range(0, int(length * 100), int(side))) * len(range(0, int(width * 100), int(side)))
    return next(b for b in count(1) if b * per >= tiles) * price


# ------------------------------------------------------------------ budgets
def budget_left(n, t, text):
    return sum(plan - spent for plan, spent in t[0].rows)


def budget_variance(n, t, text):
    plan, cost = (sum(column) for column in zip(*t[0].rows))
    return (cost / plan - 1) * 100


def cheapest_quote(n, t, text):
    first, second, *_ = sorted(fee + n[0] * each for fee, each in t[0].rows)
    return second - first


def plans_equal(n, t, text):
    def cost(plan, use):
        fee, included, each = plan
        return fee + max(0, use - included) * each

    basic, plus = t[0].rows
    return only(k for k in range(int(basic[1]) + 1, 2000) if cost(basic, k) == cost(plus, k))


def target_profit(n, t, text):
    price, each, goal = n
    fixed = sum(cost for cost, in t[0].rows)
    return only(k for k in range(1, 4000) if k * price - k * each - fixed == goal)
