"""Reading comprehension: a short passage and one question about it.

A template is a type of question put to one kind of passage at one level. The subjects are in the _reading_*.py files; each
is a small model of facts, some of which are drawn afresh every time (see _reading_model.py).

Levels:
  Easy    the short passage; the answer rests on one sentence, and at most one wrong option is plainly out of place.
  Medium  the full passage; every wrong option is built from the passage: a true detail that answers another question, a claim
          that is half right or too strong, a cause turned round, somebody else's view, another sense of the word.
  Hard    the full passage; two statements have to be put together, or the odd one out changes only the scope, the cause or
          the strength of what the passage says.
"""
import re

from ..core import Item, Template
from . import (_reading_belief, _reading_change, _reading_comparison, _reading_decision, _reading_problem, _reading_process,
               _reading_study)
from ._reading_model import STRUCTURES, Subject, draw_settings, false_claims, fill, true_claims, why, world_of, write_passage

SUBJECTS: list[Subject] = [subject for module in (_reading_study, _reading_process, _reading_comparison, _reading_problem,
                                                  _reading_belief, _reading_decision, _reading_change)
                           for subject in module.SUBJECTS]

# attitude: (ways to name it, why it does not fit when it is wrong)
ATTITUDES = {
    "guarded": (("guarded approval", "qualified support", "approval with some reservations"),
                "This would mean liking it on the whole while holding something back"),
    "warm": (("clear approval", "warm support", "firm approval"), "This would mean praising it without any real reservation"),
    "doubt": (("measured doubt", "polite scepticism", "reserved disbelief"), "This would mean mainly questioning it"),
    "disagree": (("polite disagreement", "calm disagreement", "good-humoured disagreement"), "This would mean rejecting it"),
    "even": (("even-handed interest", "balanced interest", "fair-minded neutrality"),
             "This would mean weighing it up without coming down on either side"),
    "disappointed": (("mild disappointment", "quiet regret", "gentle dismay"),
                     "This would mean being sorry about how things turned out"),
    "impatient": (("mild impatience", "slight irritation", "some annoyance"), "This would mean finding it tiresome"),
    "hostile": (("sharp criticism", "strong disapproval"), "This would need harsh words, and there are none"),
    "dazzled": (("unlimited enthusiasm", "uncritical admiration"), "This would need praise with no limits at all"),
    "bored": (("complete indifference", "total lack of interest"),
              "Someone who did not care would not weigh the matter so carefully"),
}
# stance: the attitudes that are clearly wrong when it is right
STANCES = {
    "guarded": ("doubt", "disagree", "disappointed", "impatient", "bored", "hostile", "dazzled"),
    "warm": ("doubt", "disagree", "even", "disappointed", "impatient", "bored", "hostile"),
    "doubt": ("guarded", "warm", "even", "bored", "dazzled"),
    "disagree": ("guarded", "warm", "even", "disappointed", "bored", "dazzled"),
    "even": ("warm", "disagree", "disappointed", "impatient", "hostile", "dazzled"),
}
STRONG = ("hostile", "dazzled", "bored")


def _graded(options, passage, world, level):
    """Wrong options are written from plain to close: leave out the closest when Easy, the plainest when Hard.
    An option that depends on a sentence missing from this passage is left out in any case."""
    options = [(fill(text, world), fill(reason, world)) for text, reason, *depends in options
               if all(key in passage for key in depends)]
    return options[:4] if level == "Easy" else options[-4:] if level == "Hard" else options


def _pick_claims(rng, claims, level, n=5):
    """n false statements about different facts as far as possible, near misses first when Hard and last when Easy."""
    left = rng.sample(claims, len(claims))
    picked, used = [], []
    while left and len(picked) < n:
        best = min(left, key=lambda c: (used.count(c[0]), {"Easy": c[3], "Medium": 0, "Hard": not c[3]}[level]))
        left.remove(best)
        picked.append(best)
        used.append(best[0])
    return picked


