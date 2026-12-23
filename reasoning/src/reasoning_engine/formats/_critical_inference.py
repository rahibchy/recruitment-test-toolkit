"""Builds the inference questions. The key follows from the statements in every possible case, and no other option does."""
from __future__ import annotations

from fractions import Fraction as F

from ..core import Item
from ._critical_groups import COUNTS, GROUPS, OUTCOMES, OVERLAPS, PERIODS, TWO_PARTS
from ._critical_logic import example, follows, is_safe_distractor, no, rule
from ._critical_options import cap, pick_four

ASK = "If the statements above are true, which of the following must also be true?"
ASK_SOME = 'If the statements above are true, which of the following must also be true? ("Some" means at least one.)'
ASK_MOST = 'If the statements above are true, which of the following must also be true? ("Some" means at least one, and "most" means more than half.)'


# ------------------------------------------------------------------ rules about a group
def _same(claim):
    """A form that is equal for a rule and its contrapositive, and for "some X are Y" and "some Y are X"."""
    if claim[0] == "all":
        return "all", frozenset([no(x) for x in claim[1]] + list(claim[2]))
    return "some", frozenset(claim[1])


def _question(rng, group, told, key, claims, how, two_way=(), ask=ASK, filler=()):
    """An Item from statements told as (statement, style) pairs, a key and the claims that may serve as wrong options."""
    premises = tuple(p for p, _ in told)
    size = len(group.properties)
    assert follows(premises, key, size), (premises, key)
    pool, seen = [], {_same(key)}
    for claim in claims:
        if _same(claim) not in seen and is_safe_distractor(premises, claim, size, tuple(two_way)):
            seen.add(_same(claim))
            pool.append((group.say(claim), _why_not(group, premises, claim)))
    answer = group.say(key)
    wrong = pick_four(rng, answer, pool)
    if wrong is None:
        return None
    shown = list(told)
    rng.shuffle(shown)
    stem = [" ".join([group.intro] + [group.say(p, style) for p, style in shown]), ask]
    used = " ".join(group.say(p) for p, _ in told if p not in filler)
    return Item(stem, answer, wrong, f"In plain form, the statements that matter are these. {used} {how}", scenario=group.id)


def _why_not(group, premises, claim) -> str:
    size = len(group.properties)
    if claim[0] == "all":
        for p in premises:
            if p[0] == "all" and len(p[1]) == len(p[2]) == 1 and _same(claim) == _same(("all", p[2], p[1])):
                return f"This turns one of the rules round. {example(group, premises, claim, size)}"
    return example(group, premises, claim, size)


def chain_easy(rng, want):
    """Two rules in a row, or one of them read from its denied end."""
    g = rng.choice(GROUPS)
    a, b, c, d, e = ((i, True) for i in rng.sample(range(5), 5))
    filler = rule(d, e)
    told = [(p, rng.choice(["plain", "plural", "if"])) for p in (rule(a, b), rule(b, c), filler)]
    key, how = rng.choice([
        (rule(a, c), "What is true at the end of the first rule starts the second, so the two rules can be joined."),
        (rule(no(b), no(a)), "If the second part of the first rule is missing, the first part must be missing too."),
        (rule(no(c), no(b)), "If the second part of the second rule is missing, the first part must be missing too."),
    ])
    claims = [rule(c, a), rule(b, a), rule(c, b), rule(no(a), no(c)), rule(no(a), no(b)), rule(no(b), no(c)), rule(e, d), rule(a, d), rule(d, a)]
    rng.shuffle(claims)
    return _question(rng, g, told, key, claims, how, filler=(filler,))


def chain_medium(rng, want):
    """Three rules in different wordings; one has to be turned round before they can be joined."""
    g = rng.choice(GROUPS)
    a, b, c, d, e = ((i, True) for i in rng.sample(range(5), 5))
    told = [(rule(a, b), "only"), (rule(b, no(c)), rng.choice(["plain", "if"])), (rule(d, c), rng.choice(["plain", "plural", "if"])),
            (rule(e, a), rng.choice(["plain", "plural"]))]
    key = rng.choice([rule(a, no(d)), rule(d, no(a)), rule(d, no(b)), rule(e, no(d)), rule(e, no(c)), rule(d, no(e))])
    claims = [rule(no(d), a), rule(no(d), b), rule(no(c), b), rule(no(c), a), rule(c, d), rule(b, a), rule(a, e), rule(no(a), d), rule(no(c), e),
              rule(a, d), rule(b, e), rule(no(b), no(c)), rule(e, d), rule(no(e), c)]
    rng.shuffle(claims)
    return _question(rng, g, told, key, claims, "The third rule also says that whatever lacks its second part lacks its first part. "
                     "Read in this way, it can be joined to the others.")


