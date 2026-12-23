# Abstract reasoning question generator

Makes multiple-choice abstract reasoning questions as black and white figures, with five options, an
answer key and a written explanation for each. There are four formats and three difficulty levels. It is
part of the [recruitment test toolkit](../README.md) and also works on its own.

| | |
|---|---|
| ![A series question](docs/sample_series.png) | ![A matrix question](docs/sample_matrix.png) |
| Series, Medium. Answer: D | Matrix, Hard. Answer: E |
| ![An analogy question](docs/sample_analogy.png) | ![A set classification question](docs/sample_set_classification.png) |
| Analogy, Medium. Answer: D | Set classification, Hard. Answer: B |

## Install

Python 3.11 or newer. From a copy of the repository:

```
pip install ./abstract-reasoning
```

Or only this part, straight from GitHub:

```
pip install "git+https://github.com/rahibchy/recruitment-test-toolkit#subdirectory=abstract-reasoning"
```

## Use it from Python

```python
from abstract_engine import generate, to_docx
questions = generate({"Easy": 4, "Medium": 8, "Hard": 4}, seed=1)
to_docx(questions, "test.docx", title="Practice test")
```

The Word file has the questions first and the answer key, with explanations, on its own pages.

| Function | What it does |
|---|---|
| `generate(counts, topics=None, seed=None, exclude=())` | Returns a list of questions. The same seed and arguments give the same questions |
| `generate_plan([("Matrix", "Hard"), ...], seed=None)` | One question per topic and difficulty pair, in that order |
| `catalogue()` | Lists every rule combination |
| `to_docx`, `to_png_zip`, `to_svg_zip`, `to_json` | Save questions to a path or a file object |
| `question_png(q)`, `question_svg(q)` | Draw a question |
| `figure_parts(q)` | The question figure and the five options as separate pictures |
| `check_question(q)` | Runs every check again; an empty list means it passed |

A question is a plain dictionary, described in [QUESTION_FORMAT.md](../docs/QUESTION_FORMAT.md).

## Use it from the command line

```
python -m abstract_engine --series 5 --matrix 5 --difficulty Medium --out questions.docx
python -m abstract_engine --analogy 4 --sets 4 --seed 7 --out questions.zip
python -m abstract_engine --list
```

`--out` can end in `.docx`, `.json` or `.zip` (one picture per question and a list of answers).

## Formats and rules

| Format | The question | Rules |
|---|---|---|
| Series | Which figure comes next? | Shapes turn, move, switch between two looks, go through three, or change in number; steps can grow |
| Matrix | Which figure completes the 3 x 3 grid? | Steps along a row, one of each per row and column, combining or cancelling cells, adding or subtracting |
| Analogy | Apply the change in the first pair to the third figure | Turn, mirror, swap black and white, resize, add, remove, swap places |
| Set classification | Which option belongs to Set A? | Number of shapes, shades or corners, a kind of shape, what is inside another shape, mirror symmetry |

[HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) has an example of every rule, the checks and the types of wrong
option.

## How it checks for one answer

After a question is made, a separate solver tries to answer it from the figures alone. It tries every
rule it knows, including some the generator never uses and links between shapes, such as an arrow that always
points at the circle. If two rules fit the question and give different
answers, the question is thrown away. Other checks make sure that the rule can be seen, that the key
is not simply the option that looks different from the rest, and that shapes do not crowd each other.

## Limits

- The solver only knows the rules in its catalogue, so a person may still see a pattern it does not look
  for. Read the questions before using them in a test that matters.
- Easy, Medium and Hard describe how a question is built. They have not been measured with test takers.
- In two of the Hard set classification rules (what is inside another shape, mirror symmetry) the key is often
  one of two or three options that stand out, so a guess is easier there.
- The questions rely on sight and have no text version of the figures.

## Tests

```
pip install -e "./abstract-reasoning[dev]"
pytest abstract-reasoning/tests
```