# n is 0 for the easier and 1 for the harder question of each pair that a subject offers.
# Each of these returns (question, answer, wrong options with reasons, explanation, word to underline or "").
def _detail(rng, s, settings, passage, level, n):
    world = world_of(s, settings)
    if level == "Hard" or rng.random() < 0.6:
        ask = s.joint if level == "Hard" else s.asks[n]
        says = fill(ask.says, world)
        wrong = [(fill(text, world), fill(why(reason, says), world)) for text, reason in ask.wrong]
        return fill(ask.question, world), fill(ask.answer, world), wrong, f"The passage says that {says}.", ""
    fact, answer, says = rng.choice(true_claims(s, settings, passage))
    wrong = _pick_claims(rng, false_claims(s, settings, passage), level, 4)
    question = rng.choice(["According to the passage, which of the following is true?",
                           "Which of the following statements agrees with the passage?",
                           "Which of the following does the passage state?"])
    return question, answer, [(text, reason) for _, text, reason, _ in wrong], f"The passage says that {says}.", ""


def _except(rng, s, settings, passage, level, n):
    false = false_claims(s, settings, passage)
    if level != "Medium":
        false = [c for c in false if c[3] == (level == "Hard")]
    fact, answer, reason, _ = rng.choice(false)
    true = [c for c in true_claims(s, settings, passage) if c[0] != fact]
    wrong = [(text, f"The passage does support this: it says that {says}.") for _, text, says in true]
    question = rng.choice(["According to the passage, all of the following are true EXCEPT:",
                           "Each of the following is supported by the passage EXCEPT:",
                           "The passage supports all of the following statements EXCEPT:"])
    return question, answer, wrong, f"{reason} The other four statements all have support in the passage.", ""


def _main_idea(rng, s, settings, passage, level, n):
    world = world_of(s, settings)
    question = rng.choice(["Which of the following best states the main idea of the passage?",
                           "What is the main point of the passage?", "Which of the following best sums up the passage?"])
    return (question, fill(rng.choice(s.main), world), _graded(s.not_main, passage, world, level),
            "This covers the passage as a whole: its subject, what happened or is explained, and the point the author draws from it.", "")


def _inference(rng, s, settings, passage, level, n):
    world = world_of(s, settings)
    answer, because, *_ = s.infer[n]
    question = rng.choice(["Which of the following can be inferred from the passage?",
                           "The passage suggests which of the following?",
                           "Which of the following conclusions is best supported by the passage?"])
    wrong = _graded(s.not_inferred, passage, world, level)
    return question, fill(answer, world), wrong, fill(because, world), ""


def _vocabulary(rng, s, settings, passage, level, n):
    w = s.words[n]
    here = fill(w.here, world_of(s, settings))
    wrong = [(m[1:], f"This might suit the sentence, but “{w.word}” does not mean it: here {here}.") if m.startswith("~") else
             (m, f"“{w.word[0].upper() + w.word[1:]}” can mean this elsewhere, but here {here}.") for m in w.wrong]
    kind = "phrase" if " " in w.word else "word"
    question = rng.choice([f"As used in the passage, the underlined {kind} “{w.word}” is closest in meaning to:",
                           f"Which of the following could best replace the underlined {kind} “{w.word}” in the passage?",
                           f"In the passage, the underlined {kind} “{w.word}” most nearly means:"])
    return question, w.meaning, wrong, f"The sentence shows the sense that is meant: here {here}.", w.word


def _purpose(rng, s, settings, passage, level, n):
    world = world_of(s, settings)
    p = s.purposes[n]
    what = fill(p.what, world)
    question = rng.choice([f"The author {what} mainly in order to:", f"In the passage, the author {what} chiefly in order to:"])
    return (question, fill(p.answer, world), [(fill(t, world), fill(r, world)) for t, r in p.wrong],
            fill(p.because, world), "")


