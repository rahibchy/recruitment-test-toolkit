from fractions import Fraction as F

from .. import contexts as C
from ..drafting import Raw, Table, template
from ..text import decimals_ok, is_int, num


@template("average_new_value", "Averages", "Easy", "Value that moved an average to a new level")
def average_new_value(rng, d):
    n = rng.choice([4, 5, 6, 7, 8, 9, 11])
    old = rng.randrange(600, 4001, 50)
    new = old + rng.choice([-60, -50, -40, -30, -20, -10, 10, 20, 30, 40, 50, 60, 80, 100])
    last = (n + 1) * new - n * old
    if last <= 0:
        return None
    d.fix(n=n, old=old, new=new)
    m = d.money
    return Raw(
        stem=[f"Over {n} days, the average daily sales of {d.pick(C.SHOPS)} were {m(old)}. After one more day of "
              f"sales, the average over all {n + 1} days became {m(new)}. What were the sales on the last day?"],
        answer=last, kind="money",
        wrong=[
            (new, "Gives the new average instead of the last day's sales."),
            (2 * new - old, "Treats the new average as halfway between the old average and the last day."),
            (n * new - (n - 1) * old, f"Uses {n - 1} and {n} days instead of {n} and {n + 1}."),
            ((n + 2) * new - (n + 1) * old, f"Uses {n + 1} and {n + 2} days instead of {n} and {n + 1}."),
            ((n + 1) * old - n * new, "Swaps the old and new averages."),
        ],
        working=(f"Total for {n + 1} days = {n + 1} × {m(new)} = {m((n + 1) * new)}. "
                 f"Total for the first {n} days = {n} × {m(old)} = {m(n * old)}. "
                 f"Last day = {m((n + 1) * new)} − {m(n * old)} = {m(last)}."),
    )


@template("weighted_average", "Averages", "Medium", "Average of two groups of different sizes")
def weighted_average(rng, d):
    n1, n2 = rng.choice([10, 12, 15, 20, 24, 30, 36, 40]), rng.choice([8, 10, 16, 20, 25, 30, 45])
    a1, a2 = rng.randrange(2400, 7001, 100), rng.randrange(2400, 7001, 100)
    total = n1 * a1 + n2 * a2
    avg = F(total, n1 + n2)
    if n1 == n2 or a1 == a2 or not is_int(avg / 10):
        return None
    d.fix(n1=n1, a1=a1, n2=n2, a2=a2)
    m = d.money
    o1, o2 = d.pick([("Riverton", "Lakeside"), ("Eastport", "Westbrook"), ("Millbrook", "Oakhurst")])
    larger, smaller = (a1, a2) if n1 > n2 else (a2, a1)
    return Raw(
        stem=[f"A company has {n1} employees in its {o1} office with an average monthly salary of {m(a1)}, and "
              f"{n2} employees in its {o2} office with an average monthly salary of {m(a2)}. What is the average "
              f"monthly salary of all {n1 + n2} employees?"],
        answer=avg, kind="money",
        wrong=[
            (F(a1 + a2, 2), "Averages the two averages without weighting them by office size."),
            (F(n2 * a1 + n1 * a2, n1 + n2), "Swaps the sizes of the two offices."),
            (larger, "Uses only the larger office's average."),
            (smaller, "Uses only the smaller office's average."),
            (F(total, max(n1, n2)), "Divides the total pay by the size of the larger office only."),
            (F(n1 * a1, n1 + n2), f"Leaves out the pay of the {o2} office."),
            (a1 + a2, "Adds the two averages."),
        ],
        working=(f"Total pay = {n1} × {m(a1)} + {n2} × {m(a2)} = {m(total)}. "
                 f"Average = {m(total)} ÷ {n1 + n2} = {m(avg)}."),
    )


