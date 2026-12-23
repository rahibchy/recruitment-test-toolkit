# Reasoning question generator

A Python package that writes critical reasoning questions and logic puzzles, each with the answer, an explanation and a
reason why every other option is wrong.

No AI model, question bank or internet connection is involved. Logic puzzles are drawn at random
and solved by the package. Arguments are built from written material that comes with it.

## Types

| Type | The question | Written from | Topics |
|---|---|---|---|
| `critical-reasoning` | A short argument or set of facts | 64 templates, 96 written arguments and situations | Strengthen, weaken, assumption, evaluate, complete the argument, flaw, explain a discrepancy, inference, parallel reasoning |
| `logic-puzzles` | A situation with conditions | 77 templates | Ordering, seating, selection, grouping, matching, scheduling, order and features |

> Four people wait in a queue: Ana, Ben, Cara and Dev. (1) Ana is directly in front of Ben. (2) Cara is last.
> Which one of the following must be true?

Only two orders meet both conditions: Dev, Ana, Ben, Cara and Ana, Ben, Dev, Cara. A statement that holds in both,
such as "Ben is not first", must be true. The generated puzzles have more people and more conditions, and are
checked in the same way.

## Install

You need Python 3.11 or later. To install this package on its own, without the rest of the repository:

```bash
pip install "git+https://github.com/rahibchy/recruitment-test-toolkit#subdirectory=reasoning"
```

Or from a copy of the repository: `pip install ./reasoning`. The only dependency is `python-docx`, for the Word
export.

## Use it from Python

```python
from reasoning_engine import generate, to_docx

questions = generate({"Easy": 6, "Medium": 10, "Hard": 4}, format="critical-reasoning", seed=42)
to_docx(questions, "test.docx")
```

`generate` returns a list of plain dictionaries, described in
[`docs/QUESTION_FORMAT.md`](../docs/QUESTION_FORMAT.md). It also takes `topics=[...]` to use only some topics,
`exclude=[...]` for question IDs that must not come back, and `on_progress=function`. `FORMATS` lists the types
and `catalogue("critical-reasoning")` the templates of one of them. `to_docx`, `to_csv` and `to_json` save to a file path
or an open buffer.

## Use it from the command line

```bash
python -m reasoning_engine critical-reasoning --easy 6 --medium 10 --hard 4 --out questions.docx
python -m reasoning_engine critical-reasoning --list
```

The ending of the file name (`.docx`, `.csv` or `.json`) sets the format. Each run prints its seed; pass it back
with `--seed` to get the same questions.

## How it makes sure there is one answer

- **Logic puzzles:** the engine goes through every possible arrangement and keeps those that meet all the conditions. An
  option is right only if it holds in the way the question asks, and the answer key shows an arrangement that rules
  out each of the others. In the tests a second solver reads the printed puzzle and works it out again.
- **Inference:** the answer is proved from the statements, and for every other option there is a case where the
  statements are true and the option is not.
- **Parallel reasoning:** each argument has a known form, and one option shares it.
- **The other critical reasoning topics:** each argument comes with statements labelled by what they do to it:
  support it, weaken it, state what it assumes, or leave it alone. The options are chosen by label. The labels are
  a person's judgement and code cannot prove them.

## Tests

```bash
pip install -e "./reasoning[test]"
cd reasoning
pytest
```

## Limits

- Logic puzzles vary almost without end. Critical reasoning arguments are written by hand, so a person who sees many
  papers will meet the same argument again with a different question.
- Read the critical reasoning questions before you use them in a test that matters.
- Easy, Medium and Hard describe how a question is built. They have not been measured with test takers.
- English only.
