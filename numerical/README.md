# Numerical question generator

A Python package that writes multiple-choice numerical reasoning questions, each with an answer key, a
worked solution and a reason why every other option is wrong. Use it for recruitment tests, classroom
practice or training material.

The questions come from 85 templates over 20 topics. About one question in four is read from a table. Python picks the numbers and calculates the answer.
No AI model or internet connection is involved.

## Install

You need Python 3.11 or later. To install this package on its own, without the rest of the repository:

```bash
pip install "git+https://github.com/rahibchy/recruitment-test-toolkit#subdirectory=numerical"
```

Or from a copy of the repository: `pip install ./numerical`. The only dependency is `python-docx`, for
the Word export.

## Use it from Python

```python
from numerical_engine import generate, to_docx

questions = generate({"Easy": 6, "Medium": 10, "Hard": 4}, seed=42)
to_docx(questions, "test.docx", title="Numerical reasoning test")
```

`generate` returns a list of plain dictionaries, described in
[`docs/QUESTION_FORMAT.md`](../docs/QUESTION_FORMAT.md). Its options are:

| Option | Meaning |
|---|---|
| `topics=["Percents", "Averages"]` | use only these topics |
| `seed=42` | get the same questions again |
| `exclude=[...]` | question IDs that must not come back |
| `currency="€"` | a symbol, a code such as `"USD"`, or a pattern such as `"{} kr"`; the default is `"$"` |
| `on_progress=function` | called as `function(done, total)` |

`catalogue()` lists the templates. `to_docx`, `to_csv` and `to_json` save to a file path or an open buffer.
The Word file has the questions first, then the answer key and worked solutions on new pages.

## Use it from the command line

```bash
python -m numerical_engine --easy 6 --medium 10 --hard 4 --out questions.docx
python -m numerical_engine --medium 5 --topic "Percents" --currency "€" --out percents.csv
python -m numerical_engine --list
```

The ending of the file name (`.docx`, `.csv` or `.json`) sets the format. Each run prints its seed; pass it
back with `--seed` to get the same questions.

## Topics

| Topic | Easy | Medium | Hard |
|---|---|---|---|
| Percents | Percent change between two amounts | Overall effect of two percent changes in a row<br>Percent increase in a rate that is itself a percentage | Original price before a rise and a discount<br>Last year's total, from this year's figures and each percent change |
| Profit and loss | Units needed to recover a fixed cost | Overall profit or loss when stock is sold at two margins | Marked price that still leaves a profit after a discount<br>Total profit as a percent of total cost, from a table of three products |
| Averages | Value that moved an average to a new level | Average of two groups of different sizes<br>Mean score, from a table of how many people gave each score | Size of one group, from the group averages and the overall average |
| Ratio and proportion | Cost of a different quantity at the same unit price | Joining two ratios that share a term<br>Ratio of two row totals in a table | Pure concentrate needed to strengthen a solution |
| Number properties | How many multiples lie in a range | When three repeating events next fall on the same day<br>Sum of consecutive whole numbers | Zeros at the end of a factorial |
| Linear equations | Two equations in two unknowns | Quantities sold, from the revenue and a difference | One share of a sum divided by linked rules |
| Computational | Charge with a different rate for the first unit<br>Estimated total when each figure is rounded first | Cost of a larger order with a fixed setup fee<br>Number of units, from pay at two rates | Unknown commission rate above a threshold |
| Interest | Annual rate, from the amount repaid at simple interest | Gap between compound and simple interest over two years | Amount after a year compounded every six months |
| Speed, time and distance | When two vehicles driving towards each other meet | Average speed of a there-and-back trip<br>Average speed between two stops, read from a timetable | Speed needed on the second half to reach a target average |
| Time and work | Output in a different time at the same rate<br>Days needed when the number of workers changes | Time taken by two working together<br>Time for three machines together, from a table of past output | One worker's time, from the joint time and the other's |
| Statistics and data interpretation | Growth of a total, read from a table | Average revenue per unit, read from a table<br>Median of an unsorted list | Change in a share of the total, in percentage points |
| Tables and trends | One row's share of a column total<br>Next values of a steady trend | Revenue of one branch, from a table of sales and a table of prices<br>Which row grew by the greatest percent<br>Actual amount, from an index number and one known year | Change in output per worker, from two index numbers<br>Overall percentage, from group sizes and a rate for each group |
| Currency and units | Changing an amount at a rate read from a table<br>How many small containers a large amount fills | Changing between two foreign currencies through a third<br>Fuel used per 100 km, read from a table | Money left after changing it, spending some and changing the rest back<br>Cost of tiling a floor, with mixed units and whole boxes |
| Budgets and costs | What is left of a budget with four headings | Percent by which total spending missed the budget<br>Saving from the cheapest of four quotes | Use at which two price plans cost the same<br>Sales needed to cover fixed costs and reach a target profit |
| Permutation, combination, probability | Number of possible codes when characters may repeat<br>Chance of picking one kind of person, from a two-way table | Teams chosen from two groups<br>Chance that at least one of two independent events happens<br>Chance of drawing two faulty items without replacement | Chance of at least one faulty item in a sample |
| Functions | Value of a quadratic function at a negative number | Value of one function inside another | Unknown coefficient, from a function applied twice |
| Quadratics and polynomials | Larger solution of a quadratic equation | Product of the solutions of a squared bracket | Greatest value of a quadratic profit model |
| Inequalities | Greatest whole number that satisfies an inequality | Solving an inequality with a negative coefficient<br>Greatest difference between two numbers with known ranges | Greatest product of two numbers that may be negative |
| Coordinate geometry | Point on a line, from its slope and intercept | Area of a circle, from the ends of a diameter | Perimeter of the triangle a line makes with the axes |
| Sets | People outside two overlapping groups | People in exactly one of two groups | People in exactly two of three groups |

