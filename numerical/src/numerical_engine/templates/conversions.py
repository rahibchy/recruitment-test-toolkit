"""Changing money from one currency to another, and measurements from one unit to another."""
from fractions import Fraction as F
from math import ceil

from .. import contexts as C
from ..drafting import Raw, Table, template
from ..text import decimals_ok, is_int, num
from .tables import grid

TOPIC = "Currency and units"

# Invented currencies, so that no question states a rate that is wrong in the real world.
COINS = ("solans", "marens", "tavins", "korets", "drennas", "velors")
RATES = (F(5, 2), F(16, 5), F(4), F(9, 2), F(6), F(15, 2), F(8), F(12), F(25, 2), F(15), F(18), F(24), F(40))


def _coins(d, k):
    first = d.pick(range(len(COINS)))
    return [COINS[(first + i) % len(COINS)] for i in range(k)]


def _rate_table(m, coins, rates):
    return Table([["Currency", f"Amount for {m(1)}"]] + [[c.capitalize(), num(r)] for c, r in zip(coins, rates)])


@template("exchange_amount", TOPIC, "Easy", "Changing an amount at a rate read from a table")
def exchange_amount(rng, d):
    rates, row = rng.sample(RATES, 4), rng.randrange(4)
    amount, back = rng.randrange(40, 900, 10), rng.random() < 0.5
    foreign = amount * rates[row]
    if not is_int(foreign):
        return None
    d.fix(rates=rates, row=row, amount=amount, back=back)
    m, coins = d.money, _coins(d, 4)
    coin, who = coins[row], d.pick(["A traveller", "A student", "An engineer", "A nurse", "A visitor"])
    near = rates[(row + 1) % 4]
    if back:
        return Raw(
            stem=["The table shows a bank's exchange rates.", _rate_table(m, coins, rates),
                  f"{who} changes {num(foreign)} {coin} at these rates. What does the bank pay for them?"],
            answer=amount, kind="money",
            wrong=[
                (foreign * rates[row], "Multiplies by the rate instead of dividing."),
                (foreign / near, f"Uses the rate for {coins[(row + 1) % 4]}."),
                (foreign / rates[row - 1], f"Uses the rate for {coins[row - 1]}."),
                (foreign, f"Gives the number of {coin} without changing it."),
                (foreign - rates[row], "Subtracts the rate instead of dividing by it."),
                (foreign / rates[row - 2], f"Uses the rate for {coins[row - 2]}."),
            ],
            working=f"{num(rates[row])} {coin} are worth {m(1)}. Amount = {num(foreign)} ÷ {num(rates[row])} = {m(amount)}.",
        )
    return Raw(
        stem=["The table shows a bank's exchange rates.", _rate_table(m, coins, rates),
              f"{who} changes {m(amount)} into {coin} at these rates. How many {coin} is that?"],
        answer=foreign, kind="int", unit=coin,
        wrong=[
            (amount / rates[row], "Divides by the rate instead of multiplying."),
            (amount * near, f"Uses the rate for {coins[(row + 1) % 4]}."),
            (amount * rates[row - 1], f"Uses the rate for {coins[row - 1]}."),
            (amount + rates[row], "Adds the rate instead of multiplying by it."),
            (amount * rates[row - 2], f"Uses the rate for {coins[row - 2]}."),
        ],
        working=f"Each {m(1)} buys {num(rates[row])} {coin}. Amount = {num(amount)} × {num(rates[row])} = {num(foreign)} {coin}.",
    )


