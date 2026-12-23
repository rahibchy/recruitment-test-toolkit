from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, Table, template
from ..text import cap, is_int, num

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
    who, job = d.pick([("workers", "packing an order"), ("painters", "painting a bridge"), ("volunteers", "clearing a beach"),
                       ("bricklayers", "building a wall"), ("clerks", "checking a pile of old records")])
    return Raw(
        stem=[f"{w1} {who} can finish {job} in {d1} days. Working at the same rate, how many days would {w2} {who} take "
              f"to finish the same job?"],
        answer=d2, kind="int", unit="days",
        wrong=[
            (F(d1 * w2, w1), f"Treats the days as directly proportional to the number of {who}."),
            (w1 * d1, "Stops at the total number of worker-days."),
            (d1 + (w1 - w2), f"Changes the days by the change in the number of {who}."),
            (d1 - (w1 - w2), f"Changes the days by the change in the number of {who}, in the wrong direction."),
        ],
        working=(f"The job takes {w1} × {d1} = {num(w1 * d1)} worker-days. "
                 f"With {w2} {who} it takes {num(w1 * d1)} ÷ {w2} = {num(d2)} days."),
    )


# hours alone for each of the two, where the joint time is a whole number
ALONE = [(a, b) for a in range(3, 121) for b in range(3, 181) if a != b and a * b % (a + b) == 0]


@template("joint_work", TOPIC, "Medium", "Time taken by two working together")
def joint_work(rng, d):
    a, b = rng.choice(ALONE)
    t = F(a * b, a + b)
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
            (t / 2, "Halves the joint time once more."),
            (min(a, b), "Gives the time of the faster one alone."),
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
            (F(a, 2), f"Halves the time that {w1} takes."),
        ],
        working=(f"In one hour {w2} completes 1/{t} − 1/{a} = {rest} of the job. "
                 f"Time alone = 1 ÷ ({rest}) = {num(b)} hours."),
    )


@template("shift_output", TOPIC, "Medium", "Time for three machines together, from a table of past output")
def shift_output(rng, d):
    rates, hours = rng.sample(range(12, 95), 3), rng.sample(range(2, 11), 3)
    time = rng.randrange(3, 25)
    made, order = [r * h for r, h in zip(rates, hours)], sum(rates) * time
    if order < 300 or sum(made) == order:
        return None
    d.fix(made=made, hours=hours, order=order)
    goods = d.pick(C.OUTPUTS)
    names = d.pick([("Machine 1", "Machine 2", "Machine 3"), ("Line A", "Line B", "Line C"), ("Team Red", "Team Blue", "Team Green")])
    fast = max(rates)
    return Raw(
        stem=[f"The table shows what three groups produced last week." if names[0].startswith("Team")
              else "The table shows what each part of a factory produced last week.",
              Table([["", f"{cap(goods)} made", "Hours worked"]] + [[n, num(v), str(h)] for n, v, h in zip(names, made, hours)]),
              f"If all three work at the same time and keep the same rates, how many hours will they need to make "
              f"{num(order)} {goods}?"],
        answer=time, kind="num", unit="hours",
        wrong=[
            (F(order * sum(hours), sum(made)), "Divides all the output by all the hours, which gives one average rate for a single worker."),
            (F(order * sum(hours), sum(made)) / 3, "Uses the average of all hours worked instead of adding the three hourly rates."),
            (F(order, fast), "Uses only the fastest rate."),
            (3 * time, "Takes the average of the three rates instead of their sum."),
            (F(order, sum(rates) - min(rates)), "Leaves out the slowest rate."),
            (F(order * max(hours), sum(made)), "Divides the total output by the longest number of hours to get the joint rate."),
            (F(time * sum(rates), sum(rates) + min(rates)), "Counts the slowest rate twice."),
        ],
        working=(f"Hourly rates: {', '.join(f'{num(v)} ÷ {h} = {r}' for v, h, r in zip(made, hours, rates))}. "
                 f"Together = {' + '.join(map(str, rates))} = {sum(rates)} an hour. "
                 f"Time = {num(order)} ÷ {sum(rates)} = {time} hours."),
    )
