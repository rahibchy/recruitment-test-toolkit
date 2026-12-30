"""Critical reasoning: a short argument or a set of facts, a question and five options.

How the single answer is ensured
    Inference and Parallel reasoning are built from forms. Code proves that the key follows, and finds for every other option a
    case in which the statements are true and the option is not (_critical_logic.py, _critical_inference.py, _critical_parallel.py).
    The other topics use written scenarios, in which every statement has a role (_critical_scenario.py). Each type of question
    takes its key from one role and its wrong options only from roles that cannot also be right.

How the levels differ
    Easy    The gap in the argument is a familiar one (another cause, a part that is not typical, a cost left out, unlike groups),
            and most wrong options are beside the point. Inferences take one or two steps in plain wording.
    Medium  The gap has to be looked for (cause and effect the wrong way round, people who react to a plan, a result that fades, a
            condition that is not enough), and one wrong option always points the other way. Inferences need a rule turned round.
    Hard    The gap lies in what a figure means (an average of a changed group, a share taken for a number, a change in counting, only
            survivors seen). Assumption questions offer statements that help but are not needed. Inferences combine three or more
            statements with "unless", "some" or "most".
"""
from __future__ import annotations

from ..core import Item, template
from . import _critical_easy, _critical_hard, _critical_inference, _critical_medium, _critical_parallel
from ._critical_completions import COMPLETIONS
from ._critical_flaws import FLAWS, GENERAL, NOT_FLAWS
from ._critical_options import cap, pick_four
from ._critical_puzzles import PUZZLES

SCENARIOS = _critical_easy.SCENARIOS + _critical_medium.SCENARIOS + _critical_hard.SCENARIOS

# first words of statements that keep their capital in the middle of a sentence
NAMES = {
    "Alba", "Aldergate", "Amara", "Anneke", "Brightwell", "Bruna", "Corvin", "Dale", "Elsmere", "Fairholt", "Fern", "Hassan", "Heron",
    "Hill", "Holdfast", "Ingrid", "Kestrel", "Lena", "Lin", "Lowther", "Lysmar", "Marlow", "Marsden", "Mateo", "Mei", "Nkosi",
    "Omar", "Osmond", "Quickdry", "Rosa", "Skerry", "Stonebridge", "Swift", "Tanner", "Tariq", "Verrin",
}


def low(text: str) -> str:
    """The statement as part of a longer sentence: a small first letter, unless it is a name, and no full stop."""
    text = text.removesuffix(".")
    return text if text.split()[0].removesuffix("'s") in NAMES else text[0].lower() + text[1:]


# ------------------------------------------------------------------ questions about an argument with a gap
def _needs_name(s) -> bool:
    """Whether a statement mentions the person who draws the conclusion, who must then be named in the argument."""
    noun = s.who.split()[-2].casefold()
    return noun not in s.facts.casefold() and any(noun in text.casefold() for text, _ in s.neutral)


def _argument(rng, s) -> str:
    named = f"{s.who} that {s.claim}."
    if _needs_name(s):
        return f"{s.facts} {named}"
    return f"{s.facts} " + rng.choice([f"Therefore, {s.claim}.", f"It follows that {s.claim}.", named])


REPEATS = "This only says again what the argument has already told us, so it adds nothing."


def _against(s):
    return s.hurt[0], f"This weakens the argument instead. {s.hurt[1]}"


def _in_favour(s):
    return s.help[0], f"This supports the argument instead. {s.help[1]}"


def _strengthen(rng, s, level):
    answer = s.help[0]
    pool = s.neutral + [(s.repeat, REPEATS), _against(s)]
    wrong = pick_four(rng, answer, pool, pool[-2:])
    return Item([_argument(rng, s), rng.choice(["Which of the following, if true, most strengthens the argument?",
                                                "Which of the following, if true, gives the most support to the conclusion?"])],
                answer, wrong, f"{s.gap} {s.help[1]}", scenario=s.id)


def _weaken(rng, s, level):
    answer = s.hurt[0]
    pool = s.neutral + [(s.repeat, REPEATS), _in_favour(s)]
    wrong = pick_four(rng, answer, pool, pool[-2:])
    return Item([_argument(rng, s), rng.choice(["Which of the following, if true, most weakens the argument?",
                                                "Which of the following, if true, casts the most doubt on the conclusion?"])],
                answer, wrong, f"{s.gap} {s.hurt[1]}", scenario=s.id)


