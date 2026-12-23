from fractions import Fraction as F
from math import comb, perm

from .. import contexts as C
from ..drafting import Raw, Table, template
from ..text import decimals_ok, num

TOPIC = "Permutation, combination, probability"


def ways(n, k, group):
    """The working for choosing k from a group of n."""
    if k == 1:
        return f"There are {n} ways to choose one of the {group}."
    top = " × ".join(str(n - i) for i in range(k))
    bottom = " × ".join(str(k - i) for i in range(k))
    return f"Ways to choose {k} of the {group} = ({top}) ÷ ({bottom}) = {comb(n, k)}."


@template("code_count", TOPIC, "Easy", "Number of possible codes when characters may repeat")
def code_count(rng, d):
    letters, k = rng.randrange(3, 11), rng.randrange(1, 4)        # letters to choose from, letter positions
    digits, n = rng.randrange(5, 11), rng.randrange(1, 3)         # the same for digits
    if k == 1 and n == 1:
        return None
    d.fix(letters=letters, k=k, digits=digits, n=n)
    total = letters**k * digits**n
    return Raw(
        stem=[f"A warehouse labels each shelf with a code made of {k} letter{'s' if k > 1 else ''} from A to "
              f"{'ABCDEFGHIJ'[letters - 1]}, followed by {n} digit{'s' if n > 1 else ''} from 0 to {digits - 1}. "
              f"Letters and digits may repeat. How many different codes are possible?"],
        answer=total, kind="int",
        wrong=[
            (k * letters + n * digits, "Adds the numbers of choices instead of multiplying them."),
            (perm(letters, k) * perm(digits, n), "Does not allow letters or digits to repeat."),
            (comb(letters, k) * digits**n, "Ignores the order of the letters and does not let them repeat."),
            (2 * total, "Doubles the count, as if the digits could also come before the letters."),
            ((letters + digits) ** (k + n), "Lets every position hold either a letter or a digit."),
            (letters * digits**n, "Counts only one letter position."),
            (letters**k * digits * n, "Multiplies by the number of digit positions instead of using a power."),
            (letters**k * (digits - 1) ** n, f"Counts {digits - 1} digits from 0 to {digits - 1} instead of {digits}."),
        ],
        working=(f"There are {letters} choices for each letter and {digits} choices for each digit. "
                 f"Number of codes = {' × '.join([str(letters)] * k + [str(digits)] * n)} = {num(total)}."),
    )


@template("committee_two_groups", TOPIC, "Medium", "Teams chosen from two groups")
def committee_two_groups(rng, d):
    n1, n2 = rng.randrange(4, 13), rng.randrange(3, 11)
    k1, k2 = rng.randrange(2, 5), rng.randrange(1, 4)
    if k1 >= n1 or k2 >= n2:
        return None
    d.fix(n1=n1, n2=n2, k1=k1, k2=k2)
    g1, g2 = d.pick(C.STAFF_GROUPS)
    c1, c2 = comb(n1, k1), comb(n2, k2)
    return Raw(
        stem=[f"A project team is to be formed by choosing {k1} of {n1} {g1} and {k2} of {n2} {g2}. How many different "
              f"teams are possible?"],
        answer=c1 * c2, kind="int",
        wrong=[
            (c1 + c2, "Adds the two numbers of selections instead of multiplying them."),
            (perm(n1, k1) * perm(n2, k2), "Counts the order in which people are chosen."),
            (comb(n1 + n2, k1 + k2), "Ignores the split between the two groups."),
            (perm(n1, k1) * c2, f"Counts the order of selection for the {g1}."),
            (c1 * perm(n2, k2), f"Counts the order of selection for the {g2}."),
            (F(c1 * c2, 2), "Divides by 2, as if the two groups could be swapped."),
            (n1 * n2, "Multiplies the sizes of the two groups."),
            (c1, f"Counts only the ways to choose the {g1}."),
        ],
        working=(f"{ways(n1, k1, g1)} {ways(n2, k2, g2)} "
                 f"Number of teams = {c1} × {c2} = {num(c1 * c2)}."),
    )


