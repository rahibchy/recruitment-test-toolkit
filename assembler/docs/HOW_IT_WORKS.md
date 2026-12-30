# How it works

The stages run in this order: choose the questions, order them for each set, print, and save a record. The module for each stage is named in brackets.

## Choosing questions (`select.py`)

1. **Difficulty.** Each source's count is split by the section's difficulty mix, or the test's if the section has none. Easy and Hard are rounded to the nearest whole number, halves up; Medium takes the rest. If rounding up overshoots, Easy gives way. With no mix, any difficulty will do.
2. **Pools.** A pool that is a list is checked, and copies of the same question are dropped, even under different IDs. A pool that is a function is called with the exact counts needed and the IDs it has already produced. If some of its questions repeat a template, it is called once more for alternatives.
3. **Templates.** Two questions with the same `template` are variations of one another. Choosing is treated as a matching problem between places on the paper and templates, solved with augmenting paths, so a template repeats only when no choice of questions could avoid it. Repeats are reported as a warning, and so are two questions of one type with the same `scenario` (the same passage or argument). Imported questions that share a passage share a template.

## Ordering the sets (`fitting.py`)

Every set has the same questions. Questions from one source stay together under their directions.

- **Set A** keeps the sections and sources in the order of the specification. Its questions are reordered.
- **Later sets** each get a section order of their own while there are any left, then a different order of sources within sections.
- **Between any two sets**, at most 10% of the questions should have the same number. A test too small for this gets a warning.
- **Options** keep their order unless `shuffle_options` is on. Then, from set B on, they are shuffled, and the key and the reasons for wrong options move with them. A question is left alone if its options are drawn in a picture, or if its text or explanation appears to refer to options by letter or position ("None of these", "Option B", "the answer is C"). It errs on the side of leaving a question alone. It works from wording, so read the answer keys of later sets if your explanations name options in an unusual way.

## Fitting the pages (`layout.py`, `fitting.py`)

Each part of a page is measured with the fonts it will be printed in, so its height is exact. The same function places the parts during the search and for the final PDF.

- A question is never split. A section bar and directions stay with the question below them, and the end mark stays with the last question.
- Options go on one line, in two columns or one to a line, by the width of the longest.
- Questions whose options are drawn in the figure are set in two columns. Figures more than 3.2 times as wide as they are high get the full width.

The order that fills the pages best is found by simulated annealing: 4 searches of 1,500 small changes for each set, fewer if a good order turns up early. The cost counts, from most to least important, the rules that keep sets apart, the number of pages, and the empty space at the foot of pages, where one large gap costs more than several small ones. The search stops after a number of tries, not a length of time, so results don't depend on the speed of the computer.

What space is left on a page is then shared out between its questions, up to a limit. A gap of more than 5 cm is reported as a warning. Sets can differ by a page.

## Records (`build.py`)

`record.json` holds the specification with its seed and logo, the full questions with their pictures, and each set's order and option order. `rebuild()` prints from the record without choosing or searching again, and gives the same files byte for byte with the same version of the assembler and its libraries. A record that no longer matches its reference is refused, which catches damage and accidental edits. The reference is not a signature: someone who sets out to change a record can work it out again. A record can't name files to read or places to write.

The reference on every cover and answer key is taken from a hash of the record, so a key can be matched to its papers.

A seed gives the same test again only from the same specification and pools. To reprint a test, keep its record.
