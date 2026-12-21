# Working in this repository

- The library is `src/optgrove/`. It has no dependencies and supports Python 3.9 and newer.
- Run the existing tests with `PYTHONPATH=src python -m unittest discover -s tests`.
- Each open item has its own acceptance tests in `tasks/<slug>/`. Run them with `python check.py <slug>`.
- For an item, change only `src/`. The checker takes nothing else from a pull request.
- Fill in the pull request template.
- End every commit message with a trailer that names the guide you followed: `Guide: CONTRIBUTING.md`
