"""Budgets, quotes and running costs, mostly read from tables."""
from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, template
from ..text import decimals_ok, is_int, num
from .tables import grid

TOPIC = "Budgets and costs"


def _budget(d):
    """What the money is for, and the four headings it is split into."""
    return d.pick(C.BUDGETS)


@template("budget_left", TOPIC, "Easy", "What is left of a budget with four headings")
def budget_left(rng, d):
    plan = [rng.randrange(400, 4000, 50) for _ in range(4)]
    spent = [p - rng.randrange(-300, 900, 10) for p in plan]
    left = sum(plan) - sum(spent)
    over = [s - p for s, p in zip(spent, plan) if s > p]
    if min(spent) < 100 or left < 100 or len(over) != 1:
        return None
    d.fix(plan=plan, spent=spent)
    m, (event, heads) = d.money, _budget(d)
    row = next(i for i in range(4) if spent[i] > plan[i])
    unders = left + over[0]
    return Raw(
        stem=[f"The table shows the budget for {event} and what has been spent so far.",
              grid("Heading", [f"Budget ({m.label})", f"Spent ({m.label})"], heads, zip(plan, spent)),
              "How much of the total budget is left?"],
        answer=left, kind="money",
        wrong=[
            (unders, f"Leaves out {heads[row].lower()}, where more was spent than planned."),
            (unders + over[0], f"Adds the overspending on {heads[row].lower()} instead of taking it away."),
            (sum(spent), "Gives the amount spent instead of the amount left."),
            (F(left, 4), "Gives the average left per heading."),
            (max(p - s for p, s in zip(plan, spent)), "Gives the amount left under one heading only."),
            (plan[0] - spent[0], f"Gives the amount left for {heads[0].lower()} only."),
            (left - over[0], f"Takes away the overspending on {heads[row].lower()} twice."),
            (sum(plan[:3]) - sum(spent[:3]), f"Leaves out the last heading, {heads[3].lower()}."),
        ],
        working=(f"Total budget = {' + '.join(map(num, plan))} = {num(sum(plan))}. "
                 f"Total spent = {' + '.join(map(num, spent))} = {num(sum(spent))}. "
                 f"Left = {num(sum(plan))} − {num(sum(spent))} = {m(left)}."),
    )


