# Aptitude Test Toolkit

Make printable aptitude tests with their answer keys. Choose the sections, the difficulty and how many sets
you need, and the app gives you question papers and answer keys as PDF and Word files. It is meant for
recruiters, teachers and trainers, and it runs on your own computer.

![The Build a test page: settings on the left, the finished paper on the right](docs/build-a-test.png)

## Install and start

You need [Python](https://www.python.org/downloads/) 3.11 or newer.

```bash
git clone https://github.com/rahibchy/recruitment-test-toolkit.git
cd recruitment-test-toolkit
pip install -r requirements.txt
streamlit run app.py
```

No git? Use Code > Download ZIP on GitHub, unpack it, open a terminal in that folder and run the last two
commands. If pip says that the environment is externally managed, make a virtual environment first:
`python3 -m venv .venv`, then `source .venv/bin/activate`.

The app opens in your browser with a complete 20-question test already filled in. Change what you like and
press Make test.

## The three parts

### 1. Test builder

Puts a test together from any mix of newly made questions and your own.

- Every set has the same questions in a different order. No question is split across two pages.
- The preview is drawn from the PDF itself, and you can look at any page before you make the test.
- You can add a logo, your own instructions, marks for right and wrong answers, and the details candidates
  fill in.
- Each test comes with a record file. Upload it on the Papers page to print the same test again.

The code is in [`assembler/`](assembler/), which also works from Python and the command line.
[How it works](assembler/docs/HOW_IT_WORKS.md) explains how questions are chosen and pages are filled.

### 2. Numerical question generator

Writes numerical reasoning questions from 59 templates over 17 topics. Python picks the numbers and works out
the answer. Every wrong option comes from a mistake people make, and the answer key says which. No AI model is
involved.

> A company has 20 employees in its Millbrook office with an average monthly salary of $4,400, and 30 employees
> in its Oakhurst office with an average monthly salary of $6,900. What is the average monthly salary of all 50
> employees?

| Option | |
|---|---|
| A. $4,400 | Uses only the smaller office's average. |
| B. $5,400 | Swaps the sizes of the two offices. |
| C. $5,650 | Averages the two averages without weighting them by office size. |
| **D. $5,900** | **Correct.** (20 × $4,400 + 30 × $6,900) ÷ 50 = $5,900 |
| E. $6,900 | Uses only the larger office's average. |

It has its own page in the app, with Word, CSV and JSON downloads. To use it in your own Python code, install
it alone:

```bash
pip install "git+https://github.com/rahibchy/recruitment-test-toolkit#subdirectory=numerical"
```

```python
from numerical_engine import generate, to_docx

questions = generate({"Easy": 6, "Medium": 10, "Hard": 4}, seed=42)
to_docx(questions, "test.docx")
```

More in [`numerical/`](numerical/).

### 3. Abstract reasoning generator

Draws questions in four formats: series, 3 × 3 matrix, analogy and set classification. A separate solver then
tries to answer each question from the figures alone. If it finds two rules that give different answers, the
question is thrown away.

| Series (answer: D) | Matrix (answer: E) |
|---|---|
| ![A series question with five options](abstract-reasoning/docs/sample_series.png) | ![A matrix question with five options](abstract-reasoning/docs/sample_matrix.png) |

It has its own page in the app, with Word, PNG, SVG and JSON downloads. To install it alone:

```bash
pip install "git+https://github.com/rahibchy/recruitment-test-toolkit#subdirectory=abstract-reasoning"
```

```python
from abstract_engine import generate, to_docx

questions = generate({"Easy": 4, "Medium": 8, "Hard": 4}, seed=1)
to_docx(questions, "test.docx")
```

More in [`abstract-reasoning/`](abstract-reasoning/).

## Add your own questions

1. On the Question bank page, download the template. It is an Excel file with two example rows and a help sheet.
2. Write one question to a row and upload the file. A CSV file with the same columns works too. If a row has a
   mistake, the app names the row and says what to fix, and adds the rest.
3. On the Build a test page, add a section and choose your question type under "Take questions from".

To see how it works first, load the 24 sample questions with one click.

## Where your work is kept

By default the app writes nothing to disk. Your questions and tests stay in memory until you reload or close
the page, so download what you need. To keep them on your computer, start the app like this:

```bash
streamlit run app.py -- --save
```

The question bank and every finished test then go into a folder called `local_data`, which git ignores. It
holds answer keys, so keep it private.

## Hosting it for other people

The app only accepts connections from the computer it runs on. To let others in, change `address` in
[`.streamlit/config.toml`](.streamlit/config.toml) or start it with `--server.address 0.0.0.0`. Do not use
`--save` on a shared server: everyone who opens the app would see the same question bank and answer keys.
Without it, each visitor has a separate session. The app has no login of its own.

## Limits

- At most 200 questions and 26 sets in a test. Every question has one correct answer.
- Easy, Medium and Hard are set by how a question is built. They have not been measured with test takers. Read
  a test through before you use it for a real decision.
- Papers can be printed in Latin, Greek and Cyrillic scripts. Others, such as Bengali, Arabic and Chinese, are
  refused with a message that names the character. The generators write in English only.
- Changing the currency changes the symbol, not the amounts.
- Abstract reasoning questions rely on sight and have no text version of the figures.
- Print the PDFs. Page breaks in the Word files can differ.

## Tests

There are four sets of tests: one for the app and one for each part. GitHub runs all four on every push.

```bash
pip install -r requirements-dev.txt
pytest                              # the app
cd numerical && pytest              # one part; the others work the same way
```

The shared question format is described in [docs/QUESTION_FORMAT.md](docs/QUESTION_FORMAT.md).

## Fonts

The app and the papers use Source Sans Pro, and the papers also use Source Serif Pro and DejaVu Sans. Their
licences are in [`static/`](static/) and [`assembler/src/assembler/fonts/`](assembler/src/assembler/fonts/).

---

Designed and built by Rahib Mabsur Chowdhury.