@template("containers_filled", TOPIC, "Easy", "How many small containers a large amount fills")
def containers_filled(rng, d):
    small = rng.choice([75, 80, 120, 125, 150, 160, 175, 180, 225, 240, 250, 350, 375, 400, 450])
    count = rng.randrange(12, 240)
    total = F(small * count, 1000)
    if not decimals_ok(total, 1) or total < 3:
        return None
    d.fix(small=small, total=total)
    big, one, tiny, stuff, holder, maker = d.pick([
        ("litres", "litre", "ml", "juice", "bottles", "farm"), ("litres", "litre", "ml", "hand cream", "jars", "laboratory"),
        ("kg", "kg", "g", "rice", "bags", "warehouse"), ("kg", "kg", "g", "coffee", "packets", "roastery"),
        ("litres", "litre", "ml", "paint", "pots", "factory")])
    return Raw(
        stem=[f"A {maker} has {num(total)} {big} of {stuff} and packs it in {holder} of {small} {tiny} each. How many "
              f"{holder} can it fill?"],
        answer=count, kind="int",
        wrong=[
            (total * 100 / small, f"Takes 1 {one} as 100 {tiny} instead of 1,000 {tiny}."),
            (total * 10000 / small, f"Takes 1 {one} as 10,000 {tiny} instead of 1,000 {tiny}."),
            (total * small, "Multiplies the two amounts without changing the units."),
            (total * small / 10, "Multiplies by the size of a container instead of dividing by it."),
            (F(1000, small) * 10, f"Finds how many {holder} 10 {big} would fill."),
            (F(int(total)) * 1000 / small, "Drops the part of the amount after the decimal point.") if not is_int(total) else
            ((total - 1) * 1000 / small, f"Uses {num(total - 1)} {big} instead of {num(total)}."),
            (count + F(1000, small), f"Uses {num(total + 1)} {big} instead of {num(total)}."),
        ],
        working=(f"In {tiny}, {num(total)} {big} is {num(total)} × 1,000 = {num(total * 1000)} {tiny}. "
                 f"Number of {holder} = {num(total * 1000)} ÷ {small} = {count}."),
    )


@template("cross_rate", TOPIC, "Medium", "Changing between two foreign currencies through a third")
def cross_rate(rng, d):
    rates = rng.sample(RATES, 3)
    a, b = rng.sample(range(3), 2)
    base = rng.randrange(20, 500, 5)
    start, answer = base * rates[a], base * rates[b]
    if not is_int(start) or not is_int(answer):
        return None
    d.fix(rates=rates, a=a, b=b, start=start)
    m, coins = d.money, _coins(d, 3)
    third = 3 - a - b
    who = d.pick(["A trader", "A traveller", "An exporter", "A tour guide"])
    return Raw(
        stem=[f"The table shows how much of each currency {m(1)} buys.", _rate_table(m, coins, rates),
              f"{who} has {num(start)} {coins[a]}. How many {coins[b]} is that worth?"],
        answer=answer, kind="int", unit=coins[b],
        wrong=[
            (start * rates[a] / rates[b], "Uses the two rates the wrong way round."),
            (start * rates[b], f"Multiplies by one rate without first dividing by the rate for {coins[a]}."),
            (base, f"Stops halfway, before changing the value into {coins[b]}."),
            (base * rates[third], f"Uses the rate for {coins[third]}."),
            (start + rates[b] - rates[a], "Adds the difference between the rates."),
            (start / rates[b], f"Divides by the rate for {coins[b]} only."),
            (start * abs(rates[a] - rates[b]), "Multiplies by the difference between the rates."),
        ],
        working=(f"Value of the {coins[a]} = {num(start)} ÷ {num(rates[a])} = {m(base)}. "
                 f"Amount = {num(base)} × {num(rates[b])} = {num(answer)} {coins[b]}."),
    )


