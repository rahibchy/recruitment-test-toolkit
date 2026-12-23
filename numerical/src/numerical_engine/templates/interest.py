from fractions import Fraction as F

from ..drafting import Raw, template
from ..text import is_int, num


@template("simple_interest_rate", "Interest", "Easy", "Annual rate, from the amount repaid at simple interest")
def simple_interest_rate(rng, d):
    loan = rng.choice([2, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40]) * 1000
    rate = rng.choice([F(4), F(5), F(6), F(15, 2), F(8), F(9), F(10), F(12)])
    years = rng.choice([2, 3, 4, 5])
    interest = loan * rate * years / 100
    repaid = loan + interest
    if not is_int(repaid):
        return None
    d.fix(loan=loan, repaid=repaid, years=years)
    m = d.money
    return Raw(
        stem=[f"A small business borrowed {m(loan)} at simple interest and repaid {m(repaid)} in total after {years} "
              f"years. What was the annual rate of interest?"],
        answer=rate, kind="pct",
        wrong=[
            (interest / loan * 100, "Forgets to divide by the number of years."),
            (interest / (repaid * years) * 100, "Divides by the amount repaid instead of the amount borrowed."),
            (repaid / (loan * years) * 100, "Uses the total repaid instead of the interest."),
            (interest / (loan * (years + 1)) * 100, "Counts one year too many."),
            (interest / (loan * (years - 1)) * 100, "Counts one year too few."),
        ],
        working=(f"Interest = {m(repaid)} − {m(loan)} = {m(interest)}. Interest per year = {m(interest)} ÷ {years} = "
                 f"{m(interest / years)}. Rate = {num(interest / years)} ÷ {num(loan)} × 100 = {num(rate)}%."),
    )


@template("ci_minus_si", "Interest", "Medium", "Gap between compound and simple interest over two years")
def ci_minus_si(rng, d):
    deposit = rng.randrange(500, 20001, 100)
    percent = rng.randrange(3, 16)
    r = F(percent, 100)
    gap = deposit * r * r
    simple = 2 * deposit * r
    if not is_int(gap) or not is_int(simple):
        return None
    compound = simple + gap
    d.fix(deposit=deposit, percent=percent)
    m = d.money
    return Raw(
        stem=[f"{m(deposit)} is deposited for 2 years at {percent}% per year. How much more interest is earned if the "
              f"interest is compounded annually than if it is simple interest?"],
        answer=gap, kind="money",
        wrong=[
            (deposit * r, "Gives one year's simple interest."),
            (simple, "Gives the simple interest for two years."),
            (compound, "Gives the compound interest for two years."),
            (2 * gap, "Counts the interest on the first year's interest twice."),
            (gap * (3 + r), "Gives the difference after three years instead of two."),
            (gap / 4, "Gives the difference for one year compounded every six months."),
        ],
        working=(f"Simple interest = 2 × {num(deposit)} × {num(r)} = {m(simple)}. "
                 f"Compound interest = {num(deposit)} × {num(1 + r)} × {num(1 + r)} − {num(deposit)} = {m(compound)}. "
                 f"Difference = {m(compound)} − {m(simple)} = {m(gap)}."),
    )


@template("half_yearly_compound", "Interest", "Hard", "Amount after a year compounded every six months")
def half_yearly_compound(rng, d):
    invested = rng.randrange(1000, 20001, 100)
    percent = rng.choice([4, 6, 8, 10, 12, 14, 16])
    half, full = F(percent, 200), F(percent, 100)
    amount = invested * (1 + half) ** 2
    if not is_int(amount):
        return None
    d.fix(invested=invested, percent=percent)
    m = d.money
    return Raw(
        stem=[f"{m(invested)} is invested for one year at {percent}% per year, compounded every six months. What is "
              f"the amount at the end of the year?"],
        answer=amount, kind="money",
        wrong=[
            (invested * (1 + full), "Uses simple interest for the year."),
            (invested * (1 + full) ** 2, "Applies the full annual rate in each six-month period."),
            (invested * (1 + half), "Compounds for only one six-month period."),
            (invested * (1 + 2 * full), "Adds the full annual rate twice."),
            (amount - invested, "Gives the interest instead of the final amount."),
        ],
        working=(f"Rate for six months = {percent} ÷ 2 = {percent // 2}%. "
                 f"Amount = {m(invested)} × {num(1 + half)} × {num(1 + half)} = {m(amount)}."),
    )
