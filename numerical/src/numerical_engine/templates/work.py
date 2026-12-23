from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, template
from ..text import decimals_ok, num

TOPIC = "Time and work"


@template("output_rate", TOPIC, "Easy", "Output in a different time at the same rate")
def output_rate(rng, d):
    h1, h2 = rng.randrange(2, 9), rng.randrange(2, 13)
    rate = rng.randrange(20, 301, 5)
    if h1 == h2:
        return None
    made = rate * h1
    d.fix(made=made, h1=h1, h2=h2)
    who, goods = d.pick(C.WORKERS)[0], d.pick(C.OUTPUTS)
    return Raw(
        stem=[f"{who} produces {made:,} {goods} in {h1} hours. Working at the same rate, how many {goods} does it "
              f"produce in {h2} hours?"],
        answer=rate * h2, kind="int",
        wrong=[
            (made * h2, "Multiplies the whole output by the new number of hours."),
            (rate, "Stops at the output per hour."),
            (F(made * h1, h2), "Uses the ratio of the hours the wrong way round."),
            (made + (h2 - h1), "Adds the difference in hours to the output."),
            (rate * (h2 - h1), "Gives only the extra output."),
        ],
        working=(f"Output per hour = {made:,} ÷ {h1} = {rate}. "
                 f"Output in {h2} hours = {h2} × {rate} = {rate * h2:,}."),
    )


@template("workers_days", TOPIC, "Easy", "Days needed when the number of workers changes")
def workers_days(rng, d):
    w1, w2, d1 = rng.randrange(3, 31), rng.randrange(2, 41), rng.randrange(4, 41)
    d2 = F(w1 * d1, w2)
    if w1 == w2 or d2.denominator != 1 or d2 < 2:
        return None
    d.fix(w1=w1, d1=d1, w2=w2)
    return Raw(
        stem=[f"{w1} workers can finish packing an order in {d1} days. Working at the same rate, how many days would "
              f"{w2} workers take to finish the same order?"],
        answer=d2, kind="int", unit="days",
        wrong=[
            (F(d1 * w2, w1), "Treats the days as directly proportional to the number of workers."),
            (w1 * d1, "Stops at the total number of worker-days."),
            (d1 + (w1 - w2), "Changes the days by the change in the number of workers."),
            (d1 - (w1 - w2), "Changes the days by the change in the number of workers, in the wrong direction."),
        ],
        working=(f"The order takes {w1} × {d1} = {num(w1 * d1)} worker-days. "
                 f"With {w2} workers it takes {num(w1 * d1)} ÷ {w2} = {num(d2)} days."),
    )


@template("joint_work", TOPIC, "Medium", "Time taken by two working together")
def joint_work(rng, d):
    a, b = rng.randrange(2, 61), rng.randrange(2, 91)
    t = F(a * b, a + b)
    if a == b or not decimals_ok(t, 1):
        return None
    d.fix(a=a, b=b)
    (w1, w2), goods = d.pick(C.WORKERS), d.pick(C.OUTPUTS)
    joint = F(1, a) + F(1, b)
    return Raw(
        stem=[f"Working alone, {w1} can complete an order of {goods} in {a} hours, and {w2} can complete the same "
              f"order in {b} hours. Working together at these rates, how many hours will they take to complete the "
              f"order?"],
        answer=t, kind="num", unit="hours",
        wrong=[
            (a + b, "Adds the two times."),
            (F(a + b, 2), "Takes the average of the two times."),
            (abs(a - b), "Subtracts one time from the other."),
            (F(min(a, b), 2), "Halves the faster time, as if both worked at the faster rate."),
            (F(max(a, b), 2), "Halves the slower time, as if both worked at the slower rate."),
        ],
        working=(f"In one hour they complete 1/{a} + 1/{b} = {joint} of the order. "
                 f"Time together = 1 ÷ ({joint}) = {num(t)} {'hour' if t == 1 else 'hours'}."),
    )


@template("work_find_one", TOPIC, "Hard", "One worker's time, from the joint time and the other's")
def work_find_one(rng, d):
    t = rng.randrange(2, 41)
    a = rng.randrange(t + 1, 5 * t + 1)
    b = F(a * t, a - t)
    if b.denominator != 1 or b > 240 or b == a:
        return None
    d.fix(a=a, t=t)
    w1, w2 = d.pick(C.WORKERS)
    rest = F(1, t) - F(1, a)
    return Raw(
        stem=[f"Working together, {w1} and {w2} can complete a job in {t} hours. {w1} alone takes {a} hours. How many "
              f"hours would {w2} take alone?"],
        answer=b, kind="num", unit="hours",
        wrong=[
            (a - t, "Subtracts one time from the other."),
            (a + t, "Adds the two times."),
            (2 * t, "Assumes that both work at the same rate."),
            (F(a * t, a + t), "Adds the two rates instead of subtracting them."),
            (2 * t - a, "Treats the joint time as the average of the two times."),
        ],
        working=(f"In one hour {w2} completes 1/{t} − 1/{a} = {rest} of the job. "
                 f"Time alone = 1 ÷ ({rest}) = {num(b)} hours."),
    )
