"""Questions answered from a table of several rows, or from two tables read together."""
from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, Table, template
from ..text import cap, decimals_ok, is_int, num

TOPIC = "Tables and trends"


def grid(corner, columns, names, rows) -> Table:
    """A table with a heading for each column and a name for each row."""
    return Table([[corner, *columns]] + [[name, *(num(v) for v in row)] for name, row in zip(names, rows)])


@template("table_share", TOPIC, "Easy", "One row's share of a column total")
def table_share(rng, d):
    share = rng.randrange(8, 46)
    total = rng.choice([200, 250, 300, 400, 500, 600, 800, 1000, 1200, 1500])
    if share * total % 100:
        return None
    part, row, col = share * total // 100, rng.randrange(4), rng.randrange(3)
    others = [rng.randrange(total // 10, total // 3) for _ in range(2)]
    others.append(total - part - sum(others))
    if others[2] < total // 20 or part in others or len(set(others)) < 3:
        return None
    column = others[:row] + [part] + others[row:]
    rows = [[max(10, v + rng.randrange(-v // 4, v // 4 + 1)) for _ in range(3)] for v in column]
    for r, v in zip(rows, column):
        r[col] = v
    d.fix(rows=rows, row=row, col=col)
    what, names = d.pick(C.COUNTED)
    months = d.pick(C.MONTHS)
    name, month, other = names[row], months[col], months[(col + 1) % 3]
    other_total = sum(r[(col + 1) % 3] for r in rows)
    everything = sum(map(sum, rows))
    return Raw(
        stem=[f"The table shows the number of {what} in three months.",
              grid(cap(what), months, names, rows),
              f"What percent of all {what} in {month} did {name} account for?"],
        answer=share, kind="pct",
        wrong=[
            (F(part, total - part) * 100, f"Divides by the total of the other three rows and leaves {name} out of it."),
            (F(rows[row][(col + 1) % 3], other_total) * 100, f"Reads the {other} column instead of {month}."),
            (F(part, sum(rows[row])) * 100, f"Divides by {name}'s total for the three months."),
            (F(part, everything) * 100, "Divides by the total of the whole table."),
            (F(sum(rows[row]), everything) * 100, f"Gives {name}'s share over all three months."),
            (F(part, max(column)) * 100, "Divides by the largest figure in the column instead of the total."),
            (100 - share, f"Gives the share of the other three rows, not of {name}."),
        ],
        working=(f"{month} total = {' + '.join(map(num, column))} = {num(total)}. "
                 f"Share = {num(part)} ÷ {num(total)} × 100 = {share}%."),
        top=100,
    )


@template("steady_trend", TOPIC, "Easy", "Next values of a steady trend")
def steady_trend(rng, d):
    step = rng.choice([-1, 1]) * rng.randrange(6, 95)
    start, ahead = rng.randrange(300, 1500), rng.randrange(2, 5)
    values = [start + step * i for i in range(5)]
    answer = values[-1] + ahead * step
    if answer < 60:
        return None
    d.fix(values=values, ahead=ahead)
    what, place = d.pick([("calls answered", "a help desk"), ("meals served", "a staff canteen"),
                          ("books borrowed", "a public library"), ("tickets issued", "a ferry terminal"),
                          ("samples tested", "a water laboratory"), ("parcels returned", "a parcel depot")])
    rises = "rises" if step > 0 else "falls"
    return Raw(
        stem=[f"The table shows the number of {what} at {place} over five weeks.",
              Table([["Week", cap(what)]] + [[f"Week {i + 1}", num(v)] for i, v in enumerate(values)]),
              f"If the number keeps changing by the same amount each week, what number should be expected in "
              f"Week {5 + ahead}?"],
        answer=answer, kind="int",
        wrong=[
            (answer - step, f"Stops one week early, at Week {4 + ahead}."),
            (answer + step, f"Goes one week too far, to Week {6 + ahead}."),
            (values[-1] + step, "Applies the weekly change only once."),
            (values[-1] - ahead * step, "Applies the weekly change in the wrong direction."),
            (start + ahead * step, "Counts the weeks from Week 1 instead of Week 5."),
            (values[-1] + (5 + ahead) * step, f"Applies the change {5 + ahead} times, starting from Week 5."),
            (2 * values[-1] - start + (ahead - 1) * step, "Adds the change over all five weeks as if it were one week's change."),
        ],
        working=(f"The number {rises} by {num(max(values[:2]))} − {num(min(values[:2]))} = {abs(step)} each week. "
                 f"Week {5 + ahead} is {ahead} weeks after Week 5. "
                 f"Expected number = {num(values[-1])} {'+' if step > 0 else '−'} {ahead} × {abs(step)} = {num(answer)}."),
    )


@template("two_table_revenue", TOPIC, "Medium", "Revenue of one branch, from a table of sales and a table of prices")
def two_table_revenue(rng, d):
    prices = rng.sample(range(4, 40), 3)
    sold = [[rng.randrange(12, 90) for _ in range(3)] for _ in range(3)]     # rows: products, columns: branches
    col = rng.randrange(3)
    units = [r[col] for r in sold]
    if len(set(units)) < 3:
        return None
    d.fix(prices=prices, sold=sold, col=col)
    m = d.money
    goods = d.pick([("Scarves", "Gloves", "Hats"), ("Lamps", "Clocks", "Frames"), ("Kettles", "Pans", "Trays"),
                    ("Novels", "Atlases", "Calendars"), ("Plants", "Pots", "Tools")])
    branches = d.pick(C.BRANCHES)
    answer = sum(p * u for p, u in zip(prices, units))
    other = [r[(col + 1) % 3] for r in sold]
    return Raw(
        stem=["The first table shows how many items three branches of a shop sold in one week. The second shows the "
              "price of each item.",
              grid("Items sold", branches, goods, sold),
              grid("Item", [f"Price ({m.label})"], goods, [[p] for p in prices]),
              f"What was the {branches[col]} branch's revenue from these items?"],
        answer=answer, kind="money",
        wrong=[
            (sum(p * u for p, u in zip(prices, other)), f"Uses the sales of the {branches[(col + 1) % 3]} branch."),
            (F(sum(units) * sum(prices), 3), "Multiplies the total number of items by the average of the three prices."),
            (sum(p * u for p, u in zip(prices, reversed(units))), "Matches the prices with the wrong items."),
            (prices[0] * sold[0][0] + prices[0] * sold[0][1] + prices[0] * sold[0][2],
             f"Gives the revenue from {goods[0].lower()} at all three branches."),
            (answer - prices[2] * units[2], f"Leaves out the {goods[2].lower()}."),
            (answer - prices[0] * units[0], f"Leaves out the {goods[0].lower()}."),
            (sum(p * sum(r) for p, r in zip(prices, sold)), "Gives the revenue of all three branches together."),
            (F(sum(p * sum(r) for p, r in zip(prices, sold)), 3), "Gives the average revenue of the three branches."),
        ],
        working=(f"Revenue = {' + '.join(f'{u} × {p}' for u, p in zip(units, prices))} = "
                 f"{' + '.join(num(u * p) for u, p in zip(units, prices))} = {m(answer)}."),
    )


@template("greatest_growth", TOPIC, "Medium", "Which row grew by the greatest percent")
def greatest_growth(rng, d):
    before = rng.sample(range(40, 900, 20), 5)
    growth = rng.sample(range(5, 65, 5), 5)
    if any(b * g % 100 for b, g in zip(before, growth)):
        return None
    rises = [b * g // 100 for b, g in zip(before, growth)]
    after = [b + r for b, r in zip(before, rises)]
    best = growth.index(max(growth))
    # The largest rise in number and the largest final figure must both belong to other rows.
    if rises.index(max(rises)) == best or after.index(max(after)) == best or rises.count(max(rises)) > 1:
        return None
    d.fix(before=before, after=after)
    what, names = d.pick([("members of five sports clubs", ("Archery", "Badminton", "Climbing", "Rowing", "Tennis")),
                          ("visitors, in thousands, to five museums", ("Harbour", "Railway", "Science", "Textile", "Maritime")),
                          ("students on five evening courses", ("Pottery", "Cookery", "Spanish", "Drawing", "First aid")),
                          ("tonnes of waste recycled by five towns", d.pick([C.TOWNS[:5], C.TOWNS[5:]]))])

    def why(i):
        text = f"{names[i]} grew by {rises[i]} on {before[i]}, which is only {growth[i]}%"
        if rises[i] == max(rises):
            return text + ", although its rise in number is the largest."
        if after[i] == max(after):
            return text + ", although its final figure is the largest."
        return text + "."

    return Raw(
        stem=[f"The table shows the number of {what} in two years.",
              grid("Name", ["Year 1", "Year 2"], names, zip(before, after)),
              "Which of them had the greatest percent increase from Year 1 to Year 2?"],
        answer=names[best], kind="text",
        wrong=[(names[i], why(i)) for i in range(5) if i != best],
        working=(f"Divide each rise by the Year 1 figure. {names[best]}: {rises[best]} ÷ {before[best]} × 100 = "
                 f"{growth[best]}%. The next highest is {sorted(growth)[-2]}%."),
    )


@template("index_value", TOPIC, "Medium", "Actual amount, from an index number and one known year")
def index_value(rng, d):
    index = [100]
    for _ in range(4):
        index.append(index[-1] + rng.choice([-1, 1, 1, 1]) * rng.randrange(3, 19))
    known, asked = rng.sample(range(1, 5), 2)
    unit = rng.choice([20, 25, 30, 40, 50, 60, 80, 120])
    if len(set(index)) < 5 or min(index) < 85:
        return None
    amount, answer = unit * index[known], unit * index[asked]
    d.fix(index=index, known=known, asked=asked, amount=amount)
    what, measure = d.pick([("steel output of a mill", "tonnes"), ("electricity use of a factory", "units"),
                            ("water supplied to a town", "tankers"), ("grain harvest of a region", "tonnes")])
    years = [f"Year {i + 1}" for i in range(5)]
    return Raw(
        stem=[f"The table shows an index of the {what}, with Year 1 = 100.",
              grid("Year", ["Index"], years, [[i] for i in index]),
              f"In {years[known]} the actual figure was {num(amount)} {measure}. What was it in {years[asked]}?"],
        answer=answer, kind="int", unit=measure,
        wrong=[
            (amount * F(index[asked], 100), f"Treats {years[known]} as the base year, with an index of 100."),
            (unit * 100, "Gives the figure for Year 1."),
            (amount * F(index[known], index[asked]), "Uses the two index numbers the wrong way round."),
            (amount + index[asked] - index[known], f"Adds the difference in index points to the number of {measure}."),
            (amount * (1 + F(index[asked] - index[known], 100)),
             f"Treats the change in index points as a percent of the {years[known]} figure."),
            (amount * F(index[known], 100), f"Multiplies the {years[known]} figure by its own index number."),
        ],
        working=(f"One index point stands for {num(amount)} ÷ {index[known]} = {unit} {measure}. "
                 f"{years[asked]} = {index[asked]} × {unit} = {num(answer)} {measure}."),
    )


@template("index_ratio", TOPIC, "Hard", "Change in output per worker, from two index numbers")
def index_ratio(rng, d):
    workers = [100] + [rng.randrange(80, 141) for _ in range(3)]
    output = [100] + [rng.randrange(90, 201) for _ in range(3)]
    last = rng.randrange(1, 4)
    change = (F(output[last], workers[last]) - 1) * 100
    if workers[last] == 100 or change == 0 or not decimals_ok(change, 1) or abs(change) < 4:
        return None
    d.fix(workers=workers, output=output, last=last)
    top, bottom, each = d.pick([("Output", "Workers", "output per worker"),
                                ("Patients seen", "Doctors", "the number of patients seen per doctor"),
                                ("Deliveries", "Drivers", "the number of deliveries per driver"),
                                ("Passengers", "Trains run", "the number of passengers per train run")])
    o, w = output[last], workers[last]
    return Raw(
        stem=["The table shows two index numbers for an organisation. Both are set to 100 in Year 1.",
              grid("Index", ["Year 1", "Year 2", "Year 3", "Year 4"], [top, bottom], [output, workers]),
              f"What was the overall percent change in {each} from Year 1 to Year {last + 1}?"],
        answer=change, kind="change",
        wrong=[
            (o - w, "Subtracts one index number from the other instead of dividing."),
            (o - 100, f"Gives the change in the index for {top.lower()} only."),
            (w - 100, f"Gives the change in the index for {bottom.lower()} only."),
            ((F(w, o) - 1) * 100, "Divides the two index numbers the wrong way round."),
            (F(o * w, 100) - 100, "Multiplies the two index numbers instead of dividing."),
            (o + w - 200, "Adds the two percent changes."),
            (-change, "Gets the size right but the direction wrong."),
        ],
        working=(f"In Year {last + 1}, {each} was {o} ÷ {w} = {num(F(o, w))} times the Year 1 figure. "
                 f"Change = ({num(F(o, w))} − 1) × 100 = {num(change)}, which is "
                 f"{'an increase' if change > 0 else 'a decrease'} of {num(abs(change))}%."),
    )


@template("combined_rate", TOPIC, "Hard", "Overall percentage, from group sizes and a rate for each group")
def combined_rate(rng, d):
    sizes = [rng.randrange(20, 260, 20) for _ in range(4)]
    rates = [rng.randrange(5, 85, 5) for _ in range(4)]
    counts = [F(s * r, 100) for s, r in zip(sizes, rates)]
    overall = sum(counts) / sum(sizes) * 100
    if any(not is_int(c) for c in counts) or not decimals_ok(overall, 1) or len(set(sizes)) < 4 or len(set(rates)) < 4 \
            or abs(overall - F(sum(rates), 4)) < 1:
        return None
    d.fix(sizes=sizes, rates=rates)
    group, who, does = d.pick([("Site", "employees", "cycle to work"), ("School", "pupils", "learn an instrument"),
                               ("Clinic", "patients", "book online"), ("Hotel", "guests", "order breakfast")])
    names = d.pick([("East", "West", "North", "South"), ("Alder", "Birch", "Cedar", "Hazel")])
    big = sizes.index(max(sizes))
    return Raw(
        stem=[f"The first table shows the number of {who} at four sites. The second shows the percent of them who {does}.",
              grid(group, [cap(who)], names, [[s] for s in sizes]),
              grid(group, [f"{cap(does)} (%)"], names, [[r] for r in rates]),
              f"What percent of all the {who} at the four sites {does}?"],
        answer=overall, kind="pct", top=100,
        wrong=[
            (F(sum(rates), 4), "Averages the four percentages without weighting them by group size."),
            (rates[big], f"Uses only {names[big]}, the largest group."),
            (F(rates[0] + rates[-1], 2), "Averages only the first and last percentages in the table."),
            (F(max(rates) + min(rates), 2), "Takes the middle of the highest and lowest percentages."),
            (100 - overall, f"Gives the percent who do not {does}."),
            (sum(counts) / (sum(sizes) - min(sizes)) * 100, "Leaves the smallest group out of the total."),
            (sum(F(s * r, 100) for s, r in zip(sizes, reversed(rates))) / sum(sizes) * 100,
             "Matches the percentages with the wrong groups."),
        ],
        working=(f"Number who {does}: {' + '.join(f'{num(s)} × {r} ÷ 100' for s, r in zip(sizes, rates))} = "
                 f"{num(sum(counts))}. All {who} = {' + '.join(map(num, sizes))} = {num(sum(sizes))}. "
                 f"Percent = {num(sum(counts))} ÷ {num(sum(sizes))} × 100 = {num(overall)}%."),
    )
