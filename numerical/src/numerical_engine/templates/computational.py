from fractions import Fraction as F

from ..drafting import Raw, Table, template
from ..text import is_int, join_and, num


@template("first_unit_pricing", "Computational", "Easy", "Charge with a different rate for the first unit")
def first_unit_pricing(rng, d):
    first = rng.randrange(4, 21)
    extra = rng.randrange(1, first)
    kg = rng.randrange(3, 21)
    d.fix(first=first, extra=extra, kg=kg)
    m = d.money
    total = first + extra * (kg - 1)
    return Raw(
        stem=[d.pick([
            f"A courier service charges {m(first)} for the first kilogram of a parcel and {m(extra)} for each additional "
            f"kilogram. What is the charge for a parcel weighing {kg} kg?",
            f"An airline charges {m(first)} for the first kilogram of extra baggage and {m(extra)} for each additional "
            f"kilogram. What is the charge for {kg} kg of extra baggage?",
            f"A laundry charges {m(first)} for the first kilogram of a load and {m(extra)} for each additional kilogram. "
            f"What does a load of {kg} kg cost?"])],
        answer=total, kind="money",
        wrong=[
            (extra * kg, "Charges every kilogram at the additional rate."),
            (first * kg, "Charges every kilogram at the first-kilogram rate."),
            (first + extra * kg, f"Charges the additional rate for {kg} kilograms instead of {kg - 1}."),
            (first + extra, "Adds the two rates once each."),
            (first + extra * (kg - 2), f"Charges the additional rate for {kg - 2} kilograms instead of {kg - 1}."),
            ((first + extra) * kg, "Adds the two rates and charges the sum for every kilogram."),
        ],
        working=(f"The first kilogram costs {m(first)}. The other {kg - 1} kilograms cost {kg - 1} × {m(extra)}. "
                 f"Total = {m(first)} + {kg - 1} × {m(extra)} = {m(total)}."),
    )


@template("fixed_variable_cost", "Computational", "Medium", "Cost of a larger order with a fixed setup fee")
def fixed_variable_cost(rng, d):
    fixed = rng.randrange(50, 401, 25)
    unit = rng.randrange(2, 16)
    q1 = rng.choice([40, 50, 80, 100, 150, 200])
    k = rng.choice([2, 3, 4])
    q2 = q1 * k
    t1, t2 = fixed + unit * q1, fixed + unit * q2
    d.fix(fixed=fixed, t1=t1, q1=q1, q2=q2)
    m = d.money
    firm, goods, one = d.pick([("A printing company", "posters", "poster"), ("A packaging supplier", "gift boxes", "gift box"),
                               ("A clothing workshop", "T-shirts", "T-shirt"), ("A pottery studio", "mugs", "mug")])
    return Raw(
        stem=[f"{firm} charges a fixed setup fee plus the same price for each {one}. The setup fee is {m(fixed)}, and "
              f"an order of {q1} {goods} costs {m(t1)} in total. What would an order of {q2} {goods} cost?"],
        answer=t2, kind="money",
        wrong=[
            (unit * q2, "Ignores the fixed setup fee."),
            (t1 * k, "Scales up the whole total, including the setup fee."),
            (t1 * k - fixed, "Scales up the whole total and then takes the setup fee off only once."),
            (t1 * k + fixed, "Scales up the whole total and adds the setup fee again."),
            (t1 + unit * q2, "Adds the price of the new items to the old total."),
            (t2 - t1, "Gives only the extra cost compared with the first order."),
            (fixed + unit * (q2 - q1), "Charges for only the extra items, plus the setup fee."),
        ],
        working=(f"Price per {one} = ({m(t1)} − {m(fixed)}) ÷ {q1} = {m(unit)}. "
                 f"Cost of {q2} = {m(fixed)} + {q2} × {m(unit)} = {m(t2)}."),
    )


@template("tiered_pay_orders", "Computational", "Medium", "Number of units, from pay at two rates")
def tiered_pay_orders(rng, d):
    limit = rng.choice([50, 80, 100, 120, 150, 200])
    r1 = rng.randrange(4, 11)
    r2 = r1 - rng.choice([1, 2, 3])
    if r2 < 2:
        return None
    extra = rng.randrange(20, 200)
    pay = r1 * limit + r2 * extra
    d.fix(limit=limit, r1=r1, r2=r2, pay=pay)
    m = d.money
    who, one, many, done = d.pick([("A delivery rider", "delivery", "deliveries", "made"), ("A translator", "page", "pages", "translated"),
                                   ("A bicycle mechanic", "repair", "repairs", "finished"), ("A photographer", "portrait", "portraits", "taken")])
    return Raw(
        stem=[f"{who} is paid {m(r1)} per {one} for the first {limit} {many} in a month and {m(r2)} for each {one} after "
              f"that. The pay for one month was {m(pay)}. How many {many} were {done} that month?"],
        answer=limit + extra, kind="int",
        wrong=[
            (F(pay, r1), f"Applies the first rate to every {one}."),
            (F(pay, r2), f"Applies the second rate to every {one}."),
            (extra, f"Gives only the {many} after the first {limit}."),
            (F(2 * pay, r1 + r2), "Uses the simple average of the two rates."),
            (limit + F(pay, r2), f"Pays the second rate on the whole amount and then adds the first {limit} {many}."),
            (limit + F(pay - r1 * limit, r1), f"Uses the first rate again for the later {many}."),
        ],
        working=(f"The first {limit} {many} pay {limit} × {m(r1)} = {m(limit * r1)}. "
                 f"That leaves {m(pay)} − {m(limit * r1)} = {m(pay - limit * r1)}. "
                 f"Further {many} = {num(pay - limit * r1)} ÷ {r2} = {extra}. "
                 f"Total = {limit} + {extra} = {limit + extra}."),
    )


