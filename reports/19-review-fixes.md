# Slice 19: the findings of Codex review 10 and Kimi validation 1, and a page freshness check

Spec: the spec of slice 19-review-fixes (not published). Reviews: `docs/design/19-codex-review-10.md`,
`docs/design/19-kimi-validation-1.md`. No theorem statement and no definition changed; the Lean changes are doc
comments only. The doer made no commit and no push.

## The seven items

1. Page freshness (gate gap).
   - `tools/page_fresh.sh` (new): copies `data/`, `reports/`, `site/` and `tools/` to a scratch directory, runs
     `python3 site/build.py` there, and fails unless `site/index.html` of the tree is byte for byte the same. It
     changes no file of the tree.
   - `tools/reproduce.sh:57-59` runs it before the gate (the gate's `tools/all.sh` writes the page again), and
     `tools/reproduce.sh:69` makes a stale page a FAIL. CI runs `tools/reproduce.sh` (`.github/workflows/lean.yml`, job
     `build`), so the check runs in CI.
   - `tools/page_fresh_selftest.sh` (new), on a scratch copy (`tools/selftest_copy.sh`): the check passes on the page as
     it is; fails after a change of `reports/lean-build.md` with no rebuild (the case of commit 0dd9aae); passes after
     `python3 site/build.py`; fails after a change of `site/index.html`. It runs in `tools/all.sh:31`, and
     `tools/selftest_isolation.sh:9` shows that it changes no file of the real tree when its copy or `cd` step fails.
   - The gate (`tools/verify.sh`) does not run `tools/page_fresh.sh`, so a slice that changes a source and
     rebuilds the page in the same change passes as before. On this change: before `python3 site/build.py` the check
     gave `site/index.html is stale`, `RESULT: FAIL`, exit 1; after it, `RESULT: all checks passed`.
   - `REPRODUCING.md:27-30` names the new step.
2. COMPENSATION-EFFECT-OVERCLAIM: `USC/Model/Compensation.lean:166-167`, the doc of `election_at_effect_time_counts`
   now says "can clear the 27th Amendment timing bar at the checkpoint of the election".
3. LEAN-BUILD-STALE-HEAD: `reports/lean-build.md:5-7`, the state line names `bc2abfe` (slice 18d, the newest record)
   and its counts (94 jobs, 431 statements in 38 files, 213 model checks, 98632 oracle rows for 72 definitions, 0
   differences, 1220 theorems examined), and says that a record names a commit, never "HEAD", because "HEAD" goes
   stale. `reports/lean-build.md:723`: the last section is now "State at `ad00351` (after slices 17f and 17g)".
4. P-1: the alternative "an adjournment prevents a return attempted within the ten days (the return to a House not in
   session, the protective return question; see the Omits of `timelyReturn`)" is added to the doc of
   `outcomeOfPresentedBill` (`USC/Model/Presentment.lean:276-279`), to `docs/model-readings.md:876-879` (choice 2) and
   `docs/model-readings.md:923` (the table row), and to row 39 of `reports/faithfulness-v1.md:99`. The two added doc
   lines move the later definitions by two lines, so three line references in `docs/model-readings.md` (lines 869,
   870, 892) now give 282, 301 and 318.
5. P-2: `tools/cases.py:640`, `0 < 1 and` removed; `data/model_checks.json` regenerated
   (`python3 tools/cases.py --write-manifest`: only the `bounds.python` of
   `Compensation.not_must_wait_beyond_election` changes).
6. P-3: `data/tour.json:289`, "some supplied election".
7. Raw code marks: `data/tour.json:315` ("That a law clears means only that …") and `data/tour.json:317` ("Whether a
   law varies the compensation is an input; …"). `tools/tour.py:279-280` fails on a backtick in any string of
   `prose()` (title, hook, scope, answers, "Do not conclude" items, the `says` of each theorem); the self-test case
   "a backtick in the prose" is at `tools/tour.py:375-376`. The required caution key `variesCompensation` of story
   `many-laws` is now `varies the compensation is an input` (`tools/tour.py:50`).

Generated through their tools: `site/index.html` (`python3 site/build.py`, through `tools/all.sh`),
`data/model_checks.json` (`tools/cases.py --write-manifest`), `data/pins.json` (`tools/pins.py --write`: the new hashes
of `data/tour.json` and `data/model_checks.json`).

## Results

- `lake build --wfail USC.Model.Compensation USC.Model.Presentment`: `Build completed successfully (19 jobs).`
- `python3 tools/cases.py`, `python3 tools/tour.py`, `python3 tools/tour.py --selftest` (each case `ok`, with the new
  backtick case), `bash tools/page_fresh_selftest.sh` (4 lines `[ok]`), `bash tools/selftest_isolation.sh`:
  `RESULT: all checks passed`.
- `python3 tools/statements.py --check`: `431 statements in 38 files are the same as in data/statements.json`.
- The full gate: see the next section.

## Full gate

`bash `tools/verify.sh` with an empty the stage file (one run, 1 min 32 s): exit 0, `all gates green`, no Lean
warning in the log.

- `bash tools/all.sh` (in the gate): each line `[ok]`, among them `bash tools/page_fresh_selftest.sh`,
  `python3 tools/statements.py --check` (431 statements in 38 files) and `python3 tools/pins.py --check`;
  `RESULT: all checks passed`. The generated Lean files did not change.
- `lake build --wfail`: `Build completed successfully (94 jobs).`; the model oracle target: 68 jobs.
- Model correspondence: `98632 oracle rows, 98632 expected rows, 72 definitions, 0 differences`; its self-test and the
  scanner self-test: `RESULT: all checks passed`.
- `bash tools/audit.sh`: `checked 1220 theorems`, `1220 theorems examined; the source has 391`,
  `70 ModelOracle declarations examined`, `audit passed`.
- `bash tools/audit_selftest.sh`: each of the 11 lines `[ok]`, `RESULT: all checks passed`.
- After this section: `bash tools/all.sh` again (it wrote `site/index.html` again, because the page contains this
  report), then `bash tools/page_fresh.sh`: `RESULT: all checks passed`.

`tools/reproduce.sh` was not run (it runs the full gate a second time); its new step is `tools/page_fresh.sh`, run
above by itself.

## Not done

- `python3 tools/tour.py --selftest` is not run by the gate (as before this slice); the new backtick case runs only
  when a person runs it.
- `tools/page_fresh.sh` does not run in the gate, by the spec; only `tools/reproduce.sh` (and so CI) runs it.