def chain_hard(rng, want):
    """A rule with "unless", a rule about what is missing, and a statement about some members."""
    g = rng.choice(GROUPS)
    a, b, c, d, e = ((i, True) for i in rng.sample(range(5), 5))
    unless = rule(a, b)
    told = [(unless, "unless"), (rule(b, no(c)), "plain"), (rule(no(c), d), rng.choice(["plain", "if"])), (("some", (a, e)), "plain")]
    if rng.random() < 0.5:
        key = ("some", rng.choice([(e, d), (e, b), (e, no(c))]))
        how = "Some members have the first property together with one more, and the rules can then be applied to them one after another."
    else:
        key = rng.choice([rule(no(d), no(a)), rule(no(d), no(b)), rule(c, no(a)), rule(no(d), c)])
        how = "The rules can be joined, and a joined rule also holds from its end: whatever lacks the last part lacks the first part."
    claims = [rule(d, a), rule(no(c), b), rule(c, no(d)), rule(no(b), c), rule(e, a), rule(e, d), rule(a, e), rule(d, no(c)),
              rule(no(a), c), rule(d, b), ("some", (e, c)), ("some", (d, no(b))), ("some", (d, c)), ("some", (c, no(e))),
              ("some", (e, no(b))), ("some", (e, no(d)))]
    rng.shuffle(claims)
    claims.sort(key=lambda claim: claim[0] != key[0])      # most of the wrong options have the form of the key
    return _question(rng, g, told, key, claims[:9], how, two_way=(unless,), ask=ASK_SOME)


def some_easy(rng, want):
    """One rule and one statement about some members."""
    g = rng.choice(GROUPS)
    a, b, c, d, e = ((i, True) for i in rng.sample(range(5), 5))
    filler = rule(d, no(e))
    told = [(rule(a, b), rng.choice(["plain", "plural", "if"])), (("some", (a, c)), "plain"), (filler, "plain")]
    claims = [rule(c, b), rule(a, c), rule(c, a), rule(b, a), ("some", (c, no(b))), ("some", (b, no(a))), ("some", (d, b)),
              rule(b, c), ("some", (e, c))]
    rng.shuffle(claims)
    return _question(rng, g, told, ("some", rng.choice([(b, c), (c, b)])), claims,
                     "The rule applies to the members that the statement about some is about, so these have all three properties.",
                     ask=ASK_SOME, filler=(filler,))


def some_medium(rng, want):
    """A rule about what never occurs, a second rule that leads to it, and a statement about some members."""
    g = rng.choice(GROUPS)
    a, b, c, d, e = ((i, True) for i in rng.sample(range(5), 5))
    told = [(rule(b, no(c)), rng.choice(["plain", "if"])), (("some", (a, b)), "plain"), (rule(d, c), rng.choice(["plain", "plural", "only"]))]
    key = ("some", rng.choice([(a, no(c)), (a, no(d))]))
    claims = [rule(a, no(c)), rule(a, no(d)), rule(b, a), ("some", (a, c)), ("some", (a, d)), ("some", (c, no(a))), ("some", (d, no(a))),
              rule(c, d), ("some", (b, d)), ("some", (c, a)), ("some", (d, a)), rule(no(c), b), ("some", (c, no(d)))]
    rng.shuffle(claims)
    return _question(rng, g, told, key, claims, "The rules can be applied to the members that the statement about some is about.", ask=ASK_SOME)