def _assumption(rng, s, level):
    answer = s.assume[0]
    strong = s.strong[0], f"This is more than the argument needs. {s.strong[1]}"
    helpful = s.help[0], f"This would support the conclusion, but the argument does not depend on it. {s.help[1]}"
    opposite = s.hurt[0], f"The argument does not need this; it would do harm. {s.hurt[1]}"
    pool = s.neutral + {"Easy": [strong, opposite], "Medium": [strong, opposite, helpful], "Hard": [strong, opposite, helpful]}[level]
    wrong = pick_four(rng, answer, pool, [strong, {"Easy": opposite, "Medium": rng.choice([opposite, helpful]), "Hard": helpful}[level]])
    return Item([_argument(rng, s), rng.choice(["Which of the following is an assumption on which the argument depends?",
                                                "The argument depends on which of the following assumptions?"])],
                answer, wrong, f"{s.gap} {s.assume[1]}", scenario=s.id)


def _evaluate(rng, s, level):
    answer = f"Whether {s.ask}"
    pool = [(f"Whether {low(text)}", why) for text, why in s.neutral]
    pool.append((f"Whether {low(s.repeat)}", "The argument has already told us this, so there is nothing to find out."))
    return Item([_argument(rng, s), rng.choice(["Which of the following would it be most useful to know in order to judge the argument?",
                                                "To decide whether the argument is a good one, which of the following would it be "
                                                "most helpful to find out?"])],
                answer, pick_four(rng, answer, pool, pool[-1:]),
                f"{s.gap} The answer to this question would show whether that is the case.", scenario=s.id)


def _flaw_named(rng, s, level):
    """The error in general terms."""
    answer = rng.choice(FLAWS[s.schema][0])
    others = [(rng.choice(FLAWS[k][0]), FLAWS[k][1]) for k in NOT_FLAWS[s.schema]]
    wrong = pick_four(rng, answer, others + (rng.sample(GENERAL, 2) if level == "Easy" else []))
    return Item([_argument(rng, s), rng.choice(["Which of the following best describes the error of reasoning in the argument?",
                                                "Which of the following is the best criticism of the reasoning in the argument?"])],
                answer, wrong, s.gap, scenario=s.id)


def _flaw_overlooked(rng, s, level):
    """The possibility that the argument has failed to consider."""
    answer = low(s.hurt[0])
    pool = [(low(text), why) for text, why in s.neutral]
    pool.append((low(s.repeat), "The argument states this openly, so it has not been overlooked."))
    favour = low(s.help[0]), f"This would support the conclusion, so the argument is no worse for leaving it out. {s.help[1]}"
    pool.append(favour)
    wrong = pick_four(rng, answer, pool, pool[-2:])
    return Item([_argument(rng, s), "The reasoning is most open to criticism because it overlooks the possibility that"], answer, wrong,
                f"{s.gap} {s.hurt[1]}", scenario=s.id)


def _doubt(rng, s, level):
    """The reason why a conclusion is not certain."""
    answer = low(s.hurt[0])
    pool = [(low(text), why) for text, why in s.neutral]
    pool.append((low(s.repeat), "This has already been said, and it is part of the case for the conclusion."))
    favour = low(s.help[0]), f"This is a reason to accept the conclusion, not to doubt it. {s.help[1]}"
    pool.append(favour)
    wrong = pick_four(rng, answer, pool, pool[-2:])
    lead = rng.choice([f"It might seem to follow that {s.claim}. However, this is doubtful, because ______.",
                       f"Some people would say that {s.claim}. But this conclusion is not safe, because ______."])
    if _needs_name(s):
        lead = f"{s.who} that {s.claim}. However, this is doubtful, because ______."
    return Item([f"{s.facts} {lead}", "Which of the following best completes the argument?"], answer, wrong, f"{s.gap} {s.hurt[1]}", scenario=s.id)


# ------------------------------------------------------------------ questions with scenarios of their own
def _discrepancy(rng, puzzle):
    answer, why = rng.choice(puzzle.keys)
    ask = rng.choice([f"Which of the following, if true, best explains {puzzle.clash}?",
                      f"Which of the following, if true, does most to explain {puzzle.clash}?"])
    return Item([puzzle.facts, ask], answer, pick_four(rng, answer, puzzle.wrong), why, scenario=puzzle.id)


