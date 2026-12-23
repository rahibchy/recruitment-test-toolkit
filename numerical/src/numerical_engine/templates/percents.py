from fractions import Fraction as F
from math import gcd

from .. import contexts as C
from ..drafting import Raw, Table, template
from ..text import MINUS, a_an, cap, decimals_ok, is_int, num


@template("pct_change", "Percents", "Easy", "Percent change between two amounts")
def pct_change(rng, d):
    old = rng.randrange(800, 6001, 50)
    p = rng.choice([12, 15, 16, 18, 20, 25, 30, 35, 40])
    up = rng.random() < 0.6
    diff = F(old * p, 100)
    if not is_int(diff):
        return None
    new = old + diff if up else old - diff
    d.fix(old=old, new=new)
    m = d.money
    noun = "increase" if up else "decrease"
    what = d.pick([f"The monthly rent of {d.pick(C.SHOPS)}", f"The monthly takings of {d.pick(C.SHOPS)}",
                   f"The price of {d.pick(['a second-hand van', 'a market stall licence', 'a used piano', 'a package tour'])}",
                   f"The yearly cost of {d.pick(['heating a school', 'insuring a warehouse', 'cleaning an office'])}"])
    return Raw(
        stem=[f"{what} {'rose' if up else 'fell'} from {m(old)} to {m(new)}. What was the percent {noun}?"],
        answer=p, kind="pct",
        wrong=[
            (diff / new * 100, "Divides the change by the new amount instead of the old one."),
            (diff / ((old + new) / 2) * 100, "Divides the change by the average of the old and new amounts."),
            (diff / (old + new) * 100, "Divides the change by the sum of the two amounts."),
            (new / old * 100, "Gives the new amount as a percent of the old amount."),
            (old / new * 100, "Gives the old amount as a percent of the new amount."),
        ],
        working=(f"Change = {m(max(old, new))} − {m(min(old, new))} = {m(diff)}. "
                 f"Percent {noun} = {num(diff)} ÷ {num(old)} × 100 = {p}%."),
    )


@template("successive_change", "Percents", "Medium", "Overall effect of two percent changes in a row")
def successive_change(rng, d):
    steps = [5, 10, 15, 20, 25, 30, 40, 50, 60]
    a, b = rng.choice(steps), rng.choice(steps)
    s1, s2 = a * rng.choice([1, -1]), b * rng.choice([1, -1])
    f1, f2 = F(100 + s1, 100), F(100 + s2, 100)
    net = (f1 * f2 - 1) * 100
    if not decimals_ok(net, 1) or net == 0:
        return None
    d.fix(s1=s1, s2=s2)
    shop, product = d.pick(C.SELLERS)
    w1, w2 = ("raised" if s > 0 else "reduced" for s in (s1, s2))
    return Raw(
        stem=[f"{cap(shop)} {w1} the price of {a_an(product)} by {a}%. A month later, it {w2} the new price "
              f"by {b}%. What was the overall change compared with the original price?"],
        answer=net, kind="change",
        wrong=[
            (s1 + s2, "Adds the two percentages instead of multiplying the two factors."),
            (s1, "Uses only the first change."),
            (s2, "Uses only the second change."),
            (F(s1 * s2, 100), "Multiplies the two percentages together and leaves out the changes themselves."),
            (-net, "Gets the size right but the direction wrong."),
        ],
        working=(f"New price as a multiple of the original = {num(f1)} × {num(f2)} = {num(f1 * f2)}. "
                 f"That is {'an increase' if net > 0 else 'a decrease'} of {num(abs(net))}%."),
    )


@template("reverse_successive", "Percents", "Hard", "Original price before a rise and a discount")
def reverse_successive(rng, d):
    a, b = rng.choice([10, 20, 25, 50]), rng.choice([10, 20, 25, 40])
    up, down = F(100 + a, 100), F(100 - b, 100)
    f = up * down
    original = rng.randrange(200, 1201)       # any amount, so that the answer is not the only round number
    paid = original * f
    if f == 1 or not is_int(paid):
        return None
    d.fix(a=a, b=b, paid=paid)
    m = d.money
    shop, product = d.pick(C.SELLERS)
    return Raw(
        stem=[f"{cap(shop)} raised the price of {a_an(product)} by {a}%, and then offered {b}% off the raised "
              f"price. A customer paid {m(paid)} after the discount. What was the price of the {product} "
              f"before the increase?"],
        answer=original, kind="money",
        wrong=[
            (paid, "Assumes that the increase and the discount cancel out."),
            (paid * f, "Applies the two changes again to the price paid instead of undoing them."),
            (paid * (1 - F(a - b, 100)), f"Takes the overall change as {a}% − {b}% and applies the reverse of it to the price paid."),
            (paid * (2 - f), "Finds the overall percent change, then applies its reverse to the price paid instead of dividing."),
            (paid / down, "Undoes only the discount, not the increase."),
            (paid / up, "Undoes only the increase, not the discount."),
        ],
        working=(f"Overall multiplier = {num(up)} × {num(down)} = {num(f)}. "
                 f"Original price = {m(paid)} ÷ {num(f)} = {m(original)}."),
    )


