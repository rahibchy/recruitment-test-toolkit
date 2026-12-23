# Question format

Both generators, the import template and the test builder share one shape for a question. It is a plain
Python dict that can be saved as JSON, except for `images`, which holds bytes in memory.

```python
{
    "id": "NUM-4F2A91C0",          # unique; generators derive it from the content, so the same question keeps its ID
    "type": "numerical",           # "numerical", "abstract", or a type of your own, e.g. "critical-reasoning"
    "topic": "Percents",           # abstract reasoning uses the format: "Series", "Matrix", "Analogy", "Set classification"
    "template": "pct_change",      # questions sharing a template are variations of one another; None if not known
    "difficulty": "Easy",          # "Easy", "Medium" or "Hard"
    "stem": [                      # blocks, printed in order
        {"type": "paragraph", "runs": [{"text": "A shop raises ..."}], "indent": False},
        {"type": "bullets", "items": [[{"text": "first note"}]]},
        {"type": "table", "rows": [["Month", "Sales"], ["May", "120"]], "header_rows": 1},
        {"type": "image", "name": "NUM-4F2A91C0.png"},   # a key of "images"
    ],
    "options": [                   # 2 to 6 for imported questions; the generators always make 5
        {"label": "A", "runs": [{"text": "12%"}]},
    ],
    "options_layout": "list",      # "list", or "image" when the options are drawn inside the stem's figure
    "key": "B",                    # label of the one correct option
    "explanation": "...",          # why the key is right; "" if none
    "wrong_reasons": {"A": "..."}, # why each wrong option is wrong; {} if none
    "images": {"NUM-4F2A91C0.png": b"..."},   # {} if none
    "source": "numerical-engine",  # or the imported file's name
}
```

A run is `{"text": str}` with optional `"bold"`, `"italic"` and `"underline"`.

With `options_layout: "image"`, `options` still lists the labels, each with empty `runs`.

## What a generator offers

```python
catalogue() -> list[dict]
    # one entry per template or rule family: {"template", "topic", "difficulty", "description"}

generate(counts, *, topics=None, seed=None, exclude=(), on_progress=None) -> list[dict]
    # counts:      {"Easy": 6, "Medium": 10, "Hard": 4}
    # topics:      only these topics (names as in catalogue()); None means all
    # seed:        the same seed and arguments give the same questions; None picks one at random
    # exclude:     IDs that must not come back
    # on_progress: called as on_progress(done, total)
```

`generate` writes nothing to disk, prints nothing, starts no processes, and raises `ValueError` with a
plain-English message when a request can't be met.