def _completion(rng, c):
    answer = low(c.answer[0])
    return Item([f"{c.text} ______.", rng.choice(["Which of the following best completes the argument?",
                                                  "Which of the following is the most logical way to complete the argument?"])],
                answer, pick_four(rng, answer, [(low(text), why) for text, why in c.wrong]), c.answer[1], scenario=c.id)


# ------------------------------------------------------------------ the templates
GAPS = {
    "Easy": [(("cause", "unlike"), "another cause or unlike groups"), (("sample", "cost"), "a part that is not typical or a cost left out")],
    "Medium": [(("reverse", "necessary"), "cause and effect reversed or a condition that is not enough"),
               (("side", "lasting"), "people who react to a plan or a result that fades")],
    "Hard": [(("mix", "measure"), "a changed group or a changed way of counting"),
             (("number", "survivors"), "a rate and a number or only survivors seen")],
}

KINDS = [
    ("strengthen", "Strengthen", _strengthen, "Finds what supports an argument"),
    ("weaken", "Weaken", _weaken, "Finds what counts against an argument"),
    ("assumption", "Assumption", _assumption, "Finds what an argument takes for granted"),
    ("evaluate", "Evaluate the argument", _evaluate, "Finds what one would need to know to judge an argument"),
    ("doubt", "Complete the argument", _doubt, "Gives the reason why a conclusion is doubtful"),
    ("flaw_named", "Flaw in the reasoning", _flaw_named, "Names the error in an argument"),
    ("flaw_overlooked", "Flaw in the reasoning", _flaw_overlooked, "Finds the possibility that an argument overlooks"),
]


def _from_scenarios(name, topic, make, about, level, schemas, gap):
    chosen = [s for s in SCENARIOS if s.schema in schemas]

    def build(rng, want):
        return make(rng, rng.choice(chosen), level)

    return template(f"{name}_{schemas[0]}_{schemas[1]}", topic, level, f"{about}: {gap}")(build)


def _from_list(name, topic, make, about, level, entries):
    chosen = [e for e in entries if e.level == level]

    def build(rng, want):
        return make(rng, rng.choice(chosen))

    return template(f"{name}_{level.lower()}", topic, level, about)(build)


INFERENCES = [
    ("Easy", "chain_easy", "Joins two rules, or reads one from its end"),
    ("Easy", "some_easy", "One rule and a statement about some members"),
    ("Easy", "outcomes_easy", "Three possible outcomes, one of them ruled out"),
    ("Easy", "shares_easy", "Shares of two known totals, compared as numbers"),
    ("Medium", "chain_medium", "Three or four rules in different wordings"),
    ("Medium", "some_medium", "Two rules and a statement about some members"),
    ("Medium", "outcomes_medium", "Three possible outcomes and two conditions"),
    ("Medium", "shares_medium", "A change in a share together with a change in the total"),
    ("Medium", "two_parts_medium", "The rate for a whole made up of two parts"),
    ("Hard", "chain_hard", "Rules with \"unless\" and \"not\", and a statement about some members"),
    ("Hard", "most_hard", "Statements about most members"),
    ("Hard", "overlap_hard", "Two shares of one whole that must overlap"),
]

TEMPLATES = [_from_scenarios(name, topic, make, about, level, schemas, gap)
             for level, groups in GAPS.items() for schemas, gap in groups for name, topic, make, about in KINDS]
TEMPLATES += [_from_list("discrepancy", "Explain a discrepancy", _discrepancy,
                         "Finds what explains two facts that seem not to fit together", level, PUZZLES)
              for level in GAPS]
TEMPLATES += [_from_list("conclusion", "Complete the argument", _completion, "Supplies the conclusion of a sound argument", level, COMPLETIONS)
              for level in GAPS]
TEMPLATES += [template(f"inference_{name}", "Inference", level, about)(getattr(_critical_inference, name)) for level, name, about in INFERENCES]
TEMPLATES += [
    template("parallel_easy", "Parallel reasoning", "Easy", "Matches a sound argument of one or two steps")(_critical_parallel.parallel_easy),
    template("parallel_medium", "Parallel reasoning", "Medium", "Matches an error of reasoning")(_critical_parallel.parallel_medium),
    template("parallel_groups", "Parallel reasoning", "Hard",
             "Matches an argument about all, some or no members of groups")(_critical_parallel.parallel_groups),
    template("parallel_chain", "Parallel reasoning", "Hard", "Matches an argument with two linked rules")(_critical_parallel.parallel_chain),
]