@template("budget_variance", TOPIC, "Medium", "Percent by which total spending missed the budget")
def budget_variance(rng, d):
    total = rng.choice([4000, 5000, 6000, 8000, 10000, 12000, 15000, 16000, 20000, 25000])
    change = rng.choice([-1, 1]) * F(rng.randrange(4, 50), 2)
    cuts = sorted(rng.sample(range(total // 10, total, 100), 3))
    plan = [b - a for a, b in zip([0, *cuts], [*cuts, total])]
    actual_total = total * (1 + change / 100)
    if not is_int(actual_total / 10) or min(plan) < total // 10:
        return None
    actual = [round(p * (1 + F(rng.randrange(-30, 46), 100)) / 10) * 10 for p in plan[:3]]
    actual.append(int(actual_total) - sum(actual))
    if not F(3, 5) <= F(actual[3], plan[3]) <= F(8, 5) or any(a == p for a, p in zip(actual, plan)):
        return None
    d.fix(plan=plan, actual=actual)
    m, (event, heads) = d.money, _budget(d)
    each = [F(a - p, p) * 100 for a, p in zip(actual, plan)]
    gap = int(actual_total) - total
    big = plan.index(max(plan))
    return Raw(
        stem=[f"The table compares the budget for {event} with the final cost.",
              grid("Heading", [f"Budget ({m.label})", f"Final cost ({m.label})"], heads, zip(plan, actual)),
              "How did the total cost compare with the total budget, as a percent of the budget?"],
        answer=change, kind="change",
        wrong=[
            (F(gap) / actual_total * 100, "Divides the difference by the final cost instead of the budget."),
            (sum(each) / 4, "Averages the four percent changes without weighting them."),
            (each[big], f"Gives the change for {heads[big].lower()}, the largest heading, only."),
            (sum(each), "Adds the four percent changes."),
            (-change, "Gets the size right but the direction wrong."),
            (each[3], f"Gives the change for {heads[3].lower()} only."),
            (F(sum(abs(a - p) for a, p in zip(actual, plan)), total) * 100,
             "Adds the differences without allowing for the ones that cancel out."),
        ],
        working=(f"Total budget = {' + '.join(map(num, plan))} = {num(total)}. "
                 f"Total cost = {' + '.join(map(num, actual))} = {num(actual_total)}. "
                 f"Difference = {num(max(actual_total, total))} − {num(min(actual_total, total))} = {num(abs(gap))}. "
                 f"Percent = {num(abs(gap))} ÷ {num(total)} × 100 = {num(abs(change))}%, "
                 f"{'an increase' if gap > 0 else 'a decrease'}."),
    )


@template("cheapest_quote", TOPIC, "Medium", "Saving from the cheapest of four quotes")
def cheapest_quote(rng, d):
    fees = [rng.randrange(0, 260, 5) for _ in range(4)]
    prices = rng.sample(range(5, 30), 4)
    n = rng.randrange(15, 121, 5)
    totals = [f + p * n for f, p in zip(fees, prices)]
    order = sorted(range(4), key=totals.__getitem__)
    best, second = order[0], order[1]
    # The lowest price per item must not also be the cheapest quote.
    if min(fees) == 0 or len(set(totals)) < 4 or prices[best] == min(prices) or totals[second] - totals[best] < 10:
        return None
    d.fix(fees=fees, prices=prices, n=n)
    m = d.money
    goods = d.pick(["uniforms", "chairs", "safety helmets", "text books", "water filters", "desk lamps"])
    names = d.pick([("Supplier A", "Supplier B", "Supplier C", "Supplier D"), ("Ashdown", "Brookes", "Calder", "Denholm")])
    low = prices.index(min(prices))
    gap = totals[second] - totals[best]
    return Raw(
        stem=[f"Four suppliers quote for an order of {n} {goods}.",
              grid("Supplier", [f"Delivery ({m.label})", f"Price each ({m.label})"], names, zip(fees, prices)),
              "How much does the buyer save by choosing the cheapest quote over the second cheapest?"],
        answer=gap, kind="money",
        wrong=[
            (totals[order[3]] - totals[best], "Compares the cheapest quote with the most expensive one."),
            (totals[order[2]] - totals[best], "Compares the cheapest quote with the third cheapest."),
            (totals[low] - totals[best], f"Compares with {names[low]}, which has the lowest price each but not the second cheapest quote."),
            (abs(prices[best] - prices[second]) * n, "Leaves out the delivery charges."),
            (abs(fees[best] - fees[second]), "Compares only the delivery charges."),
            (sorted(p * n for p in prices)[1] - min(prices) * n, "Compares the two lowest prices each and leaves out delivery."),
            (totals[order[2]] - totals[second], "Compares the second and third cheapest quotes."),
        ],
        working=(f"{names[best]} costs {num(fees[best])} + {n} × {prices[best]} = {num(totals[best])}. "
                 f"{names[second]} costs {num(fees[second])} + {n} × {prices[second]} = {num(totals[second])}. "
                 f"The other two cost {m(totals[order[2]])} and {m(totals[order[3]])}. "
                 f"Saving = {num(totals[second])} − {num(totals[best])} = {m(gap)}."),
    )


@template("plans_equal", TOPIC, "Hard", "Use at which two price plans cost the same")
def plans_equal(rng, d):
    free, p1, p2 = rng.randrange(10, 81, 5), rng.randrange(3, 16), rng.randrange(2, 12)
    f1 = rng.randrange(20, 200, 5)
    n = rng.randrange(free + 5, 260)
    # Plan 1 includes some units; plan 2 charges for every unit but has a different fee.
    f2 = f1 + p1 * (n - free) - p2 * n
    if p1 <= p2 or not 10 <= f2 <= 600 or f2 % 5 or f2 == f1:
        return None
    d.fix(free=free, p1=p1, p2=p2, f1=f1, f2=f2)
    m = d.money
    what, unit = d.pick([("a meeting room", "hours"), ("a delivery service", "parcels"), ("a printing service", "copies"),
                         ("a translation service", "pages")])
    return Raw(
        stem=[f"Two monthly plans for {what} are shown in the table. The charge for each unit applies only to units above "
              f"the number included.",
              grid("Plan", [f"Monthly fee ({m.label})", f"{unit.capitalize()} included", f"Charge each ({m.label})"],
                   ("Basic", "Plus"), [(f1, free, p1), (f2, 0, p2)]),
              f"At what total number of {unit} in a month, more than Basic includes, do the two plans cost the same?"],
        answer=n, kind="int",
        wrong=[
            (F(f2 - f1, p1 - p2), f"Ignores the {unit} included in the Basic plan."),
            (n - free, f"Counts only the {unit} above the number included."),
            (n + free, f"Adds the {unit} included a second time."),
            (F(f2 + f1 + p1 * free, p1 - p2), "Adds the two monthly fees instead of finding their difference."),
            (F(f2 - f1 + p1 * free, p1 + p2), "Adds the two charges instead of finding their difference."),
            (F(f2 - f1 + p1 * free, p1), "Divides by the Basic charge instead of the difference between the charges."),
            (F(f2 - f1 + p2 * free, p1 - p2), f"Values the {unit} included at the Plus charge instead of the Basic charge."),
        ],
        working=(f"For n {unit}, Basic costs {f1} + {p1} × (n − {free}) and Plus costs {f2} + {p2} × n. "
                 f"They are equal when ({p1} − {p2}) × n = {f2} − {f1} + {p1} × {free}. "
                 f"So n = ({f2} − {f1} + {p1} × {free}) ÷ ({p1} − {p2}) = {n}."),
    )


@template("target_profit", TOPIC, "Hard", "Sales needed to cover fixed costs and reach a target profit")
def target_profit(rng, d):
    costs = [rng.randrange(200, 3000, 50) for _ in range(3)]
    unit_cost = rng.randrange(3, 25)
    price = unit_cost + rng.randrange(4, 30)
    target = rng.randrange(500, 5001, 100)
    units = F(sum(costs) + target, price - unit_cost)
    if not is_int(units) or not 40 <= units <= 2500:
        return None
    d.fix(costs=costs, unit_cost=unit_cost, price=price, target=target)
    m = d.money
    who, goods, heads = d.pick([("a bakery", "cakes", ("Rent", "Wages", "Energy")), ("a theatre", "tickets", ("Hall hire", "Cast", "Lighting")),
                                ("a pottery studio", "bowls", ("Rent", "Kiln", "Insurance")),
                                ("a print shop", "calendars", ("Rent", "Machine lease", "Wages"))])
    margin = price - unit_cost
    return Raw(
        stem=[f"The table shows the fixed monthly costs of {who}.",
              grid("Cost", [f"Per month ({m.label})"], heads, [[c] for c in costs]),
              f"It sells {goods} at {m(price)} each, and each one costs a further "
              f"{m(unit_cost)} to provide. How many {goods} must it sell in a month to make a profit of {m(target)}?"],
        answer=units, kind="int",
        wrong=[
            (F(sum(costs), margin), "Covers the fixed costs but leaves out the target profit."),
            (F(target, margin), "Leaves out the fixed costs."),
            (F(sum(costs) + target, price), "Divides by the selling price instead of the margin on each sale."),
            (F(sum(costs) - target, margin), "Subtracts the target profit instead of adding it."),
            (F(sum(costs) + target, unit_cost), "Divides by the cost of each item instead of the margin on each sale."),
            (F(costs[0] + target, margin), f"Counts only {heads[0].lower()} among the fixed costs."),
            (F(sum(costs) + 2 * target, margin), "Adds the target profit twice."),
        ],
        working=(f"Fixed costs = {' + '.join(map(num, costs))} = {num(sum(costs))}. "
                 f"Margin on each sale = {price} − {unit_cost} = {margin}. "
                 f"Number needed = ({num(sum(costs))} + {num(target)}) ÷ {margin} = {num(units)}."),
    )