## How the wrong options are made

Each template lists the mistakes people make with that kind of question, and works out the answer each
mistake leads to. Four of those become the wrong options. For example:

> A company has 20 employees in its Millbrook office with an average monthly salary of $4,400, and 30 employees in its Oakhurst office with an average monthly salary of $6,900. What is the average monthly salary of all 50 employees?

| Option | How someone gets there |
|---|---|
| A. $4,400 | Uses only the smaller office's average. |
| B. $5,400 | Swaps the sizes of the two offices. |
| C. $5,650 | Averages the two averages without weighting them by office size. |
| D. $5,900 | **Correct.** Total pay = 20 × $4,400 + 30 × $6,900 = $295,000. Average = $295,000 ÷ 50 = $5,900. |
| E. $6,900 | Uses only the larger office's average. |

Options are listed from smallest to largest. Where the mistakes allow it, they are chosen so that the answer is not the
only round number, or the only one that is not round. When a test is put together, questions are chosen so that A to
E are correct about equally often.

## Add a template

Templates live in `src/numerical_engine/templates/`, one file per topic. This one could go in `percents.py`:

```python
@template("price_with_tax", "Percents", "Easy", "Price after adding sales tax")
def price_with_tax(rng, d):
    price, rate = rng.randrange(40, 400, 20), rng.choice([5, 10, 15, 20])
    d.fix(price=price, rate=rate)
    tax = F(price * rate, 100)
    item = d.pick(["jacket", "desk", "printer"])
    return Raw(
        stem=[f"A {item} costs {d.money(price)} before tax. What does it cost with {rate}% sales tax added?"],
        answer=price + tax, kind="money",
        wrong=[
            (tax, "Gives the tax instead of the price with tax."),
            (price - tax, "Takes the tax away instead of adding it."),
            (price + rate, "Adds the rate as an amount of money."),
            (price + 2 * tax, "Adds the tax twice."),
        ],
        working=f"Tax = {price} × {rate} ÷ 100 = {d.money(tax)}. Total = {price} + {num(tax)} = {d.money(price + tax)}.",
    )
```

- Draw the numbers from `rng`, then pass them to `d.fix()`. Choose names and wording with `d.pick()` after that.
- Return `None` when the numbers do not work out; the generator draws again.
- Give at least four mistakes that lead to different values. Values that match the answer are dropped.
- `kind` sets how values are printed: `money`, `int`, `num`, `pct`, `profit`, `change`, `frac`, `ratio`, `pi`
  or `text`.

Then add a function with the same name to `tests/solvers.py` that solves the question from its printed text,
update the count in `tests/test_engine.py`, and update the table above.

## Tests

```bash
pip install -e "./numerical[test]"
cd numerical
pytest
```

The tests draw 60 different questions from every template. For each one, a separate solver reads the printed
question and works out the answer again, and exactly one option must match it. The arithmetic in the worked
solutions is recalculated too.

## Limits

- English only.
- Easy, Medium and Hard are labels set in each template, not measured from test results. Review a test before
  you use it for a real decision.
- `currency` changes the symbol, not the amounts. The amounts suit dollars, euros or pounds; in a currency with
  larger numbers they will look small.
- Wrong options are rounded to the same number of decimals as the answer.
- Some templates have few variations: about 100 for the smallest. A large request on one topic can run out, and
  `generate` then raises a `ValueError` that says how many it could make.
- In some templates the answer tends to fall in the same part of the list, because the usual mistakes all lead to larger
  or all to smaller numbers. In a finished test the letters are balanced.
- Currencies in the exchange questions are invented, so that no rate is wrong in the real world.
- Answer letters cannot always be spread evenly in a short test or a test on one topic.
