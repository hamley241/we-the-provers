# Slice 16: Python minimum, callable manifest domains

## 1. The Python minimum is 3.9

How it was found:

- A search of `tools/*.py` and `site/*.py` for features of 3.9 and later. 3.9 features in use: `ast.unparse`
  (`tools/cases.py`) and `str.removeprefix` (`tools/model_correspondence.py`). 3.10 and later features: none
  (no `match` statement: the only hit is Lean text inside a string in `tools/gen_bills.py`; no `zip(strict=)`,
  `itertools.pairwise`, `int.bit_count`, `X | None` or `list[...]` annotations, `tomllib`, `except*`).
- `bash tools/all.sh` with the macOS system `/usr/bin/python3` (3.9.6) first in `PATH`: `RESULT: all checks passed`.
- `bash tools/all.sh` with Python 3.8.20 (installed with `uv python install 3.8`, removed after the test):
  `tools/cases.py` fails with `AttributeError: module 'ast' has no attribute 'unparse'`. So 3.8 is too old.

Changes:

- `tools/reproduce.sh`: the check is `sys.version_info < (3, 9)`; the messages say "3.9 or later"; a comment
  gives the reason.
- `REPRODUCING.md`: the table says "3.9 or later" and gives the reason. the handoff notes (not published) line 20 said 3.10; it now says 3.9.
- `.github/workflows/lean.yml`: new job `python-minimum` (`actions/setup-python@v5`, `python-version: "3.9"`,
  Node 22) that runs `bash tools/all.sh`. This job has not run yet: it runs on the next push.

## 2. Callable manifest domains are validated

- `named_domains()` in `tools/cases.py` now gives the keys of the domain sources of `python_bounds()`:
  `DOMAIN_NAMES` (with the callable `runs_to`), the history names (`E`, `A`, `RAT`, `PR`, `votes_of`) and `END`,
  less `ENGINE_NAMES`. The old filter with `callable()` is gone.
- New self-test `tools/cases_selftest.sh` (run by `tools/all.sh`, after `tools/cases.py`). It uses
  `tools/selftest_copy.sh`, removes `runs_to` from `domains` of `data/model_checks.json` in the copy, and expects
  `tools/cases.py` to fail with "uses the domain runs_to, which `domains` does not define".
- Result with the new code: `RESULT: all checks passed`. Result with the old `tools/cases.py` (on a copy):
  `RESULT: FAIL`. So the self-test catches the fault.

## Results

- `bash tools/all.sh`: `RESULT: all checks passed` (Python 3.11.17 and Python 3.9.6).
- `tools/verify.sh` with an empty the stage file: exit 0, `all gates green`, no Lean warning (the only lines
  with "warning" are the self-test labels "lake build --wfail fails on a sorry warning" and "the audit fails on a
  warning in Audit.lean").

No Lean statement or model definition changed. No commit.
