from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, template
from ..text import is_int, num
from .statistics import split


@template("two_set_neither", "Sets", "Easy", "People outside two overlapping groups")
def two_set_neither(rng, d):
    n = rng.choice([200, 400, 500, 600, 800, 1000, 1200])
    a, b = rng.randrange(30, 80, 5), rng.randrange(20, 70, 5)
    both = rng.randrange(5, min(a, b), 5)
    either = a + b - both
    answer = F(n * (100 - either), 100)
    if either >= 100 or not is_int(answer):
        return None
    d.fix(n=n, a=a, b=b, both=both)
    s1, s2 = d.pick(C.SURVEYS)
    return Raw(
        stem=[f"In a survey of {n:,} of a company's customers, {a}% {s1}, {b}% {s2}, and {both}% do both. How many of the customers "
              f"surveyed do neither?"],
        answer=answer, kind="int",
        wrong=[
            (F(n * (100 - a - b), 100), "Forgets to add back those who do both."),
            (F(n * either, 100), "Gives the number who do at least one."),
            (F(n * both, 100), "Gives the number who do both."),
            (F(n * (100 - either + both), 100), "Adds back those who do both twice."),
            (F(n * (100 - max(a, b)), 100), "Takes away only the larger of the two groups."),
        ],
        working=(f"Customers who do at least one = {a} + {b} − {both} = {either}%. "
                 f"Customers who do neither = 100 − {either} = {100 - either}%. "
                 f"Number = {num(n)} × {100 - either} ÷ 100 = {num(answer)}."),
    )


@template("exactly_one", "Sets", "Medium", "People in exactly one of two groups")
def exactly_one(rng, d):
    n = rng.choice([60, 80, 100, 120, 150, 200])
    either = n - rng.randrange(5, n // 4)
    a = rng.randrange(either // 3, either - 5)
    b = rng.randrange(either - a + 3, either)
    both = a + b - either
    if both >= min(a, b):
        return None
    d.fix(n=n, a=a, b=b, neither=n - either)
    s1, s2 = d.pick(C.STAFF_ACTIVITIES)
    return Raw(
        stem=[f"Of {n} employees, {a} {s1}, {b} {s2} and {n - either} did neither. How many employees did exactly one "
              f"of the two?"],
        answer=either - both, kind="int",
        wrong=[
            (either, "Gives the number who did at least one."),
            (both, "Gives the number who did both."),
            (a - both, "Counts only those who did the first and not the second."),
            (b - both, "Counts only those who did the second and not the first."),
            (a + b, "Adds the two groups, which counts those who did both twice."),
            (n - both, "Takes away only those who did both, and so counts those who did neither."),
        ],
        working=(f"Employees who did at least one = {n} − {n - either} = {either}. "
                 f"Employees who did both = {a} + {b} − {either} = {both}. "
                 f"Exactly one = {either} − {both} = {either - both}."),
    )


@template("three_set_exactly_two", "Sets", "Hard", "People in exactly two of three groups")
def three_set_exactly_two(rng, d):
    n = rng.choice([100, 120, 150, 200, 240, 300])
    all3, two, neither = rng.randrange(3, 15), rng.randrange(10, 40), rng.randrange(5, 30)
    only = n - neither - two - all3
    if only < 30:
        return None
    one, pairs = split(rng, only, 3, 5), split(rng, two, 3, 1)
    a = one[0] + pairs[0] + pairs[1] + all3
    b = one[1] + pairs[0] + pairs[2] + all3
    c = one[2] + pairs[1] + pairs[2] + all3
    d.fix(n=n, a=a, b=b, c=c, all3=all3, neither=neither)
    s, any_ = a + b + c, n - neither
    who, x, y, z = d.pick(C.SURVEYS_OF_THREE)
    return Raw(
        stem=[f"In a survey of {n} {who}, {a} {x}, {b} {y} and {c} {z}. {all3} do all three and {neither} do none of them. "
              f"How many of the {who} do exactly two of the three?"],
        answer=two, kind="int",
        wrong=[
            (s - any_ - 3 * all3, "Takes away those who do all three three times instead of twice."),
            (s - n - 2 * all3, f"Forgets the {who} who do none of them."),
            (s - n, "Takes the number surveyed away from the sum of the groups and stops there."),
            (two + all3, "Gives the number who do at least two."),
            (s - any_, "Ignores those who do all three."),
        ],
        working=(f"Number who do at least one = {n} − {neither} = {any_}. The three groups add up to "
                 f"{a} + {b} + {c} = {s}. That sum counts each person who does two of them one extra time, and each "
                 f"person who does all three two extra times. "
                 f"Exactly two = {s} − {any_} − 2 × {all3} = {two}."),
    )
