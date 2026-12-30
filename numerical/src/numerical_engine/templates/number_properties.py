from fractions import Fraction as F
from math import gcd, lcm

from ..drafting import Raw, template
from ..text import join_and, num


@template("count_multiples", "Number properties", "Easy", "How many multiples lie in a range")
def count_multiples(rng, d):
    k = rng.choice([3, 4, 6, 7, 8, 9, 11, 12])
    a = rng.randrange(13, 80)
    b = a + rng.randrange(60, 300)
    if a % k and b % k:        # one end must be a multiple, so that counting the ends matters
        return None
    d.fix(k=k, a=a, b=b)
    upto, before = b // k, (a - 1) // k
    return Raw(
        stem=[d.pick([f"How many multiples of {k} are there from {a} to {b}, inclusive?",
                      f"Every locker whose number is a multiple of {k} is painted blue. How many blue lockers are there among "
                      f"lockers {a} to {b}, including both?",
                      f"A production line is checked after every {k} items, counting from the first item made. How many checks "
                      f"follow items numbered from {a} to {b}, inclusive?"])],
        answer=upto - before, kind="int",
        wrong=[
            ((b - a) // k, "Divides the length of the range and leaves out the multiple at one end."),
            (upto, "Counts multiples up to the upper limit and ignores the lower limit."),
            (upto + before, f"Adds the multiples below {a} instead of taking them away."),
            (upto - before + 1, "Adds 1 to a count that already includes both ends."),
            (b - a + 1, "Counts every whole number in the range."),
            (before, f"Gives only the multiples below {a}."),
            (upto - before - 2, "Leaves out the multiples nearest to both ends."),
        ],
        working=(f"There are {upto} multiples of {k} up to {b}, and {before} of them are below {a}. "
                 f"Number in the range = {upto} − {before} = {upto - before}."),
    )


@template("lcm_schedule", "Number properties", "Medium", "When three repeating events next fall on the same day")
def lcm_schedule(rng, d):
    a, b, c = sorted(rng.sample(range(3, 31), 3))
    days = lcm(a, b, c)
    if days == a * b * c or days == c or days > 900:
        return None
    d.fix(a=a, b=b, c=c)
    return Raw(
        stem=[d.pick([
            f"Three machines in a factory are serviced every {a}, {b} and {c} days respectively. All three were serviced "
            f"today. In how many days will all three next be serviced on the same day?",
            f"Three ships return to the same port every {a}, {b} and {c} days respectively. All three are in port today. In "
            f"how many days will all three next be in port on the same day?",
            f"A gardener waters the ferns every {a} days, the palms every {b} days and the cacti every {c} days. All three "
            f"were watered today. In how many days will all three next be watered on the same day?"])],
        answer=days, kind="int", unit="days",
        wrong=[
            (a * b * c, "Multiplies the three intervals instead of finding their least common multiple."),
            (a + b + c, "Adds the three intervals."),
            (lcm(a, b), "Finds the common multiple of the first two intervals only."),
            (lcm(b, c), "Finds the common multiple of the last two intervals only."),
            (lcm(a, c), "Finds the common multiple of the first and last intervals only."),
            (gcd(a, b, c), "Finds the greatest common factor instead."),
            (2 * days, "Gives the second time it happens instead of the first."),
        ],
        working=(f"The answer is the least common multiple of {a}, {b} and {c}, the smallest number that all three "
                 f"divide exactly. That is {days}: {days} ÷ {a} = {days // a}, {days} ÷ {b} = {days // b} and "
                 f"{days} ÷ {c} = {days // c}. So the answer is {days} days."),
    )


@template("sum_range", "Number properties", "Medium", "Sum of consecutive whole numbers")
def sum_range(rng, d):
    a = rng.randrange(11, 70)
    b = a + rng.randrange(20, 60)
    d.fix(a=a, b=b)
    n = b - a + 1
    total = F(n * (a + b), 2)
    return Raw(
        stem=[d.pick([f"What is the sum of all the integers from {a} to {b}, inclusive?",
                      f"A saver puts aside {a} coins in the first week and one more coin each week than the week before, up to "
                      f"{b} coins in the last week. How many coins is that in total?",
                      f"The rows of a stadium stand have {a} seats, then one more seat in each row than in the row before, up "
                      f"to {b} seats in the last row. How many seats are there in all?"])],
        answer=total, kind="int",
        wrong=[
            (F((n - 1) * (a + b), 2), f"Counts {n - 1} integers instead of {n}."),
            (n * (a + b), "Forgets to divide by 2."),
            (F(b * (b + 1), 2), f"Adds from 1 to {b} and forgets to take away the integers below {a}."),
            (total - a, f"Leaves out {a} itself."),
            (total - b, f"Leaves out {b} itself."),
            (total - a - b, f"Leaves out both {a} and {b}."),
            (F((n + 1) * (a + b), 2), f"Counts {n + 1} integers instead of {n}."),
        ],
        working=(f"Number of integers = {b} − {a} + 1 = {n}. Their average = ({a} + {b}) ÷ 2 = {num(F(a + b, 2))}. "
                 f"Sum = {n} × {num(F(a + b, 2))} = {num(total)}."),
    )


@template("factorial_zeros", "Number properties", "Hard", "Zeros at the end of a factorial")
def factorial_zeros(rng, d):
    n = rng.randrange(26, 1000)
    d.fix(n=n)
    powers = [p for p in (5, 25, 125, 625) if p <= n]
    counts = [n // p for p in powers]
    zeros = sum(counts)
    twos = sum(n // 2**i for i in range(1, 11))
    return Raw(
        stem=[f"How many zeros are there at the end of the number {n}! (the product of all the integers from 1 to "
              f"{n})?"],
        answer=zeros, kind="int",
        wrong=[
            (n // 5, "Counts the multiples of 5 but misses the extra factors of 5 in multiples of 25."),
            (n // 10, "Counts the multiples of 10 only."),
            (n // 5 + n // 10, "Adds the multiples of 5 and the multiples of 10."),
            (n // 5 + n // 25, "Stops at multiples of 25 and misses the extra factor of 5 in multiples of 125."),
            (twos, "Counts factors of 2 instead of factors of 5."),
            (n // 2, "Counts the even numbers."),
        ],
        working=(f"Each zero needs a factor of 10, which is 2 × 5, and factors of 5 are scarcer than factors of 2. "
                 f"The numbers of multiples of {join_and(powers)} up to {n} are {join_and(counts)}. "
                 f"Factors of 5 = {' + '.join(map(str, counts))} = {zeros}, so there are {zeros} zeros."),
    )
