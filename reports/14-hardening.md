# Slice 14: Codex review 7 findings (self-test isolation, manifest domains, pin count, bill scanner)

Finding TOUR-ACCEPTANCE-NOT-IMPLEMENTED is out of scope (slices 13a-13c ran after review 7). No Lean statement or model
definition changed; no commit was made.

## 1. MUTATION-SELFTEST-CAN-MODIFY-REAL-TREE

- New `tools/selftest_copy.sh`, sourced by the three self-tests that copy the tree and change files:
  `tools/model_correspondence_selftest.sh`, `tools/audit_selftest.sh`, `tools/scanner_selftest.sh`. It runs under the
  caller's `set -euo pipefail`: a failed `mktemp`, `cp` or `cd` stops the self-test. Then it compares `pwd -P` with the
  `pwd -P` of `$tmp/repo` and with the repository root, and stops (`RESULT: FAIL`, exit 1) unless the current
  directory is the copy. A trap removes the copy.
- The three self-tests now use `set -euo pipefail`. Changes that this needed: `grep -c` with no match and the final
  `lake build` in `audit_selftest.sh` have `|| true` (the next check sees a failure); each test of the output uses
  `grep ... <<<"$out"`, not `echo "$out" | grep -q`, because with `pipefail` an early exit of `grep -q` can give the
  `echo` a SIGPIPE and make a match look like no match.
- Test mode: `SELFTEST_BREAK=copy` makes the copy step fail; `SELFTEST_BREAK=cd` keeps the `cd` in the repository.
  Only `tools/selftest_isolation.sh` sets it.
- New `tools/selftest_isolation.sh` (in `tools/all.sh`, and in the file list of `tools/verify.sh`): for each of the
  three self-tests and each break mode, the self-test must exit nonzero and the hash of `git status --porcelain
  --untracked-files=all` plus `git diff` must not change. It compares the state before and after (not
  `git diff --quiet`), so that it also works in a tree with uncommitted changes. Result: 12 of 12 `[ok]`, under 1 s.

## 2. MANIFEST-HISTORICAL-DOMAINS-MISSING

- `tools/cases.py` `python_bounds` now gives a domain entry for `E`, `A`, `RAT`, `PR` and `votes_of`, with the history
  file and the row count (elections.json 60 rows; ratifications.json 27 amendments and 6 unratified proposals;
  presidents.json 47 rows). `PROV` (`PROV = 0`, used by the Entrenchment checks) was also not defined; it is now in
  `DOMAIN_NAMES`.
- New `named_domains()`: each module-level assignment of `tools/cases.py` whose value is not a function, and each
  history name, less the engine names (the engine is in `bounds.engine`). `manifest_problems` fails for each name of
  a `bounds.python` expression that is a named domain and is not in `domains`. It runs on the generated manifest and
  on `data/model_checks.json`.
- Check of the check: with `E` removed from `domains` in `data/model_checks.json`, `python3 tools/cases.py` printed
  `FAIL the entry Elections.examples_majority uses the domain E, which \`domains\` does not define` (and more) and
  `RESULT: FAIL`. The file was then put back.
- `data/model_checks.json` regenerated with `--write-manifest` (6 domain entries added); `data/pins.json` rewritten
  for it (`python3 tools/pins.py --write`, 89 files).

## 3. README-PIN-COUNT-STALE

`tools/pins.py` reports 89 (88 at review 7; slice 13a added `data/tour.json`). README now says 89. `tools/pins.py
--check` now fails unless README.md says "keeps the sha256 of N data files" one time, with N the pin count. Check of
the check: with 88 in README, it printed `README.md says ['88'] pinned data files; there are 89` and `RESULT: FAIL`.

## 4. `tools/gen_bills.py` `declared()`

Not changed; a docstring gives the reason. `declared()` is used only by the "each name declared one time" check of
section 5 and by an informative NOTE. `USC.lean` imports `USC/Text.lean`, `USC/Model.lean` and (through `USC/Lang.lean`)
each generated file, so a name declared two times in one namespace fails `lake build --wfail` in `tools/verify.sh`.
A declaration that the pattern misses can therefore not make a gate pass unseen; the check only reports the problem
earlier.

## Results

- `bash `tools/verify.sh` with an empty the stage file: exit 0, `all gates green`, no Lean warning. In it:
  `tools/all.sh` (now with `tools/selftest_isolation.sh`) `RESULT: all checks passed`; `statements.py --check` 397
  statements the same; `lake build --wfail`; the model correspondence, `model_correspondence_selftest.sh`,
  `scanner_selftest.sh`, `audit.sh` and `audit_selftest.sh` each `RESULT: all checks passed` under
  `set -euo pipefail`.
- `python3 tools/pins.py --check`: 89 files the same. No commit made.

## Not done

- The isolation test proves the refusal for the two injected faults (copy fails; `cd` stays in the repository). It
  does not inject a `mktemp` failure; `set -e` and the `[ -d "$tmp" ]` check cover that case.