def most_hard(rng, want):
    """Two statements of which at least one is about most members; the proof is by counting."""
    g = rng.choice(GROUPS)
    a, b, c, d, e = ((i, True) for i in rng.sample(range(5), 5))
    many, who = g.many, g.who

    def most(x, y):
        return f"Most {many} {who} {g.verb(x, True)} {g.verb(y, True)}."

    form = rng.randrange(3)
    if form == 0:
        told, key = [most(a, b), most(a, c)], ("some", b, c)
        claims = [("most", b, c), ("most", c, b), ("most", b, a), ("most", c, a), ("all", b, c), ("some", b, no(a)), ("some", c, no(a))]
        how = (f"More than half of the {many} {who} {g.verb(a, True)} are in the first statement, and more than half are in the second. "
               "Two parts that are each larger than half must overlap.")
    elif form == 1:
        told, key = [most(a, b), g.say(rule(b, c))], ("most", a, c)
        claims = [("all", a, c), ("most", c, a), ("most", c, b), ("most", b, a), ("all", c, b), ("some", c, no(b)), ("some", b, no(a))]
        how = "The rule applies to every one of those that make up more than half, so the same share, or a larger one, has the last property."
    else:
        told, key = [most(a, b), g.say(rule(b, no(c)))], ("most", a, no(c))
        claims = [("all", a, no(c)), ("some", a, c), ("most", b, a), ("most", c, no(a)), ("some", c, a), ("most", no(c), b), ("some", b, no(a))]
        how = "The rule applies to every one of those that make up more than half, so the same share, or a larger one, lacks the last property."

    def say(claim):
        kind, x, y = claim
        return most(x, y) if kind == "most" else g.say(rule(x, y) if kind == "all" else ("some", (x, y)))

    def why(claim):
        kind, x, y = claim
        if kind == "most":
            return f"The statements do not show how large a share of the {many} {who} {g.verb(x, True)} this is, so it may be half or less."
        if kind == "all":
            return f"The statements leave room for {'an' if g.one[0] in 'aeio' else 'a'} {g.one} {who} {g.verbs((x, no(y)))}."
        denial = g.say(rule(x, no(y)))
        return f"All of the statements could be true even if this were the case: {denial[0].lower()}{denial[1:]}"

    told.append(g.say(rule(d, e), rng.choice(["plain", "plural"])))
    answer = say(key)
    wrong = pick_four(rng, answer, list({say(c): (say(c), why(c)) for c in claims}.values()))
    rng.shuffle(told)
    return Item([" ".join([g.intro] + told), ASK_MOST], answer, wrong, how, scenario=g.id)


# ------------------------------------------------------------------ one of three outcomes
def outcomes_easy(rng, want):
    """Three outcomes and two conditions that each rule one of them out; one step is enough."""
    g = rng.choice(OUTCOMES)
    i, j, k = ((n, True) for n in rng.sample(range(3), 3))
    x, y = rng.sample([(3, True), (4, True)], 2)
    told = [(rule(x, no(i)), rng.choice(["plain", "if"])), (rule(y, no(j)), rng.choice(["plain", "if"]))]
    if rng.random() < 0.6:
        key, how = ("all", (x,), (j, k)), "The rule takes away one of the three outcomes, so one of the other two must apply."
    else:
        key, how = rule(i, no(x)), "The rule also works from its other end: those with this outcome cannot meet the condition."
    claims = [rule(x, j), rule(x, k), rule(no(x), i), rule(y, i), rule(y, k), rule(k, x), ("all", (no(x),), (i, j)), ("all", (y,), (i, j)),
              rule(k, y), ("all", (no(y),), (j, k))]
    return _outcome_question(rng, g, told, key, claims, how)


def outcomes_medium(rng, want):
    """Two conditions have to be combined to leave one outcome, and one rule is worded with "only"."""
    g = rng.choice(OUTCOMES)
    i, j, k = ((n, True) for n in rng.sample(range(3), 3))
    x, y = rng.sample([(3, True), (4, True)], 2)
    told = [(rule(x, no(i)), rng.choice(["plain", "if"])), (rule(j, y), "only")]
    key, how = rng.choice([
        (("all", (x, no(y)), (k,)), "The first condition rules out one outcome, and the lack of the second rules out another. Only one is left."),
        (("all", (no(y),), (i, k)),
         "Without the condition in the rule with \"only\", that outcome is ruled out, so one of the other two must apply."),
    ])
    claims = [rule(x, k), rule(no(y), k), rule(k, x), rule(k, no(y)), ("all", (x, y), (j,)), ("all", (no(x), no(y)), (i,)), rule(y, j), rule(x, j),
              ("all", (x,), (i, j)), ("all", (y,), (i, j)), ("all", (no(y),), (i, j))]
    return _outcome_question(rng, g, told, key, claims, how)


def _outcome_question(rng, g, told, key, claims, how):
    premises = (("one", (0, 1, 2)),) + tuple(p for p, _ in told)
    assert follows(premises, key, 5)
    pool = [(g.say(c), example(g, premises, c, 5)) for c in claims if is_safe_distractor(premises, c, 5)]
    answer = g.say(key)
    wrong = pick_four(rng, answer, pool)
    if wrong is None:
        return None
    stem = [" ".join([g.intro] + [g.say(p, style) for p, style in told]), ASK]
    return Item(stem, answer, wrong, how, scenario=g.id)


