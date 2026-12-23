"""A second solution for every template, written separately from the templates.

Each solver sees only the printed question: n is the list of numbers in the wording, in order, t is
the table (if any) and text is the wording. Where it is practical a solver counts, simulates or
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
    start, _, end = (sum(column) for column in zip(*t))
    return (end / start - 1) * 100


def table_per_unit(n, t, text):
    return sum(r for _, r in t) / sum(u for u, _ in t)


def median_list(n, t, text):
    how_many, *times = n
    assert len(times) == how_many
    while len(times) > 2:
        times.remove(max(times))
        times.remove(min(times))
    return sum(times) / 2


def table_share_points(n, t, text, names=()):
    row = names.index(re.search(r"did the (\w+) division", text)[1])
    before, after = zip(*t)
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