def _tone(rng, s, settings, passage, level, n):
    world = world_of(s, settings)
    tone, shown = s.tone, fill(s.tone.shown, world)
    stance = fill(tone.stance, world)
    if level != "Hard":
        question = rng.choice(["The author’s attitude towards {} is best described as:",
                               "Which of the following best describes the author’s attitude towards {}?"]).format(fill(tone.target, world))
        if level == "Medium":
            answer, *others = [fill(view, world) for view in tone.views]
            return question, answer, [(view, f"This does not fit, because the author {shown}.") for view in others], f"The author {shown}.", ""
        measured = rng.sample([a for a in STANCES[stance] if a not in STRONG], 3)
        strong = rng.choice([a for a in STANCES[stance] if a in STRONG])
        wrong = [(rng.choice(ATTITUDES[a][0]), f"{ATTITUDES[a][1]}. The author {shown}.") for a in measured + [strong]]
        return question, rng.choice(ATTITUDES[stance][0]), wrong, f"The author {shown}.", ""
    parts = [(fill(tone.first, world), tone.accepts[0]), (fill(tone.second, world), tone.accepts[1])]
    if rng.random() < 0.5:
        parts.reverse()
    (a, yes_a), (b, yes_b) = parts
    views = {
        (True, True): f"The author accepts both that {a} and that {b}.",
        (True, False): f"The author accepts that {a} but doubts that {b}.",
        (False, True): f"The author doubts that {a} but accepts that {b}.",
        (False, False): f"The author doubts both that {a} and that {b}.",
    }
    wrong = []
    for (x, y), text in views.items():
        if (x, y) == (yes_a, yes_b):
            continue
        slips = [f"{'accepts' if yes else 'doubts'} that {part}" for part, said, yes in ((a, x, yes_a), (b, y, yes_b)) if said != yes]
        wrong.append((text, f"The author {' and '.join(slips)}. The author {shown}."))
    wrong.append((f"The author reports the claims that {a} and that {b} without judging either.",
                  f"The author does take a view: the author {shown}."))
    return "Which of the following best describes the author’s view?", views[yes_a, yes_b], wrong, f"The author {shown}.", ""


TOPICS = {
    "Detail": ("detail", _detail, "a detail from"),
    "Main idea": ("main", _main_idea, "the main idea of"),
    "Inference": ("inference", _inference, "an inference from"),
    "Vocabulary in context": ("word", _vocabulary, "the sense of a word in"),
    "Purpose": ("purpose", _purpose, "why the author includes a point in"),
    "Tone and attitude": ("tone", _tone, "the author’s attitude in"),
    "Except": ("except", _except, "the one statement not supported by"),
}


def compose(rng, subject: Subject, topic: str, level: str):
    """One question on one subject: (settings drawn, passage by sentence, Item)."""
    settings = draw_settings(rng, subject)
    n = {"Easy": 0, "Medium": rng.randrange(2), "Hard": 1}[level]  # the easier or the harder question of a pair
    detail = subject.joint if level == "Hard" else subject.asks[n]
    needed = {"Detail": detail.at, "Inference": "".join(subject.infer[n][2:]), "Vocabulary in context": subject.words[n].at,
              "Purpose": subject.purposes[n].at}.get(topic, "")
    passage = write_passage(rng, subject, world_of(subject, settings), level == "Easy", needed)
    question, answer, wrong, explanation, word = TOPICS[topic][1](rng, subject, settings, passage, level, n)
    text = " ".join(passage.values())
    if word:
        before, after = re.split(rf"\b{word}\b", text)
        text = [{"text": before}, {"text": word, "underline": True}, {"text": after}]
    return settings, passage, Item([text, question], answer, wrong, explanation, scenario=subject.id)


def _template(topic: str, structure: str, level: str) -> Template:
    subjects = [s for s in SUBJECTS if s.structure == structure]
    name, _, what = TOPICS[topic]
    return Template(f"reading_{name}_{structure}_{level.lower()}", topic, level,
                    f"Find {what} a passage on {STRUCTURES[structure]}",
                    lambda rng, want: compose(rng, rng.choice(subjects), topic, level)[2])


TEMPLATES = [_template(topic, structure, level) for level in ("Easy", "Medium", "Hard") for topic in TOPICS
             for structure in STRUCTURES]
