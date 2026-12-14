# Slice 15a: reproducibility for a stranger

No Lean statement or model definition changed; no commit was made.

## What changed

- New `tools/reproduce.sh`:
  1. checks `git`, `python3` (3.10 or later; prints the version found), `node` (15 or later: the tools use `&&=` and
     `||=`, which need Node 15, and top-level `await` and `node:` imports in ES modules; tested with 22 and 26), and
     `elan` and `lake` with the Lean version in `lean-toolchain` (4.36.0). For each one that is missing it prints
     `MISSING:` and the install command (Homebrew and apt, with the download page), then `RESULT: FAIL` and exit 1;
  2. prints `git rev-parse HEAD` and whether the tree is clean (if not, the list of changed paths);
  3. runs `tools/verify.sh` (it does not copy the gate steps). With an empty or no the stage file, the gate runs
     `tools/all.sh`, `lake build --wfail`, the model oracle and `tools/model_correspondence.py`, the self-tests and
     `tools/audit.sh`, and stops at the first failure. If the stage file is not empty, the script stops with a clear
     message; it also fails if the log has no `-> the audit fails on each bad form` heading (the last full-gate step);
  4. prints the summary: the commit, the statement count, the theorems that the audit examined, the model checks
     (`data/model_checks.json`), the oracle rows, and `RESULT: all checks passed` or `RESULT: FAIL`. Each count must
     be present and in the expected form; if one cannot be read, the script prints `could not read the count: <name>`
     and the result is `RESULT: FAIL`.
  At the end it fails if a step changed the tree: on a clean tree `git status --porcelain -uall` must be empty; on a
  tree with uncommitted changes the hash of the status, `git diff HEAD --binary` and the untracked files must not
  change (the method of `tools/selftest_isolation.sh`).
- New `REPRODUCING.md`, linked from the top of `README.md`: what "reproduce" means, the prerequisites, the one
  command, the time, the expected final lines, the worked example `tenure_le_ten_years` (tour sentence, theorem,
  fingerprint of `USC/Model.lean` in `data/statements.json`, the exhaustive check in `data/model_checks.json`, the
  quotation `held_or_acted` in `data/model_cites.json`), the review method, the release checklist.
- `.github/workflows/lean.yml`: the step-by-step copy of the gate is replaced by one step, `bash tools/reproduce.sh`.
  The checkout, Node 22 and the elan install stay (they are the prerequisites). The old `git diff --exit-code` step is
  covered by the tree check of the script.

- `site/index.html` (generated): `site/build.py` lists `reports/*.md` in the page, so this report changes it. A
  second `bash tools/all.sh` gives no further change.

## Problem: `tools/verify.sh` could not be changed

The doer could not edit `tools/verify.sh` (a protected file). The first plan was a `VERIFY_FULL=1` variable that
makes the gate ignore the stage file. Instead the script needs the stage file to be empty or absent, which it is
in the repository (the file is tracked and empty). The script does not read or write the file otherwise.

## Results (2026-12-11, macOS, Python 3.11.17, Node 26.13.1, Lean 4.36.0)

`bash tools/reproduce.sh` on this checkout (with the uncommitted changes of this slice), exit 0, 1 min 5 s:

    == summary
    commit: a70dfe0fd4952aeb74e872ec1408a0f571169ac6
    397 statements in 36 files are the same as in data/statements.json
    1095 theorems examined; the source has 357
    195 model checks in data/model_checks.json
    76607 oracle rows, 76607 expected rows, 51 definitions, 0 differences
    RESULT: all checks passed

A fresh `git clone` into `/tmp/usc-fresh` (no `.lake/`) with the changes of this slice in a local commit: `tree: clean`,
the same counts, `RESULT: all checks passed`, exit 0, 1 min 26 s.

A prerequisite is missing (`PATH=/usr/bin:/bin HOME=/nonexistent bash tools/reproduce.sh`), exit 1:

    == prerequisites
    git: git version 2.50.1 (Apple Git-155)
    MISSING: python3 3.10 or later (found 3.9.6)
      install: brew install python@3.12 / sudo apt install python3.12 (or https://www.python.org/downloads/)
    MISSING: node 15 or later
      install: brew install node@22 / sudo apt install nodejs (check that it is 15 or later; else https://nodejs.org/, 22 LTS)
    MISSING: elan and lake
      install: curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
    a prerequisite is missing
    RESULT: FAIL

A step changes the tree (in the throwaway clone, a committed line in `tools/all.sh` appends to `NOTICE.leanvidhan`),
exit 1:

    == summary
    a step changed the tree:
     M NOTICE.leanvidhan
    ...
    RESULT: FAIL

The first run on this checkout also gave this failure: the doer edited `README.md` and the workflow while it ran.

## Not done

- CI on GitHub was not run (no push). The Node minimum (15) comes from the syntax; only Node 22 and 26 were run.
- The time for the first elan toolchain download is not measured (the toolchain was already installed).
