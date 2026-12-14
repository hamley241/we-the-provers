# Review receipt: whole-repository validation 9

- Reviewer: Codex (`gpt-5.6-sol`), read-only, from a separate worktree at `ad00351`.
- Range: `630db9a..ad00351` (slices 17a to 17g: Article I, Section 7), with the whole repository in view.
- Gate evidence given to the reviewer: `bash `tools/verify.sh` at `ad00351`, `all gates green`, exit 0.
- Verdict: **SHIP**.

## Findings

| Id | Severity | Summary | Status |
|---|---|---|---|
| LEAN-BUILD-REPORT-STALE | minor | `reports/lean-build.md` gave the build as 90 jobs (HEAD builds 92) and had no summary after slices 17f and 17g | Fixed: the state line and a "State at HEAD" section |

## What the reviewer checked independently

- 205 of 205 theorem checks, 68 of 68 model quotations, the manifest, the fingerprints and the pins.
- The Presentment oracle computes the day count in Python and derives the deadline; it does not copy the Lean table.
- Stable constructor tags; boundary, wrong-order and record-field cases; witnesses for all five outcomes and all
  three law paths.
- All six tour stories, the page and all six controls.

## Checks by the owner

- A fresh clone of `ad00351`: `bash tools/reproduce.sh` passes (421 statements, 205 model checks, 94,015 oracle rows,
  0 differences).
- A test change to `otherMeasureClearsArticleI7` makes the comparator fail with 54 differences.
- The tour story in a browser: the weekday control gives 11 days for Sunday and Tuesday and 12 for Wednesday and
  Saturday, with the correct weekdays; no console errors.
- CI green on all seven slice commits.
