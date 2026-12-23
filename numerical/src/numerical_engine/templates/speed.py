from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, template
from ..text import cap, decimals_ok, is_int, num

TOPIC = "Speed, time and distance"


def hours(t):
    return f"{num(t)} {'hour' if t == 1 else 'hours'}"


def two_towns(d):
    first = d.pick(C.TOWNS)
    return first, d.pick([t for t in C.TOWNS if t != first])


@template("meeting_time", TOPIC, "Easy", "When two vehicles driving towards each other meet")
def meeting_time(rng, d):
    v1, v2 = rng.randrange(30, 91, 5), rng.randrange(30, 91, 5)
    km = rng.randrange(50, 601, 10)
    t = F(km, v1 + v2)
    if v1 == v2 or not (decimals_ok(t, 1) or is_int(4 * t)):
        return None
    d.fix(v1=v1, v2=v2, km=km)
    a, b = two_towns(d)
    return Raw(
        stem=[f"A bus leaves {a} for {b}, {km} km away, at {v1} km/h. At the same time, a truck leaves {b} for {a} on "
              f"the same road at {v2} km/h. If both speeds stay constant, after how many hours will they meet?"],
        answer=t, kind="num", unit="hours",
        wrong=[
            (F(km, abs(v1 - v2)), "Subtracts the speeds instead of adding them."),
            (F(km, v1), "Uses only the bus's speed."),
            (F(km, v2), "Uses only the truck's speed."),
            (2 * t, "Divides by the average of the two speeds instead of their sum."),
            (t / 2, "Halves the time, as if each vehicle covered half the road at the combined speed."),
        ],
        working=(f"The gap closes at {v1} + {v2} = {v1 + v2} km/h. "
                 f"Time = {km} ÷ {v1 + v2} = {hours(t)}."),
    )


@template("avg_speed_round_trip", TOPIC, "Medium", "Average speed of a there-and-back trip")
def avg_speed_round_trip(rng, d):
    v1, v2 = rng.randrange(40, 101, 5), rng.randrange(40, 101, 5)
    avg = F(2 * v1 * v2, v1 + v2)
    km = rng.randrange(40, 351, 10)
    total = F(km, v1) + F(km, v2)
    if v1 == v2 or not decimals_ok(avg, 1) or not decimals_ok(total, 2):
        return None
    d.fix(v1=v1, v2=v2, km=km)
    a, b = two_towns(d)
    return Raw(
        stem=[f"{cap(d.pick(C.VEHICLES))} travels {km} km from {a} to {b} at an average speed of {v1} km/h and returns "
              f"along the same route at an average speed of {v2} km/h. What is its average speed for the whole trip?"],
        answer=avg, kind="num", unit="km/h",
        wrong=[
            (F(v1 + v2, 2), "Takes the simple mean of the two speeds."),
            (avg / 2, "Uses the one-way distance with the time for both legs."),
            (v1 + v2, "Adds the two speeds."),
            (2 * v1, "Divides the total distance by the time of the first leg only."),
            (2 * v2, "Divides the total distance by the time of the second leg only."),
        ],
        working=(f"Total distance = 2 × {km} = {2 * km} km. "
                 f"Total time = {km} ÷ {v1} + {km} ÷ {v2} = {hours(total)}. "
                 f"Average speed = {2 * km} ÷ {num(total)} = {num(avg)} km/h."),
    )


@template("speed_needed", TOPIC, "Hard", "Speed needed on the second half to reach a target average")
def speed_needed(rng, d):
    v1 = rng.randrange(20, 91, 5)
    v2 = rng.randrange(v1 + 5, 126, 5)
    target = F(2 * v1 * v2, v1 + v2)
    km = rng.randrange(60, 601, 20)
    half = km // 2
    if not is_int(target) or not decimals_ok(km / target, 2) or not decimals_ok(F(half, v1), 2):
        return None
    d.fix(km=km, v1=v1, target=target)
    left = km / target - F(half, v1)
    return Raw(
        stem=[f"{cap(d.pick(C.VEHICLES))} must cover {km} km at an average speed of {target} km/h for the whole "
              f"journey. It covers the first {half} km at an average speed of {v1} km/h. At what average speed must it "
              f"cover the remaining {half} km?"],
        answer=v2, kind="num", unit="km/h",
        wrong=[
            (2 * target - v1, "Treats the overall average as the simple mean of the two speeds."),
            (target, "Assumes that the second half needs only the overall average speed."),
            (2 * target, "Doubles the target average speed."),
            (v1 + target, "Adds the first speed to the target average."),
        ],
        working=(f"Time allowed = {km} ÷ {target} = {hours(km / target)}. "
                 f"Time used = {half} ÷ {v1} = {hours(F(half, v1))}. "
                 f"Time left = {num(km / target)} − {num(F(half, v1))} = {hours(left)}. "
                 f"Speed needed = {half} ÷ {num(left)} = {v2} km/h."),
    )