@template("tiered_rate_find", "Computational", "Hard", "Unknown commission rate above a threshold")
def tiered_rate_find(rng, d):
    limit = rng.choice([10, 20, 25, 40, 50]) * 1000
    r1 = rng.choice([2, 3, 4, 5, 6, 8])
    x = rng.choice([1, 2, 3, 5, 6, 7, 8, 9, 10, 12, 15])
    above = rng.choice([5, 10, 15, 20, 25, 30]) * 1000
    if x == r1:
        return None
    sales = limit + above
    lower, upper = F(r1 * limit, 100), F(x * above, 100)
    commission = lower + upper
    if not is_int(commission) or not is_int(lower):
        return None
    d.fix(limit=limit, r1=r1, sales=sales, commission=commission)
    m = d.money
    who = d.pick(["A sales executive", "A furniture seller", "An art dealer", "A travel agent", "A machinery seller"])
    return Raw(
        stem=[f"{who} earns {r1}% commission on monthly sales up to {m(limit)} and x% commission on "
              f"sales above {m(limit)}. In a month with sales of {m(sales)}, the commission came to "
              f"{m(commission)}. What is the value of x?"],
        answer=x, kind="num",
        wrong=[
            (commission / sales * 100, "Treats the commission as one flat rate on all sales."),
            (upper / sales * 100, "Divides the commission on the upper part by total sales instead of the sales above the threshold."),
            (commission / above * 100, f"Forgets to take away the commission on the first {m(limit)}."),
            (2 * commission / sales * 100 - r1, "Treats the overall rate as the simple average of the two rates."),
            (x + r1, "Adds the first rate to the second."),
            (commission / limit * 100, "Divides the whole commission by the threshold."),
        ],
        working=(f"Commission on the first {m(limit)} = {num(limit)} × {r1} ÷ 100 = {m(lower)}. "
                 f"Commission on the rest = {m(commission)} − {m(lower)} = {m(upper)}. "
                 f"Sales above the threshold = {m(sales)} − {m(limit)} = {m(above)}. "
                 f"So x = {num(upper)} ÷ {num(above)} × 100 = {x}."),
    )


@template("rounded_total", "Computational", "Easy", "Estimated total when each figure is rounded first")
def rounded_total(rng, d):
    values = [rng.randrange(310, 9900) for _ in range(5)]
    rounded = [(v + 50) // 100 * 100 for v in values]
    exact, answer = sum(values), sum(rounded)
    if any(v % 100 in (0, 50) for v in values) or (exact + 50) // 100 * 100 == answer:
        return None
    d.fix(values=values)
    m = d.money
    names, what = d.pick([(("Paper", "Postage", "Cleaning", "Repairs", "Travel"), "an office's yearly costs"),
                          (("Seeds", "Feed", "Fuel", "Vet fees", "Fencing"), "a farm's yearly costs"),
                          (("Paint", "Timber", "Tools", "Skip hire", "Labour"), "the costs of a building repair"),
                          (("Lighting", "Sound", "Costumes", "Printing", "Hall hire"), "the costs of a school play")])
    return Raw(
        stem=[f"The table shows {what}.",
              Table([["Item", f"Cost ({m.label})"]] + [[n, num(v)] for n, v in zip(names, values)]),
              "A manager rounds each cost to the nearest hundred and then adds the rounded costs. What total does the "
              "manager get?"],
        answer=answer, kind="money",
        wrong=[
            ((exact + 50) // 100 * 100, "Adds the exact costs first and rounds only the total."),
            (sum(v // 100 * 100 for v in values), "Rounds every cost down."),
            (sum(-(-v // 100) * 100 for v in values), "Rounds every cost up."),
            (sum((v + 500) // 1000 * 1000 for v in values), "Rounds each cost to the nearest thousand."),
            (answer - rounded[4], f"Leaves out the last item, {names[4].lower()}."),
            (answer - 100, "Rounds one of the costs down when it should go up."),
            (answer + 100, "Rounds one of the costs up when it should go down."),
        ],
        working=(f"The rounded costs are {join_and(map(num, rounded))}. "
                 f"Total = {' + '.join(map(num, rounded))} = {m(answer)}."),
    )
