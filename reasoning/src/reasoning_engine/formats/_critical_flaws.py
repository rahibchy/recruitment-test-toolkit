"""Descriptions of errors of reasoning, for the questions that ask what is wrong with an argument.

FLAWS has one entry for each kind of gap in the scenarios: ways to describe it, and why the description does not fit an
argument of another kind. NOT_FLAWS lists, for each kind of gap, the other descriptions that clearly do not fit it. Kinds that
overlap, such as an unlike group and another cause, are left out there and never meet in one question.
"""

FLAWS = {
    "cause": (["It treats something that came before a change as its cause without ruling out other causes.",
               "It takes the order of two events as proof that the first of them brought about the second."],
              "The argument does not say that one event must have caused another because it came first."),
    "sample": (["It draws a conclusion about a whole from a part that may well not be typical of it.",
                "It relies on a small part of a whole without asking whether the rest is like that part."],
               "The argument is not based on a sample that stands for a larger whole."),
    "cost": (["It counts what a plan would save or bring in but not what the plan itself would cost.",
              "It looks at the gains from a plan and does not mention the expenses that come with it."],
             "The argument does not weigh the gains from a plan against its costs."),
    "unlike": (["It compares two groups as if they were alike, though they may have differed from the start.",
                "It puts a difference between two groups down to one factor when the groups may differ in others."],
               "The argument does not compare two separate groups."),
    "reverse": (["It does not consider that what it takes to be the effect may really be the cause.",
                 "It decides which of two linked things leads to the other without giving evidence for that order."],
                "The argument does not take two linked things and decide which of them leads to the other."),
    "side": (["It assumes that people will go on behaving in the same way after the conditions have changed.",
              "It works out the result of a plan without asking how the people affected will react to it."],
             "The argument does not predict what a new plan will achieve."),
    "lasting": (["It assumes that a result seen over a short time will continue over a much longer one.",
                 "It takes an early result as a sure sign of what will happen long afterwards."],
                "The argument does not use an early result to predict the distant future."),
    "necessary": (["It treats a condition that must be met for a result as if it were enough to bring it about.",
                   "It confuses something that is required for a result with something that guarantees the result."],
                  "The argument does not rest on a condition that has to be met."),
    "mix": (["It explains a change in an average without asking whether the group behind it is still the same.",
             "It overlooks that an average can change just because different cases are being counted in it."],
            "The argument does not rest on an average that has changed."),
    "number": (["It compares cases without the totals that are needed to move between a rate and a number.",
                "It moves between a number, a share and a rate without giving the totals that this would need."],
               "The argument does not move between a rate and a number without knowing the total."),
    "measure": (["It takes a change in what has been recorded as a change in what has actually happened.",
                 "It does not ask whether the way of counting changed instead of the thing that was counted."],
                "Nothing in the argument suggests that a change in the way of counting lies behind its figures."),
    "survivors": (["It looks only at the cases that lasted and does not ask about those that did not.",
                   "It draws its conclusion from the successes and leaves the failures out of account."],
                  "The argument does not limit itself to cases that have lasted or succeeded."),
}

# descriptions that fit no scenario
GENERAL = [
    ("It uses the very claim that it is trying to prove as one of the reasons for that claim.",
     "The evidence that is given is different from the conclusion."),
    ("It rejects an opinion because of the person who holds it and not because of the reasons for it.",
     "The argument does not attack anybody who holds an opinion."),
    ("It attacks a weaker version of an opposing view instead of the view that people really hold.",
     "The argument does not discuss an opposing view."),
    ("It takes the lack of evidence against a claim as proof that the claim must be true.",
     "The argument gives evidence for its claim and does not rely on a lack of evidence against it."),
    ("It takes the fact that a great many people believe something as proof that it is true.",
     "The argument does not appeal to what a great many people believe."),
    ("It relies on the opinion of a famous person who is not an expert on the subject.",
     "The argument does not appeal to a famous person."),
    ("It is based on two statements that contradict each other and cannot both be true.",
     "The facts in the argument do not contradict each other."),
]

NOT_FLAWS = {
    "cause": ["sample", "cost", "necessary", "survivors"],
    "sample": ["cost", "necessary", "reverse", "side", "mix"],
    "cost": ["reverse", "mix", "survivors", "measure"],
    "unlike": ["cost", "side", "measure", "necessary"],
    "reverse": ["cost", "lasting", "side", "necessary", "mix"],
    "side": ["sample", "reverse", "mix", "survivors", "measure"],
    "lasting": ["cost", "reverse", "mix", "necessary", "survivors"],
    "necessary": ["sample", "cost", "reverse", "mix", "measure", "survivors"],
    "mix": ["cost", "side", "necessary", "reverse", "lasting"],
    "number": ["measure", "cost", "side", "necessary", "reverse", "lasting", "survivors"],
    "measure": ["cost", "side", "necessary", "reverse", "lasting", "survivors"],
    "survivors": ["cost", "side", "necessary", "mix", "measure"],
}