@template("prob_at_least_one", TOPIC, "Medium", "Chance that at least one of two independent events happens")
def prob_at_least_one(rng, d):
    a, b = rng.randrange(5, 65, 5), rng.randrange(5, 65, 5)
    p, q = F(a, 100), F(b, 100)
    neither = (1 - p) * (1 - q)
    if not decimals_ok(neither * 100, 1):
        return None
    d.fix(a=a, b=b)
    one, two = d.pick([("one supplier delivers late", "a second supplier delivers late"),
                       ("a printer breaks down", "a scanner breaks down"),
                       ("the ferry is cancelled", "the night bus is cancelled"),
                       ("a hospital's main lift is out of use", "its service lift is out of use")])
    return Raw(
        stem=[f"The probability that {one} in a given week is {a}%, and the probability that {two} that week is {b}%. "
              f"The two events are independent. What is the probability that at least one of them happens?"],
        answer=(1 - neither) * 100, kind="pct", top=100,
        wrong=[
            (a + b, "Adds the two probabilities, which counts the case where both happen twice."),
            (p * q * 100, "Gives the probability that both happen."),
            (neither * 100, "Gives the probability that neither happens."),
            ((p + q - 2 * p * q) * 100, "Gives the probability that exactly one happens."),
            (max(a, b), "Uses only the more likely of the two events."),
        ],
        working=(f"Probability that neither happens = {num(1 - p)} × {num(1 - q)} = {num(neither)}. "
                 f"Probability that at least one happens = 1 − {num(neither)} = {num(1 - neither)}, or "
                 f"{num((1 - neither) * 100)}%."),
    )


