from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, Table, template
from ..text import a_an, cap, decimals_ok, is_int, num


@template("mixed_sale_profit", "Profit and loss", "Medium", "Overall profit or loss when stock is sold at two margins")
def mixed_sale_profit(rng, d):
    part = rng.choice([F(1, 4), F(2, 5), F(1, 2), F(3, 5), F(3, 4), F(2, 3)])
    gain = rng.choice([10, 15, 20, 25, 30, 40, 50])
    loss = rng.choice([10, 15, 20, 25, 30])
    n = rng.choice([120, 240, 300, 600, 900, 1200])
    cost = rng.choice([5, 8, 10, 12, 15, 20, 25])
    rest = 1 - part
    net = part * gain - rest * loss
    if not is_int(n * part) or not decimals_ok(net, 1) or net == 0:
        return None
    d.fix(part=part, gain=gain, loss=loss, n=n, cost=cost)
    goods = d.pick(["school bags", "table lamps", "umbrellas", "wall clocks", "lunch boxes", "desk fans"])
    result = "profit" if net > 0 else "loss"
    return Raw(
        stem=[f"A wholesaler bought {n:,} {goods} at {d.money(cost)} each. It sold {part} of them at {gain}% above "
              f"cost and the rest at {loss}% below cost. What was the wholesaler's overall profit or loss, as a "
              f"percent of the total cost?"],
        answer=net, kind="profit",
        wrong=[
            (F(gain - loss, 2), "Averages the two percentages without weighting them by quantity."),
            (rest * gain - part * loss, "Swaps the two parts of the stock."),
            (gain - loss, "Subtracts one percentage from the other and ignores the quantities."),
            (part * gain, "Counts the profit on the first part and ignores the loss on the rest."),
            (net / (100 + net) * 100, "Gives the result as a percent of the sales revenue instead of the cost."),
        ],
        working=(f"Overall result as a percent of cost = {part} × {gain} − {rest} × {loss} = {num(net)}. "
                 f"That is a {result} of {num(abs(net))}%."),
    )


@template("markup_discount", "Profit and loss", "Hard", "Marked price that still leaves a profit after a discount")
def markup_discount(rng, d):
    cost = rng.randrange(80, 1001, 20)
    p, off = rng.choice([10, 20, 25, 30, 35, 50]), rng.choice([10, 20, 25, 40])
    up, down = F(100 + p, 100), F(100 - off, 100)
    selling = cost * up
    marked = selling / down
    if not is_int(selling) or not is_int(marked):
        return None
    d.fix(cost=cost, p=p, off=off)
    m = d.money
    shop, product = d.pick(C.SELLERS)
    return Raw(
        stem=[f"{cap(shop)} buys {a_an(product)} for {m(cost)}. It wants to give customers {off}% off the marked "
              f"price and still make a profit of {p}% on cost. What should the marked price be?"],
        answer=marked, kind="money",
        wrong=[
            (selling * F(100 + off, 100), f"Adds {off}% to the selling price instead of dividing by {num(down)}."),
            (cost * F(100 + p + off, 100), "Adds the profit and discount percentages together."),
            (selling, "Stops at the selling price and forgets the discount."),
            (cost / down, "Allows for the discount but forgets the profit."),
            (cost / F(100 - p, 100) / down, f"Takes the profit as {p}% of the selling price instead of {p}% of the cost."),
            (cost / F(100 - p - off, 100), "Adds the two percentages and divides the cost by what is left."),
            (selling * down, "Takes the discount off the selling price instead of building it in."),
            (marked * up, "Adds the profit a second time after allowing for the discount."),
            (marked / down, "Allows for the discount twice."),
        ],
        working=(f"Selling price needed = {m(cost)} × {num(up)} = {m(selling)}. "
                 f"Marked price = {m(selling)} ÷ {num(down)} = {m(marked)}."),
    )


