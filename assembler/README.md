# Assembler

Builds printable multiple-choice tests from a pool of questions. You describe the test (sections, number of questions, difficulty, number of sets) and it produces, for each set:

- a question paper as a PDF to print and a Word file to edit
- an answer key in both formats: a one-page grid, then explanations if you want them

It also saves a record that rebuilds the same files later.

Each set has the same questions in a different order, arranged so that pages are well filled and no question is split across pages. [How it works](docs/HOW_IT_WORKS.md) describes the rules.

## Install

Needs Python 3.11 or newer. No other programs are needed.

```bash
pip install ./assembler
```

## Use it from Python

```python
from assembler import Section, Source, TestSpec, build, sample_bank

questions = sample_bank()  # 24 sample questions that come with the package

spec = TestSpec(
    title="Verbal Reasoning Test",
    duration_minutes=30,
    sets=2,
    sections=[
        Section("Reading", [Source("reading", 4)]),
        Section("Reasoning", [Source("reasoning", 6)]),
    ],
)
pack = build(spec, {
    "reading": [q for q in questions if q["type"] == "reading-comprehension"],
    "reasoning": [q for q in questions if q["type"] == "critical-reasoning"],
})
pack.save("papers")
print(pack.warnings)
```

A pool can also be a function that makes questions on request, such as `generate` from the numerical and abstract reasoning engines in this repository. Questions are plain dicts in the [shared format](../docs/QUESTION_FORMAT.md).

If something is wrong, `build` raises `AssemblerError`. Its `problems` list gives the field and a plain-English message for each one. `check(spec, pools)` returns the problems it can find without building anything; it doesn't call functions that make questions, and only `build` finds a question too long for a page or a cover with too much on it.

To print a test again, use `rebuild(record)` with the contents of its `record.json`.

## Use your own questions

Write questions in Excel or CSV, one to a row:

| Column | |
|---|---|
| `type`, `difficulty`, `question`, `answer` | Needed. Difficulty is Easy, Medium or Hard; the answer is a letter. |
| `option A` to `option F` | Two to six options. |
| `topic`, `explanation`, `passage` | Optional. |
| `image` | Optional. The file name of a picture supplied with the file. |

`python -m assembler template questions.xlsx` writes a blank workbook with two example rows and a help sheet. Write a price or other formatted number as text, so that it prints as you typed it. Underline, bold and italic are kept from Excel, or can be written as `<u>`, `<b>` and `<i>`.

```python
from assembler import BankStore, import_bank

result = import_bank("questions.xlsx")
for problem in result.problems:
    print(problem)            # e.g. Row 7: The answer is “E”. Use A, B, C or D.

bank = BankStore("questions.sqlite")   # keeps questions between sessions
bank.add(result.questions)             # a corrected question replaces the old one
bank.questions(type="critical-reasoning", difficulty="Hard")
```

## Use it from the command line

```bash
cd assembler
python -m assembler build examples/verbal_test.yaml --bank src/assembler/data/sample_bank.xlsx --out papers
python -m assembler rebuild papers/record.json --out papers-again
```

[`examples/verbal_test.yaml`](examples/verbal_test.yaml) shows the settings. On the command line, a source's pool is a question type from the bank.

## Limits

- At most 200 questions and 26 sets. One correct answer per question.
- A question has to fit on one page.
- Latin, Greek and Cyrillic text, common maths symbols and most currency signs can be printed. Other scripts, such as Bengali, Arabic and Chinese, can't, and neither can the ৳ sign; questions that use them are refused with a message naming the character.
- Print the PDF. The Word files use Cambria and Arial, and their page breaks can differ from the PDF.
- The import template has no way to enter a table. Use a picture of it.
- A passage with several questions is printed again above each one.

## Tests

```bash
pip install "./assembler[test]"
cd assembler
pytest
```

The tests read the finished PDFs back and check every question, option and key in every set against the source.

## Fonts

The PDFs embed Source Serif Pro, Source Sans Pro (both SIL Open Font License) and DejaVu Sans. Their licences are in [`src/assembler/fonts`](src/assembler/fonts).
