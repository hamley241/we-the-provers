# Lean build record

Each compile error of the first Lean builds and its correction. Toolchain: `leanprover/lean4:v4.36.0`, core only.

State at `v1.0.0` (the first public release): all modules compile (`lake build --wfail`, 100 jobs), 436 statements
in 41 files, 218 model checks, 99400 oracle rows for 72 definitions with 0 differences, and the axiom audit passes
(1230 theorems examined). A record names a commit or a release tag, never "HEAD", because "HEAD" goes stale. The
commit hashes in the older sections below are of the development history before the first public release, which is
not published.

## Slice 01: `USC.Text`, `USC.Model`

Command: `lake build USC.Text USC.Model` (first build of a file under `USC/`), then `bash `tools/verify.sh`.

Result: `Build completed successfully (15 jobs)`. The gate printed `all gates green` and exited 0.

| Module | Errors | Warnings | Change |
|---|---|---|---|
| `Leanvidhan.Kernel.Text`, `History`, `Syntax`, `Cite`, `Search` | 0 | 0 | none |
| `USC.Text` | 0 | 0 | none |
| `USC.Model` | 0 | 0 | none |

Compile errors: none. Thus there is no correction to list.

- `tools/check.py` printed `RESULT: all checks passed` and wrote `USC/Text.lean` with the same bytes as the committed file (`git status` showed no change).
- `python3 tools/statements.py --check`: 365 statements in 36 files are the same as in `data/statements.json`. No statement changed.
- No file under `USC/`, `tools/`, `data/` or `Leanvidhan/` was changed in this slice.

Predictions of `reports/V2.md` for this slice:

- W1 (`decide +kernel` on `X.on d = none` and on the `some false` form in `USC/Text.lean`): compiled. The fallback was not necessary.
- `USC/Model.lean`, 19 theorems: compiled, as predicted.
- E4: the first build wrote `lake-manifest.json` (no packages). It is not committed in this slice; slice 05 has that step.

## Slice 02: `USC.Rules`

Command: `lake build USC.Text USC.Model USC.Rules` (first build of the files under `USC/Rules/`), then `bash `tools/verify.sh`.

Result: `Build completed successfully (41 jobs)`. The gate printed `all gates green` and exited 0.

| Module | Errors | Warnings | Change |
|---|---|---|---|
| `USC.Rules.Basic` | 0 | 0 | none |
| `USC.Rules.Opening`, `ArticleI` to `ArticleVII`, `Amendments1_10`, `Amendments11_19`, `Amendments20_27` | 0 | 0 | none |
| `USC.Rules` | 0 | 0 | none |

Compile errors: none. Thus there is no correction to list.

- `tools/gen_rules.py` was not changed. `python3 tools/rules.py` and `python3 tools/gen_rules.py` printed `RESULT: all checks passed` and wrote the files under `USC/Rules/` with the same bytes as the committed files (`git status` showed no change).
- `python3 tools/statements.py --check`: 365 statements in 36 files are the same as in `data/statements.json`. No statement changed.
- `USC/Rules.lean` proves `how_many_rules` = 473 and `how_many_read` = 53. Each of the 11 group files has its `_readings_quote` and `_readings_complete` theorems.
- Time: each group file compiled in 2.5 s or less (`ArticleI`, the largest, 2.5 s). No group was split.

Predictions of `reports/V2.md` for this slice:

- "No error is predicted; the files have the reference form": correct.
- `Reading.quotes` (the `match` on `r.article.on r.day`): `decide +kernel` reduced it in each group. No fallback was necessary.

## Slice 03: `USC.Lang`

