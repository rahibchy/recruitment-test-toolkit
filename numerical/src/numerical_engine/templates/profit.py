from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, template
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
        ],
        working=(f"Profit on each {one} = {m(price)} − {m(unit_cost)} = {m(price - unit_cost)}. "
                 f"Number needed = {num(fixed)} ÷ {price - unit_cost} = {num(units)}."),
    )