# (what the rate is, lowest and highest starting rate, largest rise)
RATES = (("conversion rate of an online advertisement", 2, 10, 6),
         ("share of customers who renewed their subscription", 40, 75, 20),
         ("on-time delivery rate of a courier company", 50, 80, 15),
         ("share of a retailer's sales made online", 10, 50, 20))


@template("pct_points", "Percents", "Medium", "Percent increase in a rate that is itself a percentage")
def pct_points(rng, d):
    what, low, high, most = rng.choice(RATES)
    r1 = rng.randrange(low, high + 1)
    r2 = r1 + rng.randrange(1, most + 1)
    rise = F(r2 - r1, r1) * 100
    if not decimals_ok(rise, 1):
        return None
    d.fix(r1=r1, r2=r2)
    # the wording follows from the starting rate, not from the draw above
    what = d.pick([w for w, lo, hi, top in RATES if lo <= r1 <= hi and r2 - r1 <= top])
    return Raw(
        stem=[f"The {what} rose from {r1}% to {r2}%. Relative to its starting value, by what percent did it "
              f"increase?"],
        answer=rise, kind="pct",
        wrong=[
            (r2 - r1, "Gives the rise in percentage points instead of the percent increase."),
            (F(r2 - r1, r2) * 100, "Divides the rise by the new rate instead of the old rate."),
            (F(r2 - r1, r1 + r2) * 200, "Divides the rise by the average of the two rates."),
            (F(r2 - r1, r1 + r2) * 100, "Divides the rise by the sum of the two rates."),
            (F(r2, r1) * 100, "Gives the new rate as a percent of the old rate."),
            (F(r1, r2) * 100, "Gives the old rate as a percent of the new rate."),
        ],
        working=(f"Rise = {r2} − {r1} = {r2 - r1} percentage point{'s' if r2 - r1 > 1 else ''}. "
                 f"Percent increase = {r2 - r1} ÷ {r1} × 100 = {num(rise)}%."),
    )


@template("total_last_year", "Percents", "Hard", "Last year's total, from this year's figures and each percent change")
def total_last_year(rng, d):
    change = [rng.choice([-50, -40, -25, -24, -20, -15, -12, -10, 5, 10, 12, 20, 24, 25, 36, 40, 50, 60]) for _ in range(3)]
    old = [100 // gcd(c, 100) * rng.randrange(8, 60) for c in change]      # so that this year's figure is whole
    new = [F(o * (100 + c), 100) for o, c in zip(old, change)]
    if max(old) > 1500 or len({abs(c) for c in change}) < 3 or not min(change) < 0 < max(change):
        return None
    d.fix(new=new, change=change)
    names, what = d.pick([(("Bicycles", "Scooters", "Helmets"), "the number of items a shop sold"), (("Trains", "Buses", "Ferries"), "journeys in thousands"),
                          (("Wheat", "Barley", "Oats"), "a farm's harvest in tonnes"), (("Desks", "Chairs", "Shelves"), "a factory's output")])
    total, before = sum(new), sum(old)

    def signed(c):
        return f"+{c}%" if c > 0 else f"{MINUS}{-c}%"

    return Raw(
        stem=[f"The table shows {what} this year and the change from last year.",
              Table([["Item", "This year", "Change from last year"]] + [[n, num(v), signed(c)] for n, v, c in zip(names, new, change)]),
              "What was the total for the three items last year?"],
        answer=before, kind="int",
        wrong=[
            (sum(v * (1 - F(c, 100)) for v, c in zip(new, change)), "Takes each percent of this year's figure instead of last year's."),
            (total / (1 + F(sum(change), 300)), "Uses the average of the three percent changes for the whole total."),
            (total * (1 - F(sum(change), 100)), "Adds the three percent changes and reverses the sum."),
            (sum(v * (1 + F(c, 100)) for v, c in zip(new, change)), "Applies the changes again instead of undoing them."),
            (total, "Gives this year's total."),
            (sum(v / (1 + F(abs(c), 100)) for v, c in zip(new, change)), "Treats the falls as if they were rises."),
            (total - sum(change), "Subtracts the percentages as if they were numbers of units."),
        ],
        working=(f"Divide each figure by its multiplier. "
                 + " ".join(f"{n} = {num(v)} ÷ {num(1 + F(c, 100))} = {num(o)}." for n, v, c, o in zip(names, new, change, old))
                 + f" Total last year = {' + '.join(map(num, old))} = {num(before)}."),
    )
