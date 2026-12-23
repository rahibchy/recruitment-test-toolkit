# How it works

Every question starts as a rule, not as a picture. The engine picks rules at random from the catalogue
below, draws the figures they give, builds four wrong options with known mistakes, and then runs the
checks. If any check fails, the design is thrown away and a new one is drawn.

## Figures

A figure is a square frame with up to nine places: a 3 x 3 grid. The shapes are circle, square, triangle,
diamond, pentagon, chevron, bar, line and arrow. A shape has a size (small, medium, large), a shade
(white, grey, black; lines and arrows have none) and a direction. Everything is black, grey or white, so
questions print well without colour. Pentagons are never turned, because a turned pentagon is hard to
tell from an upright one.

## Rules

### Series

Five figures are shown and the sixth is asked for. Each rule acts on one shape.

| Rule | Example |
|---|---|
| Turn | The arrow turns 45° clockwise at each step |
| Move | The circle moves one corner clockwise at each step, or one place around the edge |
| Switch | The square switches between black and white |
| Count | The number of diamonds goes up by one (Easy only) |

In Medium and Hard one rule may be slow: it acts at every second step only.

### Matrix

A 3 x 3 grid with one empty cell.

| Rule | Example |
|---|---|
| Step | From left to right, each cell has one shape more than the cell before it |
| One of each | Every row and every column has one black, one grey and one white cell |
| Combine | The third cell has every place filled in the first or the second cell |
| Cancel | The third cell has the places filled in only one of the first two cells |
| Add or subtract | The third cell has as many shapes as the first two together |

### Analogy

The first figure changes into the second; the same change is applied to the third. Easy uses one change,
Medium two and Hard three.

| Change | Example |
|---|---|
| Turn or mirror | The whole figure is turned 90° clockwise |
| Swap shades | Black shapes become white and white shapes become black |
| Size | Every shape gets one size larger |
| Remove or add | The triangle is removed; a small grey bar is added at the top |
| Swap places | The circle and the square swap places |

### Set classification

The six figures in Set A follow a rule that none of the six in Set B follow. One option belongs to Set A.

| Level | Set A and Set B |
|---|---|
| Easy | Set A has a fixed number of shapes and Set B has other numbers |
| Medium | Set A has a fixed number of black shapes and Set B has other numbers; or Set A always contains one kind of shape and Set B has a fixed number of shapes, or of black shapes |
| Hard | Set A has as many black shapes as white, a fixed total number of corners, one shape inside another, or left and right sides that mirror each other |

`python -m abstract_engine --list` prints every combination the engine can make.

## Checks

A question is used only if it passes all of these. The code is in `checks.py` and `solvers.py`.

**One answer.** A solver looks only at the figures a test taker sees, not at the rules used to make them.
It tries every rule in its catalogue, including some the generator never uses, such as "only the circle
turns", "white becomes black" and "everything becomes large". If the rules that fit the question lead to
different answers, the question is rejected, even when the second answer is not among the options. For
set classification, the solver looks for every property that is true of all of Set A and none of Set B,
including loose ones such as "more than two shapes" or "an odd number of shapes". If a wrong option has
such a property, the question is rejected.

**The rule can be seen.** In a series, each rule must act at least three times (twice if slow). In a
matrix, each rule must show in the two complete rows.

**The options give few clues.** All five options are different. The key is not the only option with its
own shape, shade, size, place, direction or number, and it never has the most features in common with
the other options on its own. In a series, at least one wrong option repeats a figure from the question;
above Easy, the key does not.

**Wrong options are near misses.** Each differs from the key in one or two features and carries a named
mistake.

**The figures are clear.** Shapes keep a minimum size and distance from each other and from the frame.

The same checks can be run on a saved question with `check_question(question)`.

## Wrong options

| Code | Mistake |
|---|---|
| D01 | Breaks one rule, or changes something that should stay the same |
| D02 | Applies a step rule no times or twice |
| D03 | Goes the wrong way |
| D04 | Copies a figure from the question |
| D05 | Applies the rule to the wrong shape |
| D06 | Combines in the wrong way, for example adds instead of subtracts |
| D07 | Has the right shapes in the wrong places |
| D08 | Fits Set B's rule |
| D09 | Fits neither set (not used when Set B is any other number) |

The codes are stored in `question["figure"]["dcodes"]`; two codes joined by a plus sign mean two mistakes.
`wrong_reasons` says the same in words.

## Difficulty

| | Rules | Shapes per figure | Wrong options |
|---|---|---|---|
| Easy | 1 to 2 | 1 to 3 | At least one feature away from the key |
| Medium | 2 to 3 | 2 to 4 | At least two of them break only one rule |
| Hard | 3 to 4 | 3 to 6 | Each has a single mistake |

These numbers are for series. Hard matrix questions that combine, cancel or add need only two rules, and
set classification has one rule for Set A at every level. The levels describe how a question is built. They have
not been measured with test takers.

## Limits

- The solver can only find rules in its catalogue. It does not look for links between shapes, such as an
  arrow that always points at the circle. Read questions before using them in a test that matters.
- When Set A's rule is a shape inside another, or matching left and right sides, the key is the only option
  with that feature, so a test taker may spot it without studying the sets.
- Drawings come from the same data as the checks, so a mistake in the drawing code would not be caught by
  the solver. The tests check that the SVG holds every line and shape it was given and that each direction
  of a shape looks different, but only a person can judge whether a picture reads well.
