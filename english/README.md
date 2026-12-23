# English question generator

A Python package that writes five types of multiple-choice English question, each with the answer, an explanation and a
reason why every other option is wrong.

No AI model, question bank or internet connection is involved. The questions are put together from
grammar rules, word lists, sets of facts and passage plans that come with the package.

## Types

| Type | The question | Written from | Topics |
|---|---|---|---|
| `error-identification` | Which underlined part is wrong, if any? | 30 templates, 180 sentence frames | Agreement, tense, pronouns, parallelism, comparisons, prepositions, word choice, adjectives and adverbs, sentence structure, conditionals |
| `sentence-correction` | Which wording is best for the underlined part? | 36 templates, 180 sentence frames | The same, with modifiers and concision |
| `sentence-completion` | Which word or pair of words fits the sentence? | 36 templates, 222 sentence frames | Contrast, cause and effect, definition, example, continuation, degree |
| `rhetorical-synthesis` | Which sentence uses the notes to reach the goal? | 24 templates, 45 sets of facts | Findings, contrast, similarity, reasons, introductions, details, recommendations, change over time |
| `reading-comprehension` | A question about a passage of up to about 200 words | 147 templates, 42 subjects | Detail, main idea, inference, vocabulary in context, purpose, tone, except |

> The scholarship covers <ins>both the journey and the clothes that students needs</ins>.

| Option | |
|---|---|
| A. both the journey and the clothes that students needs | The subject is the plural "students". |
| **B. both the journey and the clothes that students need** | **Correct.** |
| C. both the journey and the clothes what students needs | "What" cannot refer back to a noun such as "clothes", and the verb is wrong. |
| D. both the journey or the clothes what students need | "Both" is paired with "and", not with "or", and "what" is wrong. |
| E. both the journey as well as the clothes what students need | "Both" is paired with "and", not with "as well as", and "what" is wrong. |

## Install

You need Python 3.11 or later. To install this package on its own, without the rest of the repository:

```bash
pip install "git+https://github.com/rahibchy/recruitment-test-toolkit#subdirectory=english"
```

Or from a copy of the repository: `pip install ./english`. The only dependency is `python-docx`, for the Word
export.

## Use it from Python

```python
from english_engine import generate, to_docx

questions = generate({"Easy": 6, "Medium": 10, "Hard": 4}, format="sentence-correction", seed=42)
to_docx(questions, "test.docx")
```

`generate` returns a list of plain dictionaries, described in
[`docs/QUESTION_FORMAT.md`](../docs/QUESTION_FORMAT.md). It also takes `topics=[...]` to use only some topics,
`exclude=[...]` for question IDs that must not come back, and `on_progress=function`. `FORMATS` lists the types
and `catalogue("sentence-correction")` the templates of one of them. `to_docx`, `to_csv` and `to_json` save to a file path
or an open buffer.

## Use it from the command line

```bash
python -m english_engine sentence-correction --easy 6 --medium 10 --hard 4 --out questions.docx
python -m english_engine sentence-correction --list
```

The ending of the file name (`.docx`, `.csv` or `.json`) sets the format. Each run prints its seed; pass it back
with `--seed` to get the same questions.

## How it makes sure there is one answer

- **Grammar:** every mistake comes from a named rule. A frame marks the places where the sentence can go wrong and
  the right form for each, so the engine knows which options are correct and why the others are not.
- **Sentence completion:** each blank has a list of words that fit its clue and a list of words that do not. Only one
  option fits every blank.
- **Rhetorical synthesis:** each option is built from known facts, so the engine can test it against the goal and
  against the notes. One option passes both.
- **Reading comprehension:** a passage is written from a set of facts, and some of them change from one draw to the
  next. A statement that is true of one version of the passage is a wrong option for another.

The tests read the printed questions back and check these rules again on many draws. They also check that guessing by
the longest option, or by the option most like the others, does not pay.

## Tests

```bash
pip install -e "./english[test]"
cd english
pytest
```

## Limits

- The sentences and passages come from frames written by hand. Names, facts, options and questions change, but a person
  who sees many papers will meet the same subjects again.
- Whether a wrong option is truly wrong in ordinary English is a judgement that code cannot prove. Read a test
  through before you use it.
- Easy, Medium and Hard describe how a question is built. They have not been measured with test takers.
- British spelling, and formal written English.
