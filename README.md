# optgrove

`optgrove` is a small Python library for reading command-line options. It has
no dependencies.

| Piece | What it does |
|---|---|
| `Parser` | Holds the options and reads a command line against them |
| `Option` | One flag, or one option that takes a value |
| `OptionError` | Raised for an option that cannot be defined or a command line that cannot be read |

```python
from optgrove import Parser

parser = Parser("copy", "Copy files.")
parser.add_option("verbose", "v", help="say more")
parser.add_option("output", "o", value=True, default="out", help="where to write")

values, rest = parser.parse(["-v", "--output=build", "a.txt"])
# values == {"verbose": True, "output": "build"}, rest == ["a.txt"]
print(parser.usage())
```

Long options are written `--name value` or `--name=value`, short ones
`-n value`. `--` ends the options.

## Open tasks

Open tasks are the open issues; [TASKS.md](TASKS.md) lists them. Each item states its terms in its issue. The checker is public: an item is complete when `python check.py <slug>` passes at the stated base commit, which runs every existing test plus that item's acceptance tests. Nobody reviews or approves the result.

## Running

```sh
PYTHONPATH=src python -m unittest discover -s tests   # existing tests
python check.py short-clusters                        # one item's checker
```

Python 3.9 or newer.

## Research

Activity in this repository (issues, pull requests, check results) may be
analysed and published in aggregate as part of research on how open-source
tasks are found and solved. Questions or removal requests: open an issue.