# ------------------------------------------------------------------ shares and amounts
def _share_claims(context, periods, t1, s1, t2, s2):
    """(text, true or not, part or rest) for claims about two periods with totals t and shares s in percent."""
    _, _, verb, everything, part, rest = context
    done = {"took": "taken"}.get(verb, verb)
    one, two = periods
    p1, p2 = F(t1 * s1, 100), F(t2 * s2, 100)
    r1, r2 = t1 - p1, t2 - p2
    return [
        (f"More {part} were {done} {two} than {one}.", p2 > p1, "part"),
        (f"Fewer {part} were {done} {two} than {one}.", p2 < p1, "part"),
        (f"More {rest} were {done} {two} than {one}.", r2 > r1, "rest"),
        (f"Fewer {rest} were {done} {two} than {one}.", r2 < r1, "rest"),
        (f"As many {part} were {done} {two} as {one}.", p1 == p2, "part"),
        (f"As many {rest} were {done} {two} as {one}.", r1 == r2, "rest"),
        (f"At least twice as many {part} were {done} {two} as {one}.", p2 >= 2 * p1, "part"),
        (f"More {part} than {rest} were {done} {two}.", p2 > r2, "both"),
    ], (p1, p2, r1, r2)


def _share_item(rng, stem, context, periods, t1, s1, t2, s2, lead):
    claims, (p1, p2, r1, r2) = _share_claims(context, periods, t1, s1, t2, s2)
    if any(x.denominator != 1 for x in (p1, p2, r1, r2)):
        return None
    part, rest = context[4:]
    line = {"part": f"The number of {part} went from {p1} to {p2}.", "rest": f"The number of {rest} went from {r1} to {r2}.",
            "both": f"There were {p2} {part} and {r2} {rest} {periods[1]}."}
    # the key goes against the change in the share, which is what a hurried reader looks at
    surprising = [(text, about) for text, true, about in claims if true and text.startswith(("More", "Fewer"))
                  and (about == "part" and (p2 > p1) != (s2 > s1) or about == "rest" and (r2 > r1) != (s2 < s1))]
    if not surprising:
        return None
    answer, about = rng.choice(surprising)
    wrong = pick_four(rng, answer, [(text, lead + line[a]) for text, true, a in claims if not true])
    return wrong and Item(stem, answer, wrong, lead + line[about], scenario=context[0])


def shares_easy(rng, want):
    """Totals are given, so the numbers can be worked out and compared."""
    context, periods = rng.choice(COUNTS), rng.choice(PERIODS)
    _, who, verb, everything, part, rest = context
    t1, t2 = rng.randrange(200, 1001, 100), rng.randrange(200, 1001, 100)
    s1, s2 = rng.randrange(10, 61, 5), rng.randrange(10, 61, 5)
    if t1 == t2 or s1 == s2 or s1 == 50 or s2 == 50:
        return None
    stem = (f"{cap(periods[0])}, {who} {verb} {t1:,} {everything}, and {s1}% of them were {part}. "
            f"{cap(periods[1])}, it {verb} {t2:,} {everything}, and {s2}% of them were {part}. Both times, all of the others were {rest}.")
    return _share_item(rng, [stem, ASK], context, periods, t1, s1, t2, s2, "")


def shares_medium(rng, want):
    """No totals are given, so the change in the total has to be combined with the change in the share."""
    context, periods = rng.choice(COUNTS), rng.choice(PERIODS)
    _, who, verb, everything, part, rest = context
    change = rng.choice([-50, -40, -30, -20, 20, 30, 40, 50, 60, 80, 100])
    s1, s2 = rng.randrange(10, 61, 5), rng.randrange(10, 61, 5)
    if s1 == s2 or s1 == 50 or s2 == 50:
        return None
    more = "twice as many" if change == 100 else f"{abs(change)}% {'more' if change > 0 else 'fewer'}"
    than = "as" if change == 100 else "than"
    stem = (f"{cap(periods[1])}, {who} {verb} {more} {everything} {than} {periods[0]}. {cap(periods[0])}, {s1}% of them were {part}, "
            f"and {periods[1]} the share was {s2}%. Both times, all of the others were {rest}. The report does not give the exact numbers.")
    lead = f"Suppose that there were 100 {everything} {periods[0]}, and so {100 + change} {periods[1]}. "
    return _share_item(rng, [stem, ASK], context, periods, 100, s1, 100 + change, s2, lead)


