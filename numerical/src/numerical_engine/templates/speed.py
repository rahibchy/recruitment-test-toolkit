from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, Table, template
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
            (F(km, 2 * max(v1, v2)), "Takes both vehicles to travel at the faster speed."),
            (F(km, 2 * min(v1, v2)), "Takes both vehicles to travel at the slower speed."),
        ],
        working=(f"The gap closes at {v1} + {v2} = {v1 + v2} km/h. "
                 f"Time = {km} ÷ {v1 + v2} = {hours(t)}."),
    )


# speeds out and back whose average for the trip has one decimal place at most
RETURNS = [(a, b) for a in range(30, 121) for b in range(30, 121) if a != b and decimals_ok(F(2 * a * b, a + b), 1)]


@template("avg_speed_round_trip", TOPIC, "Medium", "Average speed of a there-and-back trip")
def avg_speed_round_trip(rng, d):
    v1, v2 = rng.choice(RETURNS)
    avg = F(2 * v1 * v2, v1 + v2)
    km = rng.randrange(40, 351, 10)
    total = F(km, v1) + F(km, v2)
    if not decimals_ok(total, 2):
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
            (min(v1, v2), "Gives the slower of the two speeds."),
            (max(v1, v2), "Gives the faster of the two speeds."),
        ],
        working=(f"Total distance = 2 × {km} = {2 * km} km. "
                 f"Total time = {km} ÷ {v1} + {km} ÷ {v2} = {hours(total)}. "
                 f"Average speed = {2 * km} ÷ {num(total)} = {num(avg)} km/h."),
    )


# speeds on two equal halves that give a whole-number average for the journey
HALVES = [(a, b) for a in range(20, 91) for b in range(a + 4, 126) if 2 * a * b % (a + b) == 0]


@template("speed_needed", TOPIC, "Hard", "Speed needed on the second half to reach a target average")
def speed_needed(rng, d):
    v1, v2 = rng.choice(HALVES)
    target = F(2 * v1 * v2, v1 + v2)
    km = rng.randrange(60, 601, 10)
    half = km // 2
    if v2 % 10 == 0 and rng.random() < 0.7:         # else most answers would be round numbers
        return None
    if not decimals_ok(km / target, 2) or not decimals_ok(F(half, v1), 2):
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
            (F(v1 + target, 2), "Takes the average of the first speed and the target."),
        ],
        working=(f"Time allowed = {km} ÷ {target} = {hours(km / target)}. "
                 f"Time used = {half} ÷ {v1} = {hours(F(half, v1))}. "
                 f"Time left = {num(km / target)} − {num(F(half, v1))} = {hours(left)}. "
                 f"Speed needed = {half} ÷ {num(left)} = {v2} km/h."),
    )


def clock(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


@template("timetable_speed", TOPIC, "Medium", "Average speed between two stops, read from a timetable")
def timetable_speed(rng, d):
    times, km = [rng.randrange(360, 900, 5)], [0]
    usual = rng.randrange(50, 121)
    for _ in range(3):
        minutes = rng.randrange(10, 75, 5)
        times.append(times[-1] + minutes)
        km.append(km[-1] + minutes * rng.randrange(usual - 20, usual + 21) // 60)
    i, j = rng.choice([(0, 2), (1, 2), (1, 3), (2, 3)])
    took, gone = times[j] - times[i], km[j] - km[i]
    speed = F(gone * 60, took)
    if not is_int(speed) or not 40 <= speed <= 140 or took == 60:
        return None
    d.fix(times=times, km=km, i=i, j=j)
    first = d.pick(range(len(C.TOWNS)))
    stops = [C.TOWNS[(first + n) % len(C.TOWNS)] for n in range(4)]
    vehicle = d.pick(["train", "coach"]) if speed <= 90 else "train"
    return Raw(
        stem=[f"The table shows when a {vehicle} passes four towns, and how far each one is from {stops[0]}.",
              Table([["Town", "Time", "Distance (km)"]] + [[s, clock(t), str(k)] for s, t, k in zip(stops, times, km)]),
              f"What is the {vehicle}'s average speed from {stops[i]} to {stops[j]}?"],
        answer=speed, kind="num", unit="km/h",
        wrong=[
            (F(km[j] * 60, took), f"Uses the distance from {stops[0]} instead of from {stops[i]}."),
            (F(km[3] * 60, times[3] - times[0]), "Gives the average speed for the whole route."),
            (F(gone * 100, times[j] // 60 * 100 + times[j] % 60 - times[i] // 60 * 100 - times[i] % 60),
             "Subtracts the times as if an hour had 100 minutes."),
            (gone, "Gives the distance in km, as if the journey took one hour."),
            (took, "Gives the time in minutes instead of the speed."),
            (F(took * 60, gone), "Divides the time by the distance instead of the distance by the time."),
            (F(gone * 60, times[j] - times[0]), f"Uses the time from {stops[0]} instead of from {stops[i]}."),
        ],
        working=(f"Distance = {km[j]} − {km[i]} = {gone} km. From {clock(times[i])} to {clock(times[j])} is {took} minutes. "
                 f"Average speed = {gone} ÷ {took} × 60 = {num(speed)} km/h."),
    )
