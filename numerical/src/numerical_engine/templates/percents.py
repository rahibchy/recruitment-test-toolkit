from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, template
from ..text import a_an, cap, decimals_ok, is_int, num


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
    return Raw(
        stem=[f"The monthly rent of {d.pick(C.SHOPS)} {'rose' if up else 'fell'} from {m(old)} to {m(new)}. "
              f"What was the percent {noun} in the rent?"],
        answer=p, kind="pct",
        wrong=[
            (diff / new * 100, "Divides the change by the new rent instead of the old rent."),
            (diff / ((old + new) / 2) * 100, "Divides the change by the average of the old and new rents."),
            (diff / (old + new) * 100, "Divides the change by the sum of the two rents."),
            (new / old * 100, "Gives the new rent as a percent of the old rent."),
            (old / new * 100, "Gives the old rent as a percent of the new rent."),
        ],
        working=(f"Change in rent = {m(max(old, new))} − {m(min(old, new))} = {m(diff)}. "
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
    original = rng.randrange(200, 1201, 20)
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
            (F(r2, r1) * 100, "Gives the new rate as a percent of the old rate."),
            (F(r1, r2) * 100, "Gives the old rate as a percent of the new rate."),
        ],
        working=(f"Rise = {r2} − {r1} = {r2 - r1} percentage point{'s' if r2 - r1 > 1 else ''}. "
                 f"Percent increase = {r2 - r1} ÷ {r1} × 100 = {num(rise)}%."),
    )