def two_parts_medium(rng, want):
    """Rates are known for two parts of a whole, but not the sizes of the parts."""
    name, intro, one, two, members, do = rng.choice(TWO_PARTS)
    a = rng.randrange(10, 71, 5)
    b = a + rng.choice([10, 20, 30])
    first, second = (one, two) if rng.random() < 0.5 else (two, one)
    middle, whole = (a + b) // 2, f"of all the {members} {do}."
    sizes = "This depends on how many people there are in each part, which we are not told."
    range_ = f"The figure for the whole can be anything between {a}% and {b}%."
    answer = rng.choice([f"More than {a}% {whole}", f"Less than {b}% {whole}", f"More than {a}% but less than {b}% {whole}"])
    pool = [(f"Exactly {middle}% {whole}", f"This would be so only if the two parts were equally large. {range_}"),
            (f"At least {middle}% {whole}", f"{range_} It is close to {a}% if most of the {members} belong to {first}."),
            (f"At most {middle}% {whole}", f"{range_} It is close to {b}% if most of the {members} belong to {second}."),
            (f"{cap(second)} has more {members} who {do} than {first}.", f"A higher rate does not mean a higher number. {sizes}"),
            (f"{cap(second)} has more {members} than {first}.", f"The rates say nothing about size. {sizes}"),
            (f"{cap(first)} has more {members} than {second}.", f"The rates say nothing about size. {sizes}")]
    stem = (f"{intro}. The share of {members} who {do} is {a}% for {first} and {b}% for {second}. "
            f"Nobody has worked out the figure for all of the {members} together, and it is not known how they are divided between the two.")
    return Item([stem, ASK], answer, pick_four(rng, answer, pool),
                f"{range_} It is nearer to the rate of the larger part, but it can never reach either end, "
                "because both parts have some people in them.", scenario=name)


def overlap_hard(rng, want):
    """Two shares of the same whole that add up to more than 100%."""
    name, group, members, x, y = rng.choice(OVERLAPS)
    a, b = rng.randrange(40, 91, 5), rng.randrange(40, 91, 5)
    low, high = a + b - 100, min(a, b)
    if low < 10 or a == b or high - low < 10 or 2 * low == high:
        return None
    if rng.random() < 0.5:
        x, y = y, x
    both, neither = f"of the {members} both {x} and {y}.", f"of the {members} neither {x} nor {y}."
    span = f"The share that do both can be anything from {low}% to {high}%, and the share that do neither from 0% to {100 - max(a, b)}%."
    true = [(f"At least {low}% {both}",
             f"Together, {a}% and {b}% make {a + b}%. The part above 100%, which is {low}%, must have been counted twice."),
            (f"No more than {100 - max(a, b)}% {neither}",
             f"{max(a, b)}% do one of the two things, so at most {100 - max(a, b)}% are left who could do neither.")]
    answer, how = rng.choice(true)
    # (claim, whether it holds when `n` percent do both)
    claims = [(f"No more than {low}% {both}", lambda n: n <= low), (f"At least {high}% {both}", lambda n: n >= high),
              (f"Exactly {F(a * b, 100)}% {both}", lambda n: 100 * n == a * b) if a * b % 100 == 0 else None,
              (f"At least {100 - max(a, b)}% {neither}", lambda n: 100 - a - b + n >= 100 - max(a, b)),
              (f"Fewer than half of the {members} both {x} and {y}.", lambda n: 2 * n < 100),
              (f"More than half of the {members} both {x} and {y}.", lambda n: 2 * n > 100),
              (f"Some of the {members} neither {x} nor {y}.", lambda n: 100 - a - b + n > 0),
              (f"More {members} do both of these things than only one of them.", lambda n: n > a + b - 2 * n)]
    pool = [(text, f"This is not certain. {span}") for text, test in filter(None, claims) if not all(test(n) for n in range(low, high + 1))]
    stem = (f"A survey of {group} covered all of its {members} and asked them two questions. It found that {a}% of the {members} {x} "
            f"and that {b}% of the {members} {y}. The report does not say how many gave the same answer to both questions.")
    wrong = pick_four(rng, answer, pool)
    return wrong and Item([stem, ASK], answer, wrong, how, scenario=name)