Command: `lake build USC.Lang` (first build of `Leanvidhan/Lang/`, `USC/Charter.lean`, `USC/Bills/` and `USC/Tests/Mutation.lean`), then `bash `tools/verify.sh`.

Result: `Build completed successfully (35 jobs)`. The gate (stage `USC.Text`, `USC.Model`, `USC.Rules`, `USC.Lang`; 63 jobs) printed `all gates green` and exited 0.

| Module | Errors | Warnings | Change |
|---|---|---|---|
| `Leanvidhan.Lang.Bill`, `Leanvidhan.Lang.Test` | 0 | 0 | none |
| `USC.Charter` | 0 | 0 | none |
| `USC.Bills.ERA`, `ChildLabor`, `Corwin`, `DCVotingRights`, `HypRepeal22`, `HypPresidentAge30` | 0 | 0 | none |
| `USC.Tests.Mutation` | 0 | 0 | none |
| `USC.Lang` | 0 | 0 | none |

Compile errors: none. Thus there is no correction to list.

- `tools/gen_bills.py` was not changed. `Leanvidhan/Lang/*` and `NOTICE.leanvidhan` were not changed.
- `python3 tools/bills.py`, `python3 tools/mutation.py`, `python3 tools/gen_bills.py` and `node tools/expected_check.mjs` printed `RESULT: all checks passed` and changed no generated file (`git status` showed no change).
- `python3 tools/statements.py --check`: no statement changed.
- `USC/Charter.lean`: 60 `test` declarations, each proved.
- Time: `USC.Charter` 2.3 s, each bill file 3.5 s or less, `USC.Tests.Mutation` 0.9 s.

Tests that fall for each bill: Lean (`#test` output of the build) against Python (`outcome.fall` in `data/expected.json`).

| Bill | Lean `#test` | `data/expected.json` | Equal |
|---|---|---|---|
| `ERA` | 60 tests, 60 still hold, 0 would no longer: none | `[]` | yes |
| `ChildLabor` | 60 tests, 60 still hold, 0 would no longer: none | `[]` | yes |
| `Corwin` | 60 tests, 60 still hold, 0 would no longer: none | `[]` | yes |
| `DCVotingRights` | 59 still hold, 1 would no longer: `district_has_electors` | `["district_has_electors"]` | yes |
| `HypRepeal22` | 58 still hold, 2 would no longer: `two_term_limit`, `two_years_of_another_term` | `["two_term_limit", "two_years_of_another_term"]` | yes |
| `HypPresidentAge30` | 59 still hold, 1 would no longer: `president_age_35` | `["president_age_35"]` | yes |

Mutation theorems in `USC/Tests/Mutation.lean` against `python3 tools/mutation.py` (`data/mutation.json`):

| Theorem | Lean | Python | Equal |
|---|---|---|---|
| `how_many` | 189 mutants | 189 mutants | yes |
| `none_survive_in_force` | no survivor in a provision in force | 0 survivors in force | yes |
| `one_survives` | 1 | 1 survivor | yes |
| `the_survivor` | `survivors am18 = [(0, Mutation.typoNew)]` | am18 edit 0 (create) typoNew | yes |

Known risks of `reports/C.md` and predictions of `reports/V2.md` for this slice:

- Risk 1, W6 (`strike am23`, `strike am22`): compiled. `DCVotingRights_am23_gone` and `HypRepeal22_am22_gone` are proved. No change to `Bill.lean` was necessary.
- Risk 2 (id "m28" of a created provision): display only. It caused no error and it is not in the `#test` output.
- Risk 3 (`test` and `bill` become reserved words): no conflict in the files of this slice or in the modules of slices 01 and 02 that the gate builds.
- Risk 4, W7 (`the_survivor`, equality of `List (Nat × Mutation)` in `decide +kernel`): compiled.
- W1 (`X.on d = none` in the two `_gone` theorems): compiled. The fallback was not necessary.

## Slice 04: `USC.Models`

Command: `lake build USC.Models` (first build of the files under `USC/Model/` and `USC/Cases/`), then `bash `tools/verify.sh`.

Result after the correction: `Build completed successfully (39 jobs)`. The gate (stage `USC.Text`, `USC.Model`, `USC.Rules`, `USC.Lang`, `USC.Models`; 87 jobs) printed `all gates green` and exited 0.

| Module | Errors | Warnings | Change |
|---|---|---|---|
| `USC.Model.Ribbon`, `Entrenchment`, `Elections`, `Apportionment` | 0 | 0 | none |
| `USC.Model.Sunsets` | 3 (2 theorems) | 0 | 2 proofs corrected |
| `USC.Model.Succession` | 0 | 2 | none |
| `USC.Cases.ElectorsTie`, `OneShort`, `TenYears`, `ThirtyThousand`, `TwoHundredYears` | 0 | 0 | none |
| `USC.Models` | 0 | 0 | none |

Compile errors and corrections:

| Place | Error | Cause | Correction |
|---|---|---|---|
| `USC/Model/Sunsets.lean:114`, `october_is_after` | `omega could not prove the goal` (a possible counterexample `1015 ≤ r - 10000*(r/10000) ≤ 9999`) | `octoberAfter` has the type `Day → Day`. After `unfold octoberAfter` and `split`, the hypothesis `r % 10000 < 1015` is a comparison on `Day` (`abbrev Day := Nat`). `omega` did not use it as a fact about `Nat`. | `unfold octoberAfter Day` in place of `unfold octoberAfter`. The proof is then `split <;> omega`, as before. |
| `USC/Model/Sunsets.lean:119`, `october_within_a_year` | `omega could not prove the goal: No usable constraints found` (two times, one for each branch) | The same cause. Here the goal `octoberAfter r ≤ r + 10000` is also a comparison on `Day`. | The same correction. |

Warnings (not corrected, the proofs compile): `USC/Model/Succession.lean:160` `if_neg` is deprecated (use `ite_eq_right`); line 168 `if_pos` is deprecated (use `ite_eq_left`).

- No statement changed. `python3 tools/statements.py --check`: 365 statements in 36 files are the same as in `data/statements.json`.
- `python3 tools/cases.py`: 144 theorems in 11 Lean files, 144 have a check, `RESULT: all checks passed`. `tools/cases.py` was not changed.
- `python3 tools/history.py`: `RESULT: all checks passed`.
- No `cite` and no `speaks` string was changed.

Predictions of `reports/V2.md` for this slice:

- B2 (`TwoHundredYears.only_three_today`, string equality in the kernel): compiled. The fallback was not necessary.
- W2, W3 (`Succession`, `by decide` and line 79): compiled. The fallback was not necessary.
- W4, W5 (`ThirtyThousand.what_the_words_allow`, the two `Iff.rfl`): compiled. The fallback was not necessary.
- C3, C4 (`tools/cases.py`, the checks of `first_step_looks_harmless` and `four_majorities_impossible`): the file already had the stronger checks before this slice. No change.
- The two `omega` errors in `Sunsets` were not predicted.

## Slice 05: the full build (`USC`) and the audit

Commands: `lake build` (default target `USC`), `bash tools/audit.sh`, then `bash `tools/verify.sh` with an empty the stage file.
Date: 2026-12-11. Machine: macOS, arm64. `lean --version`: `Lean (version 4.36.0, arm64-apple-darwin24.6.0, commit 611c117b)`. Core only, no packages.

Result: `Build completed successfully (90 jobs)`. `bash tools/audit.sh` printed `audit passed`. The gate printed `all gates green` and exited 0.

| Part | Errors | Warnings | Change |
|---|---|---|---|
| `USC` (the root: `USC.Text`, `USC.Model`, `USC.Rules`, `USC.Lang`, `USC.Models`) | 0 | 2 (the two deprecation warnings of slice 04 in `USC/Model/Succession.lean`; slice 08 removed them) | none |
| `Audit.lean` | 0 | 0 | none |
| `tools/audit.sh` | 2 (in the script, not in Lean) | 0 | 2 lines corrected |

Compile errors: none. No Lean file was changed in this slice.

What the kernel checked (numbers after slice 09; before slice 07: 365 statements, 3,367 lines, 213 theorems; after slice 08: 379 statements, 3,511 lines, 227 theorems): 397 statements in 36 files under `USC/` (3,716 lines): 245 theorems, 86 citations, 60 tests, 6 bills.
There are also 25 theorems in the unchanged copies under `Leanvidhan/`. No `sorry`, no `native_decide`, no new axiom.

Corrections to `tools/audit.sh`:

| Place | Problem | Cause | Correction |
|---|---|---|---|
| `tools/audit.sh:13` | On macOS the script printed `grep: empty (sub)expression` and then `audit passed`. | The pattern `'^(propext|Classical.choice|Quot.sound|)$'` has an empty alternative. BSD `grep` refuses it (exit 2). Because of `|| true`, the list of unexpected axioms was then always empty. Thus on macOS the audit could not fail on an axiom. GNU `grep` (CI) accepts the pattern. | The pattern is now `'^(propext|Classical.choice|Quot.sound)?$'`. It has the same meaning and each `grep` accepts it. Test: the input `[propext, sorryAx]` now gives `sorryAx`; the input `[propext, Quot.sound]` gives nothing. |
| `tools/audit.sh:10` | When `lake env lean Audit.lean` failed, the script stopped with exit 1 only because of `set -e`, and it did not print the output. Lean writes its error messages to the standard output, thus the cause was not visible. | The line was `out=$(lake env lean Audit.lean)`. The status of the command was not examined in the script. | The line is now `if ! out=$(lake env lean Audit.lean); then echo "$out"; echo "Audit.lean does not compile"; exit 1; fi`. Test: with one unknown name added to `Audit.lean`, the script prints the Lean error and `Audit.lean does not compile`, exits 1, and does not print `audit passed`. With the correct file it prints `audit passed` and exits 0. |

Audit output (`lake env lean Audit.lean`). Each of the 15 names in `Audit.lean` exists; no name was corrected.

    'Vidhan.Text.splice_bytes' depends on axioms: [propext, Quot.sound]
    'Vidhan.Article.ok_sound' depends on axioms: [propext]
    'Vidhan.US.constitution_ok' depends on axioms: [propext]
    'Vidhan.US.ratify_50' depends on axioms: [propext, Classical.choice, Quot.sound]
    'Vidhan.US.blocking' depends on axioms: [propext, Quot.sound]
    'Vidhan.US.one_winner' depends on axioms: [propext, Quot.sound]
    'Vidhan.US.tenure_le_ten_years' depends on axioms: [propext, Quot.sound]
    'Vidhan.US.ten_years_possible' depends on axioms: [propext, Quot.sound]
    'Vidhan.US.Entrenchment.stands_iff' depends on axioms: [propext]
    'Vidhan.US.Entrenchment.words_alone_fall' depends on axioms: [propext]
    'Vidhan.US.Entrenchment.implied_stands' does not depend on any axioms
    'Vidhan.US.Elections.at_most_one_winner' depends on axioms: [propext, Quot.sound]
    'Vidhan.US.Elections.tie_538' depends on axioms: [propext]
    'Vidhan.US.Elections.election_1800' depends on axioms: [propext]
    'Vidhan.US.Elections.election_1824' depends on axioms: [propext, Quot.sound]

Only `propext`, `Classical.choice` and `Quot.sound` appear.

- No statement changed. `python3 tools/statements.py --check`: 365 statements in 36 files are the same as in `data/statements.json`.
- `bash tools/all.sh`: `RESULT: all checks passed`. The only generated file that changed is `site/index.html`, because the page contains this report.
- `lake-manifest.json` (no packages) is in the repository.

CI (`.github/workflows/lean.yml`): the workflow was not changed. The runs for the commits of slices 01 to 03 failed in the step "Lean kernel check" on `USC.Model.Sunsets`, the two `omega` errors that slice 04 corrected. The run for the commit of slice 04 (`4fbeee6`, run 48835661583) is green: all steps passed on `ubuntu-latest`, with the full `lake build` and the audit. The run for the commit of this slice (`38c23e1`, run 48836517969) is also green: each step passed on `ubuntu-latest`, with "Python and JavaScript engines", "Lean kernel check" (the full `lake build`) and "Audit" (`tools/audit.sh` with the two corrections). A later commit records this result; it changes only this report and `site/index.html`.

Predictions of `reports/V2.md` for this slice:

- "Each of the 15 names exists; only `propext`, `Classical.choice` and `Quot.sound` are expected": correct.
- E3 (no root file `Leanvidhan.lean`): the default target `USC` builds. No script builds the target `Leanvidhan`.
- E8 (Node version in CI): the workflow already sets Node 22.

Not done in this slice (not necessary for the build or the audit): the more audit lines of E2, the doc comments of E6, the numbers in `reports/C.md` (E7).

## Codex validation findings

An independent Codex validation of the full build (2026-12-11, model gpt-5.6-sol, verdict CHANGES) found two problems. This section lists each change.

### Finding 1 (major): the audit can miss proof escapes

| File | Change | Reason |
|---|---|---|
| `tools/audit.sh` | The search covers `USC`, `USC.lean`, `Leanvidhan` and `Audit.lean`. Before, it covered only `USC` and `USC.lean`. | A `sorry` or an axiom under `Leanvidhan` was not found. |
| `tools/audit.sh` | The patterns are now the word `axiom` after the start of a line or after a space (this finds an indented `axiom`, `private axiom`, `protected axiom`) and the word `extern` in any position (this finds `@[ extern "x"]`). | The old patterns `^axiom ` and `@\[extern` missed these forms. |
| `tools/audit.sh` | The lines with `implemented_by` in all Lean sources must be exactly one line: the `evalWords` line of `Leanvidhan/Kernel/Cite.lean`. | The old check compared only the file names. A second `implemented_by` in `Cite.lean`, or one with a space after `@[`, was not found. |
| `Audit.lean` | The file is now a meta program. It gets from the environment each theorem of the modules with the root `USC` or `Leanvidhan`, and it collects the axioms of each one. It fails if an axiom is not `propext`, `Classical.choice` or `Quot.sound`, and it gives the name of the theorem. It also fails if one of these modules declares an axiom. It prints the modules and `checked N theorems`. | The old file printed the axioms of only 15 theorems. |
| `tools/audit.sh` | The list of modules that `Audit.lean` prints must be the same as the list of `.lean` files under `USC`, `USC.lean` and `Leanvidhan`. | A file that `USC.lean` does not import is not in the environment. Without this check, its theorems would not be examined. |
| `tools/audit.sh` | The number N must be larger than 0 and not smaller than the number of `theorem` and `cite` lines in the source. | The audit must fail if the list is empty or too small. N is larger than the source number because Lean also makes theorems (for example equation theorems). |
| `tools/audit_selftest.sh` (new) | It copies the repository to a temporary directory. It adds each bad form, one at a time, and runs `tools/audit.sh`. The audit must exit non-zero, and its output must show the expected cause. The five forms: an indented `axiom`; a `sorry` under `Leanvidhan`; `@[ extern "x"]`; a second `implemented_by` in `Cite.lean`; a theorem that uses `sorryAx` directly (no pattern finds it, only `Audit.lean` does). Then it checks that the audit passes on the copy with no change. | A test that the audit fails closed. |
| `tools/verify.sh` | Near the start, with no condition on the stage file, it exits 1 if `tools/audit.sh` or `tools/audit_selftest.sh` does not exist. With an empty stage it runs the audit and then the self-test after the build. The first search in this file uses the same patterns and the same four paths as `tools/audit.sh`. | The gate skipped the audit when `tools/audit.sh` did not exist. |
| `.github/workflows/lean.yml` | The step "Audit" runs `bash tools/audit.sh` with no condition. A new step "Audit self-test" runs `bash tools/audit_selftest.sh` after it. | The workflow skipped the audit when `tools/audit.sh` did not exist. |

`tools/all.sh` does not run the self-test: `tools/all.sh` runs before `lake` is installed in CI and before the build in the gate.

Results on macOS, Lean v4.36.0, after `lake build`:

    $ bash tools/audit.sh
    checked 1004 theorems
    1004 theorems examined; the source has 325
    audit passed

    $ bash tools/audit_selftest.sh
    [ok] the audit fails on an indented axiom
    [ok] the audit fails on a sorry under Leanvidhan
    [ok] the audit fails on a spaced @[ extern "x"]
    [ok] the audit fails on a second implemented_by in Cite.lean
    [ok] the audit fails on a theorem that uses a new axiom
    [ok] the audit passes on the copy with no change
    RESULT: all checks passed

The first version of the fifth form did not compile, and the audit failed only because the build failed. Thus the self-test now also examines the cause of each failure.

### Finding 2 (minor): two comments said more than the theorems prove

Only the comments changed. No statement changed, thus `data/statements.json` is the same and no new check in `tools/cases.py` was necessary.

| Theorem | Old comment | New comment |
|---|---|---|
| `Sunsets.nearest_22` (`USC/Model/Sunsets.lean`) | "The 22nd Amendment came nearest to its limit: 3 years and 11 months of the 7." | The comment says that the difference of the two day numbers is 39906 and that this is less than 70000, the seven years of `sevenYearsAfter`. The theorem proves only this. |
| `Succession.longest_without_a_vote` (`USC/Model/Succession.lean`) | "The longest time that the Vice President acts ..." | The comment says that the theorem gives two runs of the model with no vote of Congress. It does not say that no longer run exists. |

The names of the two theorems are the same as before, because a new name changes the statement record. The Python check of `Sunsets.nearest_22` in `tools/cases.py` does compare the four amendments; Lean does not prove that comparison.

Not done: the CI run for this slice. The doer made no commit and no push, thus GitHub did not run the changed workflow.

## Slice 07: general theorems

A Codex survey (2026-12-11, model gpt-5.6-sol) found five general theorems that are true in the models as written. This slice
adds them, with a corollary and seven lemmas, and corrects eight comments. No existing statement changed. No `def`,
`structure` or `inductive` changed; one new `def` (`Succession.clockLegal`) is an addition. Nothing under `Leanvidhan/` changed.

### The five theorems and the corollary

| Theorem | What it says | Proof method |
|---|---|---|
| `Succession.longest_without_a_vote_general` | For each `four ≤ 4` and each `congress`: after `four` days, the answer, and `congress` days with no vote, the Vice President still acts if and only if `congress ≤ 21`. This is one contest. | `rw` with `run_append`, `run_days_fourDays` and `run_days_congress`; then two cases and `omega`. |
| `Succession.longest_without_a_vote_bound` (corollary) | With the same hypotheses, if the Vice President still acts then `four + congress ≤ 25`. | The theorem above and `omega`. |
| `Succession.run_clock_bounds` | From `Phase.normal`, no list of events gives `fourDays day` with `day > 4` or `congress day` with `day > 21`. | `run_keeps_clock` from `Phase.normal`, then `rw`. |
| `Elections.count12_elected_has_majority` | For each list of votes and each `n`: if `count12` elects the place `i`, then `majority (nth votes i) n`. | `unfold count12`, `split`, `List.mem_filter`, `simpa` (for `Nat.blt`). |
| `Succession.can_repeat_without_limit` | For each `n`: after `n` contests that the President wins in Congress, `othersDeclare` gives `declaredByOthers` again. | `run_append`, `contests_return_to_normal`, `rfl`. The name `List.flatten` exists in v4.36.0. |
| `Succession.fillVacancy_preserves_no_orphan` | If there is no Vice President without a President before `fillVacancy`, there is none after it, for all votes. | `unfold fillVacancy`, `split`. |

The statements are the statements of the spec. The corollary has the name `longest_without_a_vote_bound`.

### The lemmas (all in `USC/Model/Succession.lean`)

| Lemma | What it says | Proof method |
|---|---|---|
| `run_append` | `run p (xs ++ ys) = run (run p xs) ys`. | `List.foldl_append`. |
| `run_days_normal` | From `normal`, `n` `dayPasses` give `normal`. | Induction on `n`. |
| `run_days_fourDays` | For `d ≤ 4`: from `fourDays d`, `n` `dayPasses` give `fourDays (d + n)` if `d + n ≤ 4`, and `normal` if not. | Induction on `n` for each `d`; `omega`. |
| `run_days_congress` | The same for `congress d` with the limit 21. | Induction on `n` for each `d`; `omega`. |
| `step_keeps_clock` | If `clockLegal p` then `clockLegal (step p e)`. | `cases` on the phase and the event; `omega` for the two clocks. |
| `run_keeps_clock` | If `clockLegal p` then `clockLegal (run p es)`. | Induction on `es` for each start phase. |
| `contests_return_to_normal` | From `normal`, `n` contests that the President wins in Congress give `normal`. | Induction on `n`; `run_append`. |

`clockLegal : Phase → Prop` is the new definition: not more than 4 on the first clock and not more than 21 on the second.

Fallbacks: no proof needed a fallback of `reports/V2.md`. No proof uses `decide` on a statement with a variable. Three
proofs failed in the first compile and were corrected: in `longest_without_a_vote_general`, `cases` on `false = true` became
`absurd h (by decide)` (a closed statement); in `step_keeps_clock`, the sequence of the cases became one `first` with
alternatives; in `count12_elected_has_majority`, `cases h` became `injection h`. The new proofs use `ite_eq_left` and
`ite_eq_right`, thus the file has no new deprecation warning (the two warnings of slice 04 stay).

### Python checks (`tools/cases.py`)

Each of the 13 new theorems has a check with the same content, by brute force:

- `longest_without_a_vote_general` and `longest_without_a_vote_bound`: `four` in 0..4 and `congress` in 0..79.
- `run_clock_bounds`: each phase with a legal clock (30 phases) with each kind of event, and all runs from `normal` to length 6 over six events (the four events without numbers, a vote that passes, a vote that fails).
- `count12_elected_has_majority`: all lists of votes to length 4 with values 0..7, and `n` in 0..9.
- `can_repeat_without_limit` and `contests_return_to_normal`: `n` in 0..249.
- `fillVacancy_preserves_no_orphan`: the three legal `Offices` and each vote in 0..7.
- The other lemmas: `run_append` for each legal phase and all lists to length 2; the three `run_days` lemmas for each legal start and `n` in 0..79; `step_keeps_clock` as above; `run_keeps_clock` for each legal phase and all runs to length 3.

### Comments corrected

Only the comments changed for these eight theorems; the statements are the same.

| Theorem | Correction |
|---|---|
| `Succession.four_days_no_answer` | One `dayPasses` is the end of a day. After four the phase is `fourDays 4` (the Vice President still acts, an answer is in time); after the fifth the President has the powers. |
| `Succession.twenty_one_days_no_decision` | After 21 `dayPasses` the phase is `congress 21` (the Vice President still acts, a vote is in time); after the 22nd the President has the powers. |
| `Succession.can_repeat` | The comment says that this is one run, and it points to `can_repeat_without_limit`. |
| `Entrenchment.first_step_keeps_suffrage` | The comment says that the statement tests the one feature `equalSuffrage`, and it points to `first_step_looks_harmless`. |
| `Entrenchment.words_alone_fell_before_1808` | The comment says only that the protection of `words1788` does not stand. The reason (these words do not name the provisos) and the two amendments are proved in `words1788_falls_in_two_steps` (slice 08). |
| `Elections.fourth_is_out` | The comment says that the statement is about one ordered list (`take 3` and `37 < 41`). The rule is in the citation `not_exceeding_three`. |
| `Elections.house_can_deadlock` | The comment says that the statement tests three totals and two sums, and that it does not model full ballots. |
| `Sunsets.one_person_both_clauses` | The comment says that the statement has three inequalities of dates. `tools/cases.py` checks the record of the person (the check `Sunsets.one_person_both_clauses` reads `data/history/presidents.json`). |

### Results

- `python3 tools/statements.py --write`: 378 statements in 36 files (before: 365). Reason: 13 new theorems, 12 in `USC/Model/Succession.lean` (28 to 40) and 1 in `USC/Model/Elections.lean` (41 to 42). A comparison of the statement lists with `HEAD` shows that each old statement is present, in the same sequence.
- `python3 tools/cases.py`: 157 theorems in 11 Lean files, 157 have a check, `RESULT: all checks passed` (before: 144).
- `lake build`: `Build completed successfully (90 jobs)`.
- `bash tools/audit.sh`: `checked 1037 theorems`, `1037 theorems examined; the source has 338`, `audit passed` (before: 1004 and 325).
- `bash tools/audit_selftest.sh`: six lines `[ok]`, `RESULT: all checks passed`.
- `tools/verify.sh` with an empty the stage file: `all gates green`.

Not done: a commit, a push and the CI run (the harness commits the change after its review).

## Slice 08: polish

### The new theorem

`Entrenchment.words1788_falls_in_two_steps : words1788 provisos = false ∧ Reach provisos words1788 whole ruin`, proof
`⟨by decide, two_step (by decide)⟩`. The words before 1808 do not name the provisos, and two lawful amendments in sequence
take `whole` to `ruin`. The comment of `words_alone_fell_before_1808` now says only what its statement says
(`¬ Stands provisos words1788`) and points to the new theorem. No other statement changed.

Python check (`tools/cases.py`): `words1788[PROV]` is false, and `ruin` (all features false) is in `reach_all(FEAT, PROV, words1788)`.

### The two warnings

In `USC/Model/Succession.lean`, `rw [if_neg h]` became `rw [ite_eq_right h]` (`without_two_thirds_president_resumes`)
and `rw [if_pos h]` became `rw [ite_eq_left h]` (`with_two_thirds_vice_president_continues`). The statements are the
same. `lake build` now prints no warning.

### Results

- `python3 tools/statements.py --write`: 379 statements in 36 files (before: 378). Reason: 1 new theorem in `USC/Model/Entrenchment.lean` (19 to 20).
- `python3 tools/cases.py`: 158 theorems in 11 Lean files, 158 have a check, `RESULT: all checks passed` (before: 157).
- `lake build`: `Build completed successfully (90 jobs)`, no warning.
- `bash tools/audit.sh`: `checked 1038 theorems`, `1038 theorems examined; the source has 339`, `audit passed` (before: 1037 and 338).
- `bash tools/audit_selftest.sh`: six lines `[ok]`, `RESULT: all checks passed`.
- `python3 site/build.py` and `bash tools/all.sh`: `RESULT: all checks passed`, no change in generated files.
- `tools/verify.sh` with an empty the stage file: `all gates green`.

Not done: a commit, a push and the CI run (the harness commits the change after its review).

## Slice 09: the two remaining model gaps

The Codex survey of 2026-12-11 found two claims that the models could not state. This slice adds a small model for
each. No existing `def`, `structure`, `inductive` or statement changed; `tools/statements.py` shows only additions.

### Part A: `USC/Model/Elections.lean`, the House chooses "not exceeding three"

New definitions, after `fourth_is_out`:

- `above votes i`: the places whose number is strictly greater than the number at place `i`.
- `houseList votes`: the places that the House may choose from, in increasing order. Reading: a place with a positive
  number is eligible if fewer than three places have a strictly greater number. The comment says that the text does
  not settle a tie at the third place.

New theorems:

| Theorem | Statement | Proof |
|---|---|---|
| `mem_houseList` | `i ∈ houseList votes ↔ i < votes.length ∧ 0 < nth votes i ∧ (above votes i).length < 3` | `simp` |
| `nth_mem` | a number at a place of the list is in the list | induction on the list |
| `nth_le_top` | `nth votes i ≤ top votes` | induction, `split`, `omega` |
| `exists_top` | a list that is not empty has a place with the number `top` | induction, `ite_eq_right` |
| `top_pos` | `0 < votes.sum → 0 < top votes` | induction, `split`, `omega` |
| `nth_inj` | with `votes.Nodup`, two places with the same number are the same place | induction, `List.nodup_cons` |
| `above_le` | `nth votes i ≤ nth votes j → (above votes j).length ≤ (above votes i).length` | `List.Nodup.length_le_of_subset` |
| `above_lt` | `j < votes.length → nth votes i < nth votes j → (above votes j).length < (above votes i).length` | the same, on `j :: above votes j` |
| `houseList_le_three_of_nodup` | `votes.Nodup → (houseList votes).length ≤ 3` | the map `i ↦ (above votes i).length` has no duplicate on `houseList votes` (`above_lt`, `nth_inj`) and its values are in `List.range 3` |
| `houseList_up_closed` | `i ∈ houseList votes → j < votes.length → nth votes i ≤ nth votes j → j ∈ houseList votes` | `above_le`, `omega` |
| `leaders_in_houseList` | `i ∈ leaders votes → 0 < nth votes i → i ∈ houseList votes` | `above votes i = []` (`nth_le_top`, `List.filter_eq_nil_iff`) |
| `houseList_from_house` | `count12 votes n = .house → votes.sum ≤ n → 0 < votes.sum → houseList votes ≠ []` | `top_pos`, `exists_top`, `leaders_in_houseList` |
| `houseList_1824` | `houseList [99, 84, 41, 37] = [0, 1, 2]` | `decide` |
| `houseList_tie` | `houseList [10, 9, 8, 8] = [0, 1, 2, 3]` | `decide` |

`houseList_le_three_of_nodup` has the exact form of the spec; the permitted equivalent was not necessary.
`houseList_from_house` uses `0 < votes.sum` in place of `0 < n`, as the spec permits: with `0 < n` the statement is
false (`votes = [0, 0]`, `n = 1`: `count12` gives `.house` and `houseList` is empty). The proof does not use the first
two hypotheses (named `_hh` and `_hs`); the comment says so. The eight helper theorems (`mem_houseList` to `above_lt`)
are theorems, not `private`, so that each has a check in `tools/cases.py`.

Fallbacks: none. First compile: `ite_eq_right` in place of the deprecated `if_neg` (no warning), and an explicit
`l₂ := above votes i` for `List.Nodup.length_le_of_subset`. The helpers were first written with equation-style
proofs; they became `induction` proofs so that `tools/statements.py` (which reads a statement up to `:=`) sees each
one as its own statement.

### Part B: `USC/Model/Sunsets.lean`, the person in the 22nd Amendment exemption

New definitions, after `one_person_both_clauses`: `structure Tenure` (`start`, the first day in office; `finish`, the
first day out of office), `holds` (with a `Decidable` instance), `proposed22 := 19470321`, `operative22 := 19510227`,
`exempt t := holds t proposed22`, `remainderApplies t := exempt t ∧ holds t operative22` (both decidable), and
`truman : Tenure := ⟨19450412, 19530120⟩` (Harry S. Truman, `data/history/presidents.json`).

| Theorem | Statement | Proof |
|---|---|---|
| `exempt_unique` | `t.finish ≤ u.start → ¬ (exempt t ∧ exempt u)` | `unfold`, `omega` |
| `exempt_of_holds_both` | `exempt t → holds t d → proposed22 ≤ e ∧ e ≤ d → holds t e` | `unfold`, `omega` |
| `remainder_needs_both_dates` | `remainderApplies t ↔ t.start ≤ proposed22 ∧ operative22 < t.finish` | `unfold`, `omega` |
| `truman_exempt` | `remainderApplies truman` | `decide` (a closed statement) |

The comment of `one_person_both_clauses` now points to `Tenure`, `exempt`, `remainderApplies` and `truman_exempt`.
Fallbacks: none. First compile: `omega` needs `Day` unfolded (as in `october_is_after`).

### Python checks (`tools/cases.py`)

One check for each of the 18 new theorems. Part A: exhaustive over all 9,331 lists of length 0 to 5 with values 0 to 5
(places 0 to 6, and `n` 0 to 12 for `houseList_from_house`); `houseList_1824` also reads the votes of 1824 from
`data/history/elections.json`. Part B: all tenures with start and finish on a grid of 15 days (each of 1945-04-12,
1947-03-21, 1951-02-27 and 1953-01-20 and the day before and after it, and three far days). `truman_exempt` reads
the dates of Truman from `data/history/presidents.json`, and checks that he is the one president in that file to whom
`remainderApplies` applies.

### Results

- `python3 tools/statements.py --write`: 397 statements in 36 files (before: 379). Reason: 18 new theorems, 14 in `USC/Model/Elections.lean` (42 to 56) and 4 in `USC/Model/Sunsets.lean` (25 to 29). A comparison of the statement lists with `HEAD` shows that each old statement is present.
- `python3 tools/cases.py`: 176 theorems in 11 Lean files, 176 have a check, `RESULT: all checks passed` (before: 158).
- `lake build`: `Build completed successfully (90 jobs)`, no warning.
- `bash tools/audit.sh`: `checked 1090 theorems`, `1090 theorems examined; the source has 357`, `audit passed` (before: 1038 and 339).
- `bash tools/audit_selftest.sh`: six lines `[ok]`, `RESULT: all checks passed`.
- `python3 site/build.py` and `bash tools/all.sh`: `RESULT: all checks passed`.
- `tools/verify.sh` with an empty the stage file: `all gates green`.

Not done: a commit, a push and the CI run (the harness commits the change after its review).

## Slice 11a: the theorem-check manifest

What changed:

- `tools/cases.py` now reads `USC/Model.lean` too. Its 19 theorems each have a check in `ARITH`, with the existing
  twins (`two_thirds`, `three_fourths`, `majority`, `tenure`) and two new ones (`electors`, `MIN_AGE`).
- `python3 tools/cases.py --write-manifest` writes `data/model_checks.json`: one entry for each theorem, with its Lean
  file, its kind (`historical`, `engine`, `exhaustive`, `fixed`) and its exact bounds. `bounds.python` is the source of
  the predicate (`ast.unparse`); `bounds.engine` lists the engine tests (each `speaks` statement, and for a ribbon the
  exact days). `domains` gives the source of each named domain that a predicate uses (`N`, `LISTS`, `LEGAL`, `KINDS`,
  `GRID`, `TENURES`, `END`, and others). The kind comes from the predicate: a name from `data/history/` gives
  `historical`, an engine name or an engine test gives `engine`, a comprehension, `all`, `any`, `range` or `product`
  gives `exhaustive`, else `fixed`.
- The ordinary run (step 6) builds the manifest in memory and fails if the file differs, or if an entry is absent,
  appears twice, names no theorem, has an unknown kind or has empty bounds. It never writes the file.
- `tools/pins.py` pins `data/model_checks.json`. README: two sentences on what the manifest records.

Counts: the real counts are the same as the design: 195 theorems (19 in `USC/Model.lean`, 132 in `USC/Model/*.lean`,
44 in `USC/Cases/*.lean`). Kinds: 25 historical, 28 engine, 92 exhaustive, 50 fixed.

### Results

- `python3 tools/cases.py`: `195 of 195 theorems checked`, `RESULT: all checks passed`.
- Manifest faults, each tested on a copy: a changed bound, an added entry, a deleted entry, an unknown kind and empty
  bounds each give `RESULT: FAIL` and exit 1. The ordinary run leaves the file byte for byte the same.
- `python3 tools/pins.py --check`: 88 files, `RESULT: all checks passed`.
- `python3 tools/statements.py --check`: `RESULT: all checks passed` (no Lean file changed).
- `tools/verify.sh` with an empty the stage file: exit 0, `Build completed successfully (90 jobs).`, no warning,
  `all gates green`.

Review correction: on Python 3.9 (the system `/usr/bin/python3`), `ast.unparse` puts a tuple assignment target in
parentheses (`(PROPOSED22, OPERATIVE22) = ...`), and Python 3.11 does not. So the ordinary run failed on 3.9. The
`domains` source now writes the targets of an assignment itself (names joined by `, `) and uses `ast.unparse` only for
each target name and for the value. The manifest is byte for byte the same as before, so its pin did not change.
`python3 tools/cases.py` on 3.9.6 and on 3.11.17: exit 0, `RESULT: all checks passed`. `tools/verify.sh` with
`/usr/bin` first on PATH: `all gates green`.

Not done: the Lean oracle, the comparator and the gate wiring (slices 11b to 11d); a commit and a push.

## Slice 17a: the Article I, Section 7 module: quotations and types

Design: `docs/design/17-presentment-codex.md`, section 2 up to 'Core types', and slice P1. `Chamber.other` and
`Weekday.next` are definitions, so they move to slice 17b.

- New file `USC/Model/Presentment.lean`, namespace `Vidhan.US.Presentment`: a module doc (what the model covers and what
  it leaves out, from the design's section 1), the 14 quotations of the design as `cite` declarations on `a1_s7` at
  `17880621`, and the types `Chamber`, `Weekday`, `ChamberVote`, `OverrideAttempt`, `PresidentialAction`,
  `BillOutcome`, `OtherMeasureKind`. No `def` and no `theorem`. The design's sketch compiled with the real `cite`
  syntax; no form changed.
- `USC/Models.lean` imports it; `tools/cases.py` `FILES` lists it. The audit finds the modules from the source tree,
  so it needs no list change. The definition registry (`DEFINITIONS`) does not change.
- Generated by the tools: `data/model_cites.json` (`cases.py --write`, 14 new entries), `data/statements.json`
  (`statements.py --write`: one addition, `USC/Model/Presentment.lean`, count 14; no existing entry changed) and
  `data/pins.json` (`pins.py --write`: the new hash of `data/model_cites.json`).

Reason for the statement change: the 14 quotations are new statements of a new file.

### Results

- `tools/verify.sh` with an empty the stage file: exit 0, `Built USC.Model.Presentment`, no warning, `all gates green`.
- `python3 tools/statements.py --check`, `python3 tools/pins.py --check`, `bash tools/audit.sh`,
  `bash tools/audit_selftest.sh`, `bash tools/all.sh`: each passes.
- Raw `lake env lean -DwarningAsError=true Audit.lean` prints `module USC.Model.Presentment`.
- A wrong quotation, on a scratch copy (`"If he approve"` changed to `"If he approves"`): `lake env lean` exits 1 with
  `error: these words are not in the article on that day`, and `python3 tools/cases.py` on a copy of the tree gives
  `FAIL USC/Model/Presentment.lean sign_bill: a1_s7 on 17880621 does not say 'If he approves he shall sign it'` and
  `RESULT: FAIL`.

Not done: the definitions and theorems (slices 17b to 17g); a commit and a push.

## Slice 17d-presentment-theorems: the calendar and clause theorems (design slices P4 and P5)

### What changed

- `USC/Model/Presentment.lean`: seven theorems, each with the exact statement of the design (section 3, theorems 4
  to 10): `ten_day_deadline_boundary`, `maximum_calendar_deadline`, `not_always_ten_calendar_days`,
  `override_approved_iff`, `revenue_origin_iff`, `bill_presentment_iff`, `other_measure_presentment_iff`. No statement
  is weaker or stronger than the design. No existing definition or statement changed.
- The file now also imports `USC.Model`, because the statement of `override_approved_iff` uses `twoThirds`
  (`USC/Model.lean`). The import adds no definition to the namespace `Vidhan.US.Presentment`.
- Proofs that differ from the design (the statements are the same):
  - `not_always_ten_calendar_days`: `decide at hw` is not a tactic of core Lean; the proof is
    `exact absurd (h Weekday.wednesday) (by decide)`.
  - `override_approved_iff`: `unfold` of the four definitions, then
    `simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq, and_assoc]` (not the open `simp` of the design).
  - The other five proofs are the proofs of the design.
- `tools/cases.py`: independent mirrors (`TEN_DAY_DEADLINE` as the Lean table, `counted_days_after`,
  `passes_two_thirds`, `override_approved`, `override_spelled_out`, `revenue_origin_ok`, `bill_requires_presentment`,
  `other_requires_presentment`), seven new domains in `DOMAIN_NAMES` (`WEEKDAYS`, `CHAMBERS`, `BOOLS`,
  `MEASURE_KINDS`, `PRESENTMENT_TALLIES`, `PRESENTMENT_VOTES`, `TEN_DAY_DEADLINE`) and one `ARITH` check per theorem:
  - the three calendar checks enumerate all seven weekdays; for each weekday the boundary check tests deadline − 1
    (9 counted days), the deadline (10) and deadline + 1 (10 or 11), and that no earlier day has 10;
  - `maximum_calendar_deadline` also tests Wednesday on days 11, 12, 13 (9, 10, 11 counted days) and that the table
    has only the values 11 and 12;
  - `not_always_ten_calendar_days` names its counterexample: Wednesday, 12 days (10 calendar days give 9 counted
    days);
  - `override_approved_iff` compares the Boolean mirror with the spelled-out conditions on both origins × 62 × 62
    votes (2 chambers × 31 tallies: `0…4 × 0…4` and 66, 67, 68 of 100 and 289, 290, 291 of 435), and names
    witnesses: both origins, both chamber orders, exact two thirds (290/435, 67/100, 2/3), one short in the first and
    in the second House (289/435, 66/100, 1/3), a zero denominator in each House, and `yes > denominator` (4/3, which
    satisfies `twoThirds` but fails the tally) in each House;
  - the three clause checks enumerate all Boolean inputs, both chambers and the three kinds.
- Generated by the tools: `data/model_checks.json` (`cases.py --write-manifest`), `data/statements.json`
  (`statements.py --write`: only the entry of `USC/Model/Presentment.lean` changed, count 14 → 21; no other entry
  changed) and `data/pins.json` (`pins.py --write`).

Reason for the statement change: the seven theorems are new statements of the file.

### Results

- `tools/verify.sh` with an empty the stage file: exit 0, `all gates green`, no Lean warning in the log.
- `python3 tools/statements.py --check`, `python3 tools/pins.py --check`, `bash tools/audit.sh`,
  `bash tools/audit_selftest.sh`, `bash tools/all.sh`: each exits 0.
- Mutation tests on `tools/cases.py` (restored after the test): the Wednesday deadline changed to 11 makes the three
  calendar checks fail; `passes_two_thirds` without `0 < denominator` makes `override_approved_iff` fail. Each run gives
  `RESULT: FAIL`.
- Review fix: `PRESENTMENT_VOTES` was `[(c, y, d) for c in CHAMBERS for y, d in PRESENTMENT_TALLIES]`. `ast.unparse`
  writes the tuple target as `(y, d)` on Python 3.9 and as `y, d` on 3.11, so the manifest check failed on 3.9. The
  domain is now `[(c,) + t for c in CHAMBERS for t in PRESENTMENT_TALLIES]` (the same 62 votes, no tuple target).
  `data/model_checks.json` and `data/pins.json` were written again with Python 3.9.6. `tools/cases.py`,
  `tools/pins.py --check` and `tools/statements.py --check` pass on 3.9.6 and on 3.11; `bash tools/all.sh` with
  Python 3.9 first on the `PATH` exits 0; `tools/verify.sh` exits 0 (`all gates green`).

Not done: the outcome theorems, the readings and the tour (slices 17e to 17g); a commit and a push.

## Slice 17e-presentment-outcomes: the outcome theorems (design slice P6)

### What changed

- `USC/Model/Presentment.lean`: three theorems, each with the exact statement of the design (section 3, theorems 1 to
  3): `outcomes_exhaustive`, `outcomes_exclusive`, `law_iff_three_paths`. No existing definition or statement changed.
  The path predicates `signaturePath`, `timelyReturn`, `overridePath` and `lapsePath` do not mention `BillOutcome` or
  `outcomeOfPresentedBill`, so `law_iff_three_paths` is not true by definition.
- Proofs: `outcomes_exhaustive` and `outcomes_exclusive` use the proofs of the design. `law_iff_three_paths` does not
  use the design proof (`cases action` then `split`); it unfolds `outcomeOfPresentedBill`, `overridePath` and
  `lapsePath`, then does a case split on the four Booleans `signaturePath presented action`,
  `timelyReturn presented action`, `overrideApproved origin attempt` and `preventsReturn` (16 cases), and closes each
  case with `simp [becomesLaw]`. The module builds in less than one second.
- `tools/cases.py`: independent mirrors `signature_path`, `timely_return`, `override_path`, `lapse_path` (from the
  action and `TEN_DAY_DEADLINE`) and `bill_outcome` (from the action, the deadline and `override_approved`; it does
  not use the path predicates). New domains: `PRESENTMENT_ACTIONS` (no action; signed and returned with 0…14 elapsed
  days), `PRESENTMENT_ATTEMPTS` (pass, first vote short, second vote short, three in the wrong order for origin House
  which pass, or fail, for origin Senate, and two with the same House twice), `PRESENTMENT_CASES` (7 weekdays × 31
  actions × 2 `preventsReturn` × 2 origins × 8 attempts = 6,944 cases), `BILL_OUTCOMES`, `LAW_OUTCOMES`.
  - `law_iff_three_paths`: on all 6,944 cases, the outcome is a law outcome exactly when one of the three paths holds.
  - All three checks call `outcome_witnesses`: each of the five outcomes and each of the three law paths has a
    witness in the grid, and named cases give the expected outcome: a late return (Wednesday, day 13) with each value
    of `preventsReturn`, a late signature (Monday, day 12) with each value, a timely failed override (first vote
    289/435; second vote 66/100; wrong order), and no action with each value of `preventsReturn`.
- Generated by the tools: `data/model_checks.json` (`cases.py --write-manifest`, Python 3.9.6), `data/statements.json`
  (`statements.py --write`: only the entry of `USC/Model/Presentment.lean` changed, count 21 → 24) and
  `data/pins.json` (`pins.py --write`).

Reason for the statement change: the three theorems are new statements of the file.

### Results

- `tools/verify.sh` with an empty the stage file: exit 0, `all gates green`, no Lean warning in the log.
- `python3 tools/statements.py --check`, `python3 tools/pins.py --check`, `bash tools/all.sh` (which runs the audit
  and the audit self-test in the gate): each exits 0. `tools/cases.py` passes on Python 3.9.6 and on the default
  `python3`.
- Mutation tests in a Python session (no file changed): a Wednesday deadline of 13 makes `outcome_witnesses` fail
  (the late return becomes timely); a `lapse_path` that ignores `preventsReturn` makes `law_iff_three_paths` fail.
- A first version named the deadline helper `in_time`, the same name as a helper of the Sunsets checks; two old
  checks failed. The helper is now `by_deadline`.

Not done: the readings and the tour (slices 17f and 17g); a commit and a push.

## Slice 18a: the 27th Amendment module: quotations

Design: `docs/design/18-compensation-codex.md`, section 1 (Model and Leave out), section 2 'Quotations', and slice 18a.

- New file `USC/Model/Compensation.lean`, namespace `Vidhan.US.Compensation`: a module doc (what the model covers and
  what it leaves out, from the design's section 1) and the two quotations of the design as `cite` declarations:
  `compensation_ascertained_by_law` on `a1_s6` and `compensation_election_bar` on `am27`, both at `19920507`. No `def`
  and no `theorem`. The design's sketch compiled with the real `cite` syntax; no form changed.
- `USC/Models.lean` imports it; `tools/cases.py` `FILES` lists it. The audit finds the modules from the source tree,
  so it needs no list change. The definition registry (`DEFINITIONS`) does not change.
- Generated by the tools: `data/model_cites.json` (`cases.py --write`, 2 new entries), `data/statements.json`
  (`statements.py --write`: one addition, `USC/Model/Compensation.lean`, count 2, hash `11d8230ccb9200fe`; no
  existing entry changed; 423 statements in 38 files) and `data/pins.json` (`pins.py --write`: the new hash of
  `data/model_cites.json`).

Reason for the statement change: the two quotations are new statements of a new file. The fingerprint additions are
intentional.

### Results

- `tools/verify.sh` with an empty the stage file: exit 0, `Built USC.Model.Compensation`,
  `Build completed successfully (94 jobs)`, then the model oracle target (68 jobs), no warning, `all gates green`.
- `python3 tools/statements.py --check`, `python3 tools/pins.py --check`, `bash tools/audit.sh`,
  `bash tools/audit_selftest.sh`, `bash tools/all.sh`: each exits 0.
- Raw `lake env lean -DwarningAsError=true Audit.lean` prints `module USC.Model.Compensation` and
  `checked 1207 theorems`.
- A wrong quotation, on a scratch copy (`"shall take effect, until"` changed to `"shall take effect until"`):
  `lake env lean USC/Model/Compensation.lean` exits 1 with `error: these words are not in the article on that day`,
  and `python3 tools/cases.py` gives `FAIL USC/Model/Compensation.lean compensation_election_bar: am27 on 19920507
  does not say '...shall take effect until...'` and `RESULT: FAIL`.

Not done: the definitions and theorems (slices 18b to 18g); a commit and a push.

## Slice 18c: the 27th Amendment: characterization and boundary theorems

Design: `docs/design/18-compensation-codex.md`, section 3 theorems 1 to 4, and slice 18c.

- `USC/Model/Compensation.lean`: four theorems with the design's exact statements and proofs:
  `varying_law_clears_iff`, `nonvarying_clause_no_bar`, `election_before_or_at_law_does_not_count`,
  `no_immediate_effect`. No definition changed. The doc of `nonvarying_clause_no_bar` says "this clause" and says
  nothing about validity or effect.
- `tools/cases.py`: independent mirrors (`comp_intervenes`, `comp_has_election`, `comp_clears`), the domains
  `COMPENSATION_TIMES` (0 to 8), `COMPENSATION_ELECTION_LISTS` (the 16 lists of the design) and `COMPENSATION_CASES`
  (1,296 cases), and one check per theorem. Each check has witnesses on both sides: a varying law that clears and one
  that does not; an election before, at, between, at the effect endpoint and after; the boundary election `a + 1`
  that counts; `effective < enacted` for a non-varying law; ordered, reversed and duplicate lists.
- Generated by the tools: `data/model_checks.json` (`cases.py --write-manifest`, 209 entries),
  `data/statements.json` (`statements.py --write`: only `USC/Model/Compensation.lean` changes, count 2 -> 6, hash
  `11d8230ccb9200fe` -> `f7b1bee8a5407986`; 427 statements in 38 files) and `data/pins.json` (`pins.py --write`).

Reason for the statement change: four new theorems of slice 18c. The fingerprint change of this file is intentional.

### Results

- `lake build USC.Model.Compensation`: success, no warning. The design's proofs compiled as written.
- `python3 tools/cases.py`: 209 of 209 theorems checked, `RESULT: all checks passed`, on Python 3.11.17 and on
  Python 3.9.25 (the minimum).
- Review correction: the first version of the four checks used tuple targets (`for a, b, l in COMPENSATION_CASES`) in
  generator expressions. On Python 3.9, `ast.unparse` writes these targets in parentheses, so the manifest text did not
  agree and `tools/cases.py` exited 1. The checks now iterate over one variable `c` (`comp_clears(True, *c)`,
  `c[0]`, `c[2]`), as `PRESENTMENT_VOTES` does. The predicates test the same cases. `data/model_checks.json` and
  `data/pins.json` were written again.
- A test change on a scratch copy of `tools/cases.py` (`a < e` changed to `a <= e` in `comp_intervenes`): three of
  the four new checks fail (`nonvarying_clause_no_bar` does not use the interval) and the tool gives `RESULT: FAIL`.

Not done: slices 18d to 18g; a commit and a push.

## Slice 18d: the 27th Amendment: general, surprising and refutation theorems

Design: `docs/design/18-compensation-codex.md`, section 3 theorems 5 to 8, and slice 18d.

- `USC/Model/Compensation.lean`: four theorems with the design's exact statements: `later_effect_preserves`,
  `one_election_clears_all_earlier_laws`, `election_at_effect_time_counts`, `not_must_wait_beyond_election`. No
  definition was added or changed. `one_election_clears_all_earlier_laws` quantifies over a `List Nat` of enactments and
  applies `clearsTwentySeventh` to each enactment through `List.all`. The doc of `election_at_effect_time_counts` says
  that it depends on the reading that includes the effect endpoint. The proofs are the design's proofs, except the last
  two lines of `not_must_wait_beyond_election` (`decide at hf` is not Lean syntax): the proof is now
  `exact absurd (h 0 1 (by decide)) (by decide)`.
- `tools/cases.py`: a new domain `COMPENSATION_ENACTMENT_LISTS` (all lists of length 1, 2 and 3 over 0 to 8; 819
  lists) and one check per theorem:
  - `later_effect_preserves`: all of `COMPENSATION_CASES`, both values of `variesCompensation`, every later effect
    point; witnesses on both sides (`[4]` clears at 4 and 8, not at 3; a non-varying law clears with `effective <
    enacted` and an empty list, a varying law does not).
  - `one_election_clears_all_earlier_laws`: every list in the domain, every election and effect point; nonempty
    witnesses of length 2 and 3 (`[1, 2]`, `[0, 2, 3]`, `[5, 1, 3]`), and failures when one law is not earlier (`[1, 4]`
    with election 4) or the election is after the effect point.
  - `election_at_effect_time_counts`: all `a < e` in 0 to 8; boundaries `(1, 1, [1])` and `(0, 1, [2])` fail.
  - `not_must_wait_beyond_election`: the counterexample enacted 0, election 1.
- Generated by the tools: `data/model_checks.json` (`cases.py --write-manifest`, 213 entries),
  `data/statements.json` (`statements.py --write`: only `USC/Model/Compensation.lean` changes, count 6 -> 10, hash
  `f7b1bee8a5407986` -> `e6b8f78e9b8e6fd7`; 431 statements in 38 files) and `data/pins.json` (`pins.py --write`).

Reason for the statement change: four new theorems of slice 18d. The fingerprint change of this file is intentional.

### Results

- `lake build USC.Model.Compensation`: success, no warning.
- `python3 tools/cases.py`: 213 of 213 theorems checked, `RESULT: all checks passed`, on Python 3.11.17 and 3.9.
- A test change on a scratch copy of `tools/cases.py` (`e <= b` changed to `e < b` in `comp_intervenes`, the strict
  alternative reading): all four new checks fail, and the tool gives `RESULT: FAIL`.
- `bash `tools/verify.sh` with an empty the stage file (one run, 1 min 29 s): exit 0, `all gates green`, no Lean
  warning in the log.
  - `bash tools/all.sh` (in the gate): `RESULT: all checks passed`, with `python3 tools/statements.py --check`
    (431 statements in 38 files) and `python3 tools/pins.py --check`. The generated Lean files did not change.
  - `lake build --wfail`: `Build completed successfully (94 jobs).`
  - Model correspondence: `98632 oracle rows, 98632 expected rows, 72 definitions, 0 differences`; its self-test and
    the scanner self-test: `RESULT: all checks passed`.
  - `bash tools/audit.sh`: `checked 1220 theorems`, `1220 theorems examined; the source has 391`,
    `70 ModelOracle declarations examined`, `audit passed`.
  - `bash tools/audit_selftest.sh`: each of the 11 lines `[ok]`, `RESULT: all checks passed`.
- `bash tools/all.sh` after this record: `RESULT: all checks passed`; it wrote `site/index.html` again, because the
  page contains this report.

Not done: slices 18e to 18g; a commit and a push.

## State at `ad00351` (after slices 17f and 17g)

Slices 17f (the readings) and 17g (the sixth tour story) changed no Lean file, so they have no compile record here.

- `bash `tools/verify.sh` with an empty the stage file: `Build completed successfully (92 jobs)`, then the model
  oracle target, `Build completed successfully (65 jobs)`; `all gates green`, exit 0, no Lean warning.
- `bash tools/reproduce.sh` on a fresh clone: 421 statements in 37 files, 1,203 theorems examined (381 in the
  source), 205 model checks, 94,015 oracle rows for 69 definitions, 0 differences; `RESULT: all checks passed`.
- A test change to `otherMeasureClearsArticleI7` (a definition with no theorem) in a scratch copy: the comparator
  reports 54 differences and fails.
- Whole-repository validation 9 (Codex, `630db9a..ad00351`): SHIP, one minor finding, that this report still gave 90
  jobs. Fixed by this section.

## Fidelity fix E49: orders and resolutions (`d15e72d`)

A blind Codex check of each model reading against its clause (branch `fidelity-pilot`, `reports/fidelity-full.md`)
found one gap that no comment disclosed: `otherMeasureClearsArticleI7` accepted a repassage by two thirds with no
disapproval, but Article I, Section 7 gives the repassage only "being disapproved by him". The definition now takes
`disapproved` and needs it on the repassage path.

- `lake build --wfail`: 94 jobs, no warning. `python3 tools/statements.py --check`: 431 statements in 38 files, no
  statement changed (the definition has no theorem).
- Model correspondence: `99400 oracle rows, 99400 expected rows, 72 definitions, 0 differences` (the grid of this
  definition doubles, from 768 to 1536 rows).
- `bash `tools/verify.sh` at the fix: `all gates green`, exit 0; the axiom audit examines 1220 theorems.
- Codex review of the fix: "ship after fixes" (two medium: the counts, and a doc sentence that said more than the
  path of repassage; one low: the design note of slice 17). The first two are fixed here and in `d15e72d`. The design
  note `docs/design/17-presentment-codex.md` is a record of the design at slice 17 and stays as it was.

## Fidelity steps 1 and 2 (`c673864`, `d7b5994`, branch `fidelity-pilot`)

- New theorem `Presentment.repassage_needs_disapproval`: a measure that needs presentment, with no approval and no
  disapproval, does not clear Article I, Section 7. `data/statements.json` accepts it (432 statements), and
  `tools/cases.py` checks it in Python (214 model checks).
- `tools/fidelity/replay.py` runs each counterexample of the blind pass in Lean; it is a record, not a gate.

## Fidelity steps 3 to 6 (branch `fidelity-pilot`)

- `USC/Tests/Fidelity.lean` (generated by `tools/fidelity_check.py` from `data/fidelity_cases.json`): 69 `example`s,
  no theorem, so `data/statements.json` records the file with 0 statements. `USC.lean` imports it, so `lake build`
  checks each fixed result.
- Doc comment of `PresidentialAction`: `noAction` is the end of the ten days, and the model has no pending outcome
  (DEV-09). No statement changed.
- New pinned data: `data/deviations.json`, `data/fidelity_cases.json`, `data/court_points.json` (92 pinned files).

## DEV-05: the ceiling of Article I, Section 2

- New theorems `Apportionment.state_allowed_iff_bounds`, `Apportionment.sum_state_ceilings_le_national`,
  `Apportionment.state_total_le_national` and `ThirtyThousand.per_state_at_most`, each with a Python check (436
  statements, 218 model checks). Codex's review found that a first version bounded only the floors; the State
  premise (30,000 persons or more) is now in the statement.
- `ThirtyThousand.population2020` is now the 2020 apportionment population, 331,108,434 (Census Table 1), not the
  resident population with the District (331,449,281). Five statements changed with it: `eleven_thousand`,
  `what_the_words_allow`, `sizes`, `one_for_each` and `how_far` now give 11,036, 11,037, 761,168 and 161.

## Mutation test and historical replay

- `USC/Tests/Boundaries.lean` (new): 19 examples that state, at the exact boundary, the rules that only the oracle
  held in the mutation test, and the `inTime` rule that nothing held (`reports/model-mutation.md`).
- `USC/Tests/History.lean` (new): 22 examples that run real events through the model (`reports/history-replay.md`).
- Both are imported by `USC.lean`. The new statements are recorded with `statements.py --write`.