@template("break_even", "Profit and loss", "Easy", "Units needed to recover a fixed cost")
def break_even(rng, d):
    price = rng.randrange(8, 41)
    unit_cost = rng.randrange(2, price - 1)
    fixed = rng.randrange(1000, 20001, 100)
    units = F(fixed, price - unit_cost)
    if not is_int(units) or units > 5000:
        return None
    d.fix(price=price, unit_cost=unit_cost, fixed=fixed)
    m = d.money
    maker, goods, one = d.pick(C.MAKERS)
    return Raw(
        stem=[f"{cap(maker)} spends {m(fixed)} on new equipment to make {goods}. Each {one} costs {m(unit_cost)} "
              f"to make and sells for {m(price)}. How many {goods} must it sell to recover the cost of the "
              f"equipment?"],
        answer=units, kind="int",
        wrong=[
            (F(fixed, price), "Divides by the selling price instead of the profit per unit."),
            (F(fixed, unit_cost), "Divides by the cost per unit instead of the profit per unit."),
            (F(fixed, price + unit_cost), "Divides by price plus cost instead of price minus cost."),
            (units * price, "Gives the revenue at that point instead of the number of units."),
            (units * unit_cost, "Gives what it costs to make that many items, not the number of items."),
            (2 * units, "Counts the equipment cost twice."),
        ],
        working=(f"Profit on each {one} = {m(price)} − {m(unit_cost)} = {m(price - unit_cost)}. "
                 f"Number needed = {num(fixed)} ÷ {price - unit_cost} = {num(units)}."),
    )


@template("table_margin", "Profit and loss", "Hard", "Total profit as a percent of total cost, from a table of three products")
def table_margin(rng, d):
    for _ in range(100):                   # few sets of numbers give a rate with one decimal place
        cost = [rng.randrange(4, 60) for _ in range(3)]
        price = [c + rng.randrange(-c // 4, c) for c in cost]
        sold = [rng.randrange(10, 120, 5) for _ in range(3)]
        spent, taken = sum(c * n for c, n in zip(cost, sold)), sum(p * n for p, n in zip(price, sold))
        rate = F(taken - spent, spent) * 100
        if decimals_ok(rate, 1) and 4 <= rate <= 90 and all(p != c for p, c in zip(price, cost)):
            break
    else:
        return None
    d.fix(cost=cost, price=price, sold=sold)
    m = d.money
    names = d.pick([("Teapots", "Bowls", "Vases"), ("Rucksacks", "Tents", "Lanterns"), ("Aprons", "Towels", "Napkins"),
                    ("Kites", "Puzzles", "Yo-yos")])
    each = [F(p - c, c) * 100 for p, c in zip(price, cost)]
    return Raw(
        stem=["The table shows what a shop paid for three products, what it charged, and how many it sold.",
              Table([["Product", f"Cost each ({m.label})", f"Price each ({m.label})", "Number sold"]]
                    + [[n, str(c), str(p), str(k)] for n, c, p, k in zip(names, cost, price, sold)]),
              "What was the shop's total profit on these sales, as a percent of their total cost?"],
        answer=rate, kind="pct",
        wrong=[
            (sum(each) / 3, "Averages the three percentages without weighting them."),
            (F(taken - spent, taken) * 100, "Divides the profit by the revenue instead of the cost."),
            (F(sum(price) - sum(cost), sum(cost)) * 100, "Adds up the prices and costs of one item each and ignores the numbers sold."),
            (max(each), "Gives the percent profit on the most profitable product only."),
            (each[sold.index(max(sold))], "Gives the percent profit on the best-selling product only."),
            (F(taken, spent) * 100, "Gives the revenue as a percent of the cost instead of the profit."),
            (F(taken - spent, sum(sold)), "Gives the average profit per item in money, not a percent."),
        ],
        working=(f"Total cost = {' + '.join(f'{n} × {c}' for n, c in zip(sold, cost))} = {num(spent)}. "
                 f"Revenue = {' + '.join(f'{n} × {p}' for n, p in zip(sold, price))} = {num(taken)}. "
                 f"Profit = {num(taken)} − {num(spent)} = {num(taken - spent)}. "
                 f"Percent = {num(taken - spent)} ÷ {num(spent)} × 100 = {num(rate)}%."),
    )