@template("fuel_per_100", TOPIC, "Medium", "Fuel used per 100 km, read from a table")
def fuel_per_100(rng, d):
    km, use = rng.sample(range(120, 900, 20), 4), [F(u, 2) for u in rng.sample(range(8, 31), 4)]
    fuel = [k * u / 100 for k, u in zip(km, use)]          # one decimal place at most
    row = rng.randrange(4)
    hours = [k // rng.randrange(30, 70) for k in km]
    d.fix(km=km, fuel=fuel, row=row, hours=hours)
    names = d.pick([("Van 1", "Van 2", "Van 3", "Van 4"), ("Red van", "Blue van", "White van", "Grey van"),
                    ("Truck A", "Truck B", "Truck C", "Truck D")])
    x, f, other = km[row], fuel[row], (row + 1) % 4
    return Raw(
        stem=["The table shows one week's figures for four delivery vehicles.",
              grid("Vehicle", ["Distance (km)", "Hours driven", "Fuel (litres)"], names, zip(km, hours, fuel)),
              f"How many litres of fuel did {names[row]} use per 100 km?"],
        answer=use[row], kind="num", unit="litres",
        wrong=[
            (x / f, "Gives the kilometres driven per litre."),
            (use[other], f"Reads the row for {names[other]}."),
            (fuel[other] / x * 100, f"Divides the fuel of {names[other]} by the distance of {names[row]}."),
            (f / km[other] * 100, f"Divides by the distance of {names[other]}."),
            (sum(fuel) / sum(km) * 100, "Gives the figure for all four vehicles together."),
            (f / hours[row], "Gives the litres used per hour driven."),
            (f / 10, "Divides the fuel by 10 and ignores the distance."),
        ],
        working=(f"Distance in hundreds of km = {x} ÷ 100 = {num(F(x, 100))}. "
                 f"Fuel per 100 km = {num(f)} ÷ {num(F(x, 100))} = {num(use[row])} litres."),
    )


@template("exchange_round_trip", TOPIC, "Hard", "Money left after changing it, spending some and changing the rest back")
def exchange_round_trip(rng, d):
    amount = rng.randrange(200, 2001, 50)
    out, back = rng.choice(RATES), rng.choice(RATES)
    foreign = amount * out
    left = rng.randrange(8, 300) * back
    spent, answer = foreign - left, left / back
    if not F(21, 20) <= back / out <= F(3, 2) or not is_int(foreign) or not is_int(left) or spent < foreign / 5:
        return None
    d.fix(amount=amount, out=out, back=back, spent=spent)
    m, (coin,) = d.money, _coins(d, 1)
    who = d.pick(["A surveyor", "A photographer", "A consultant", "A musician"])
    return Raw(
        stem=[f"Before a trip, {who[0].lower() + who[1:]} changes {m(amount)} into {coin} at {num(out)} {coin} to {m(1)}. "
              f"They spend {num(spent)} {coin} and then change the rest back at {num(back)} {coin} to {m(1)}. How much do "
              f"they get back?"],
        answer=answer, kind="money",
        wrong=[
            (left / out, "Uses the first rate for changing the rest back."),
            (left, f"Gives the {coin} left without changing them back."),
            (amount - spent / back, "Changes only the spending at the second rate and takes it from the starting amount."),
            (amount - answer, "Gives the cost of the trip instead of the amount returned."),
            (foreign / back, "Changes everything back and forgets the spending."),
            (spent / back, "Changes back the amount spent instead of the amount left."),
            (left * 2 / (out + back), "Uses the average of the two rates."),
            (left / (out + back), "Divides by the sum of the two rates."),
        ],
        working=(f"Amount received = {num(amount)} × {num(out)} = {num(foreign)} {coin}. "
                 f"Amount left = {num(foreign)} − {num(spent)} = {num(left)} {coin}. "
                 f"Amount returned = {num(left)} ÷ {num(back)} = {m(answer)}."),
    )


@template("tile_boxes", TOPIC, "Hard", "Cost of tiling a floor, with mixed units and whole boxes")
def tile_boxes(rng, d):
    side = rng.choice([20, 25, 30, 40, 50, 60])
    across, down = rng.randrange(8, 31), rng.randrange(8, 31)
    length, width = F(side * across, 100), F(side * down, 100)
    per, price = rng.choice([6, 8, 9, 10, 12, 15, 16, 20]), rng.randrange(14, 60)
    tiles = across * down
    if tiles % per == 0 or across == down or not (decimals_ok(length, 1) and decimals_ok(width, 1)):
        return None
    boxes = ceil(F(tiles, per))
    d.fix(length=length, width=width, side=side, per=per, price=price)
    m = d.money
    room = d.pick(["kitchen", "waiting room", "workshop", "classroom", "corridor", "shop"])
    return Raw(
        stem=[f"The floor of a {room} measures {num(length)} m by {num(width)} m. It is to be covered with square tiles "
              f"of side {side} cm. Tiles are sold only in full boxes of {per}, at {m(price)} a box. What is the lowest "
              f"cost of the tiles?"],
        answer=boxes * price, kind="money",
        wrong=[
            ((boxes - 1) * price, "Rounds the number of boxes down, which leaves some of the floor uncovered."),
            (F(tiles * price, per), "Pays for part of a box, although only full boxes are sold."),
            (tiles * price, "Multiplies the number of tiles by the price of a box."),
            (ceil(F(2 * (across + down), per)) * price, "Uses the distance round the floor instead of its area."),
            (ceil(length * width * 100 / side / per) * price, "Divides the area by the side of a tile instead of its area."),
            ((boxes + 1) * price, "Buys one box more than is needed."),
            (ceil(F((across + 1) * (down + 1), per)) * price, "Counts one row and one column of tiles too many."),
        ],
        working=(f"Tiles along the sides: {num(length * 100)} ÷ {side} = {across} and {num(width * 100)} ÷ {side} = {down}. "
                 f"Number of tiles = {across} × {down} = {tiles}. {tiles} tiles need more than {boxes - 1} boxes "
                 f"({boxes - 1} × {per} = {(boxes - 1) * per}), so {boxes} boxes are needed. "
                 f"Cost = {boxes} × {m(price)} = {m(boxes * price)}."),
    )