@template("weighted_average_reverse", "Averages", "Hard", "Size of one group, from the group averages and the overall average")
def weighted_average_reverse(rng, d):
    staff = rng.choice([30, 40, 48, 50, 60, 80, 100])
    a1 = rng.choice([40, 45, 50, 55, 60])
    a2 = a1 - rng.choice([5, 10, 15, 20])
    avg = rng.randrange(a2 + 1, a1)
    extra = staff * (avg - a2)
    n1 = F(extra, a1 - a2)
    if not is_int(n1) or n1 * 2 == staff:
        return None
    d.fix(staff=staff, a1=a1, a2=a2, avg=avg)
    firm = d.pick(["A courier company", "An online grocery service", "A parcel company", "A food delivery company"])
    return Raw(
        stem=[f"{firm} has {staff} delivery staff on two shifts. Morning-shift staff complete an average of {a1} "
              f"deliveries a week and evening-shift staff an average of {a2}. If the average for all {staff} staff "
              f"is {avg}, how many staff work the morning shift?"],
        answer=n1, kind="int",
        wrong=[
            (staff - n1, "Gives the number on the evening shift."),
            (F(staff, 2), "Assumes that the two shifts are the same size."),
            (2 * n1 - staff, "Gives how many more staff work mornings than evenings."),
            (F(extra, avg), "Divides by the overall average instead of the gap between the two shift averages."),
            (F(extra, a1), "Divides by the morning average instead of the gap between the two shift averages."),
            (extra, "Stops at the number of extra deliveries."),
        ],
        working=(f"If everyone matched the evening average, the total would be {staff} × {a2} = {num(staff * a2)} "
                 f"deliveries. The actual total is higher by {staff} × {avg} − {num(staff * a2)} = {num(extra)}. "
                 f"Each person on the morning shift accounts for {a1} − {a2} = {a1 - a2} of these, so the morning "
                 f"shift has {num(extra)} ÷ {a1 - a2} = {num(n1)} staff."),
    )


@template("frequency_mean", "Averages", "Medium", "Mean score, from a table of how many people gave each score")
def frequency_mean(rng, d):
    for _ in range(100):                   # few sets of numbers give a mean with one decimal place
        counts = [rng.randrange(2, 40) for _ in range(5)]
        people, points = sum(counts), sum((i + 1) * c for i, c in enumerate(counts))
        mean = F(points, people)
        if decimals_ok(mean, 1) and not is_int(mean):
            break
    else:
        return None
    d.fix(counts=counts)
    who, what = d.pick([("guests", "a hotel"), ("customers", "a delivery service"), ("readers", "a new magazine"),
                        ("passengers", "a night train"), ("trainees", "a first-aid course")])
    top = counts.index(max(counts)) + 1
    return Raw(
        stem=[f"The table shows how many {who} gave each score to {what}.",
              Table([["Score", f"Number of {who}"]] + [[str(i + 1), str(c)] for i, c in enumerate(counts)]),
              "What was the mean score?"],
        answer=mean, kind="num",
        wrong=[
            (3, "Averages the scores 1 to 5 and ignores how many people gave each one."),
            (F(people, 5), "Divides the number of people by the number of different scores."),
            (F(points, 5), "Divides the total of all scores by 5 instead of by the number of people."),
            (top, "Gives the most common score, which is the mode."),
            (sorted(i + 1 for i, c in enumerate(counts) for _ in range(c))[people // 2], "Gives the median score."),
            (6 - mean, "Matches the scores with the numbers of people in reverse order."),
            (F(points - counts[0], people), f"Leaves out the points from the {who} who gave a score of 1."),
            (F(points, people - counts[0]), f"Leaves the {who} who gave a score of 1 out of the number of people."),
        ],
        working=(f"Total of all scores = {' + '.join(f'{i + 1} × {c}' for i, c in enumerate(counts))} = {points}. "
                 f"Number of {who} = {' + '.join(map(str, counts))} = {people}. Mean = {points} ÷ {people} = {num(mean)}."),
    )