@template("prob_no_replacement", TOPIC, "Medium", "Chance of drawing two faulty items without replacement")
def prob_no_replacement(rng, d):
    n = rng.randrange(6, 31)
    k = rng.randrange(2, n // 2 + 1)
    d.fix(n=n, k=k)
    goods, bad = d.pick(C.BATCHES)
    answer = F(k * (k - 1), n * (n - 1))
    return Raw(
        stem=[f"A batch of {n} {goods} contains {k} {bad} ones. Two {goods} are chosen at random, one after the other, "
              f"without replacement. What is the probability that both are {bad}?"],
        answer=answer, kind="frac", top=1,
        wrong=[
            (F(k, n) ** 2, "Treats the draws as if the first item were put back."),
            (F(k, n), "Gives the probability for one draw only."),
            (F(k * (k - 1), n * n), f"Reduces the number of {bad} items for the second draw but not the total."),
            (F(2 * k, n), "Adds the probabilities of the two draws instead of multiplying them."),
            (F(k - 1, n - 1), "Gives the probability for the second draw only."),
            (F(k - 1, n - 1) ** 2, "Uses the probability of the second draw for both draws."),
            (answer / 2, "Divides by 2, although the two draws in order are already one way of picking both."),
        ],
        working=(f"The first is {bad} with probability {k}/{n}. The second is then {bad} with probability "
                 f"{k - 1}/{n - 1}. Both = {k}/{n} × {k - 1}/{n - 1} = {answer}."),
    )


@template("prob_at_least_one_batch", TOPIC, "Hard", "Chance of at least one faulty item in a sample")
def prob_at_least_one_batch(rng, d):
    n = rng.randrange(7, 21)
    bad_count = rng.randrange(2, min(9, n - 3))
    k = rng.choice([2, 3])
    good = n - bad_count
    d.fix(n=n, bad_count=bad_count, k=k)
    goods, bad = d.pick(C.BATCHES)
    none = F(comb(good, k), comb(n, k))
    steps = " × ".join(f"{good - i}/{n - i}" for i in range(k))
    return Raw(
        stem=[f"A box of {n} {goods} contains {bad_count} {bad} ones. An inspector picks {k} {goods} at random without "
              f"replacement. What is the probability that at least one of them is {bad}?"],
        answer=1 - none, kind="frac", top=1,
        wrong=[
            (F(k * bad_count, n), f"Multiplies the probability for one draw by {k}."),
            (1 - F(good, n) ** k, "Treats the draws as if each item were put back."),
            (none, f"Gives the probability that none are {bad}."),
            (F(bad_count, n), "Gives the probability for one draw only."),
            (F(bad_count * comb(good, k - 1), comb(n, k)), f"Gives the probability that exactly one is {bad}."),
        ],
        working=(f"Probability that none are {bad} = {steps} = {none}. "
                 f"Probability that at least one is {bad} = 1 − {none} = {1 - none}."),
    )


def fraction(a, b):
    """3/12 = 1/4, or 5/12 when there is nothing to cancel."""
    return f"{a}/{b}" + (f" = {F(a, b)}" if F(a, b).denominator != b else "")


@template("two_way_table", TOPIC, "Easy", "Chance of picking one kind of person, from a two-way table")
def two_way_table(rng, d):
    cells = [[rng.randrange(4, 40) for _ in range(2)] for _ in range(3)]
    row, col = rng.randrange(3), rng.randrange(2)
    given = rng.random() < 0.5
    total, part = sum(map(sum, cells)), cells[row][col]
    down = sum(r[col] for r in cells)
    answer = F(part, sum(cells[row]) if given else total)
    if total % 10 or answer.denominator > 60:
        return None
    d.fix(cells=cells, row=row, col=col, given=given)
    names, columns, who, does = d.pick([
        (("Nurses", "Drivers", "Clerks"), ("Full time", "Part time"), "employee", ("works full time", "works part time")),
        (("Adults", "Students", "Children"), ("Morning", "Afternoon"), "visitor", ("came in the morning", "came in the afternoon")),
        (("Beginners", "Improvers", "Advanced"), ("Online", "In person"), "learner", ("studies online", "studies in person")),
        (("Novels", "Comics", "Atlases"), ("New", "Used"), "book", ("is new", "is used"))])
    group = names[row].lower()
    asked = (f"One of the {group if group != 'advanced' else 'advanced learners'} is chosen at random. What is the probability "
             f"that this {who} {does[col]}?" if given else
             f"One {who} is chosen at random from the whole table. What is the probability that this {who} is one of the "
             f"{group if group != 'advanced' else 'advanced learners'} and {does[col]}?")
    wrong = [
        (F(part, down), f"Divides by the total of the {columns[col].lower()} column."),
        (F(down, total), "Uses the total of the column instead of the single cell."),
        (F(sum(cells[row]), total), f"Uses the total of the {names[row].lower()} row instead of the single cell."),
        (F(cells[row][1 - col], sum(cells[row]) if given else total), f"Reads the {columns[1 - col].lower()} column."),
        (F(part, total - part), "Compares the cell with all the others instead of with the whole group."),
    ]
    wrong.append((F(part, total), "Divides by the total of the table, although the choice is made from one row only.") if given
                 else (F(part, sum(cells[row])), "Divides by the total of the row instead of the total of the table."))
    if not given:
        wrong.append((F(1, 6), "Treats the six cells of the table as equally likely."))
    return Raw(
        stem=[f"The table shows the number of {who}s in each group.",
              Table([["", *columns]] + [[n, *map(str, r)] for n, r in zip(names, cells)]), asked],
        answer=answer, kind="frac", top=1, wrong=wrong,
        working=((f"Total of the row = {' + '.join(map(str, cells[row]))} = {sum(cells[row])}. "
                  f"Probability = {fraction(part, sum(cells[row]))}.") if given else
                 (f"Total of the table = {' + '.join(str(v) for r in cells for v in r)} = {total}. "
                  f"Probability = {fraction(part, total)}.")),
    )
