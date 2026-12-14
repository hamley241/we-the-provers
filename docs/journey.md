# From a cloud draft to a checked Lean build: the journey

This is the record of one day (2026-12-11) of work on this repository. It tells how a Lean 4 project that a cloud
session wrote, but could never compile, became a build that the Lean kernel checks, that CI checks, and that an
independent model from a second provider reviewed. It also tells what went wrong, because that part teaches more.

Read it if you want to use one model to write code and a second model to check it.

## The start

A cloud session wrote this repository: the text of the US Constitution as data, three engines that must agree, and
about 3,400 lines of Lean 4 (365 statements: theorems, citations, tests and bills). The cloud session had no Lean
toolchain. Thus no line of Lean had ever been compiled. It wrote the handoff notes (not published) and five slice specs for the next
machine, and pushed one commit, `f234e49` "Sync from cloud session".

The question for the Mac was simple: does it compile, and if not, what must change?

## The method

Three parts, each with one job.

| Part | Job | Tool |
|---|---|---|
| Gate | Decide pass or fail with no judgment: build, axiom audit, Python checks, statement fingerprint | `tools/verify.sh` |
| Doer | Write the change for one slice | Claude (Anthropic), through the harness |
| Reviewer | Judge the change against the slice's acceptance file | Codex (OpenAI), through the harness |

The rule is "the model proposes, the gate disposes". A model cannot argue a red gate into green. The reviewer comes
from a different provider than the doer, so that the two do not share the same blind spots.

a local setup script (not published) runs the slices in order. For each slice it writes the Lean targets of the slice into
the stage file, runs `harness fix` with the spec and the acceptance file, and, on a pass, commits a `.done` marker
and pushes. On a failure it stops.

## Slices 01 to 05: 23 minutes

| Slice | Lean targets | Compile errors | Passed |
|---|---|---|---|
| 01-text | `USC.Text`, `USC.Model` | 0 | 09:16 |
| 02-rules | `USC.Rules` (11 group files, 473 rules) | 0 | 09:18 |
| 03-lang | `USC.Lang` (bills, 60 tests, mutation) | 0 | 09:20 |
| 04-models | `USC.Models` | 3, in 2 theorems | 09:23 |
| 05-all | full build (90 jobs) and axiom audit | 0 | 09:34 |

The cloud draft was almost right. The only compile errors were two `omega` failures in `USC/Model/Sunsets.lean`:
`Day` is an `abbrev` for `Nat`, and `omega` did not see through it. The correction was `unfold octoberAfter Day`
in place of `unfold octoberAfter`, two times. No statement changed; `tools/statements.py` proves that with a
fingerprint of all 365 statements.

`reports/lean-build.md` records each slice, each error, and each prediction of the earlier review that came true or
did not.

### What went wrong in this phase

- **Setup.** The harness was not on the PATH, so the script started a plain Claude session. Then the claude CLI sign-in
  had expired, so the first harness run escalated with "command claude exited 1". Both were fixed in minutes, but
  they were the first two failures of the day, and neither was about Lean.
- **The doer committed by itself.** In slice 05 the doer ran `git commit` and `git push` in its worktree. The gate
  and the review passed, but the harness refused delivery, because it delivers only work that it commits itself. The
  slice was marked done by hand, after a check that CI was green on both commits.

## The validation that found what five reviews missed

Five slices had passed, each with a Codex review. Then we asked Codex one more question, with the whole repository
in view and not only a diff: is the build what the files say it is?

The prompt went through a review harness (read-only sandbox). It carried the handoff notes (not published), all five acceptance files, the diff since the cloud sync,
and the output of the full gate.

The verdict was **CHANGES**, with two findings:

1. **AUDIT-FAIL-OPEN (major).** `tools/audit.sh` searched only `USC/`, not `Leanvidhan/` or `Audit.lean`. Its
   `^axiom ` pattern missed an indented axiom. `@[ extern` with a space passed. `Audit.lean` printed the axioms of
   only 15 theorems. And `verify.sh` and CI ran the audit only *if the file existed*: delete `audit.sh` and both
   gates went green.
2. **LEAN-DOCSTRING-OVERCLAIMS (minor).** Two docstrings claimed more than their theorems proved. `nearest_22` said
   the 22nd Amendment "came nearest to its limit", but the theorem only computes one difference.
   `longest_without_a_vote` said "longest", but the theorem only checks two fixed runs.

Every per-slice review had read a diff and trusted the gate. No review had examined the gate itself. That is the
main lesson of the day: **a gate is code too, and somebody must review it as a whole.**

## Slice 06: fixing the gate

Slice 06 wrote both findings into a spec. Its first harness run escalated after one round:

- Codex found that `verify.sh` still skipped the audit check when the stage was not empty. The doer agreed, but its
  sandbox refused the commands, so it made no edit. The harness restored the worktree, and the work of the round was lost.
- Codex also asked for the audit self-test to run inside `tools/all.sh`. The doer refused, with good evidence: in CI,
  `all.sh` runs before Lean is installed, so the self-test could not run there.

Both points were decisions, not code. We wrote the two decisions into the spec and ran it again. Run 2 passed in
about 7 minutes with no fix round.

What slice 06 changed:

- `tools/audit.sh` searches `USC`, `USC.lean`, `Leanvidhan` and `Audit.lean`, finds indented and `private` axioms
  and every form of `extern`, and permits exactly one `implemented_by` line.
- `Audit.lean` examines every theorem of every USC and Leanvidhan module (1,004 constants), and the audit fails if a
  source module is missing from the list or if fewer theorems are examined than the source declares.
- `tools/audit_selftest.sh` plants five bad forms in a copy and requires the audit to fail on each one.
- `verify.sh` and CI fail if `audit.sh` or the self-test is missing.
- The two docstrings now say only what the theorems prove.

The second whole-repository validation gave **SHIP**, with no findings. The receipt is
`docs/reviews/lean-build-e49a5f1-receipt.md`.

## Slices 07 and 08: from honest claims to stronger claims

Slice 06 made the overclaims honest by making the comments smaller. The next step was to make the theorems larger.

We asked Codex for a survey, read-only: which model theorems prove only a fixed run or fixed numbers, where a general
(quantified) theorem is true in the model as written and is feasible in core Lean? Codex read the six model files,
classified each theorem as general or concrete, and proposed five new theorems with exact statements, proof sketches,
and matching Python checks. It also found seven more comments that claimed more than their theorems.

Codex also caught a trap in our own question. The obvious general claim, "with no vote of Congress the Vice President
acts for at most 25 days", is **false** in the model: after the President resumes, a new declaration starts a new
contest. The true theorem is about one contest.

Slice 07 added the five theorems (and the lemmas they need), with no change to any definition:

| Theorem | What it says, for all inputs |
|---|---|
| `longest_without_a_vote_general` | In one 25th Amendment contest with no vote, the Vice President still acts if and only if the second clock is at most 21; a corollary gives at most 25 ends of days in all |
| `run_clock_bounds` | From the normal phase, no sequence of events reaches a clock past 4 or past 21 |
| `count12_elected_has_majority` | The 12th Amendment count elects only a person with a majority of the electors |
| `can_repeat_without_limit` | Section 4 can be used any number of times |
| `fillVacancy_preserves_no_orphan` | Section 2 never gives a Vice President without a President |

Each has a Python check in `tools/cases.py` that tests the same content over a finite range. Slice 07 also corrected
eight comments, two of them off by one day (after four `dayPasses` the clock shows day 4 and the Vice President still
acts; the President resumes after the fifth).

Slice 07 passed in 6 minutes with no fix round. Its review left one minor point: one comment still explained more
than its theorem stated. Slice 08 proved that explanation (`words1788_falls_in_two_steps`) and removed the last two
deprecation warnings. It passed in 4 minutes with no finding. The build now has no `sorry`, no new axiom, and no
warning.

| | After slice 06 | After slice 08 |
|---|---|---|
| Lean statements | 365 | 379 |
| Theorems in `USC/` | 213 | 227 |
| Theorem constants the audit examines | 1,004 | 1,038 |
| Build warnings | 2 | 0 |

A third whole-repository validation at `100491a` asked Codex to look for hidden weakening in the new theorems:
vacuous hypotheses, statements true for the wrong reason, Python checks that test something else. The verdict was
**SHIP**, with no findings. The receipt is `docs/reviews/lean-build-100491a-receipt.md`.

## Slice 09: the last two gaps

The survey had found two claims that the models could not state at all, because the model had no object for them.

- The 12th Amendment: the House chooses "from the persons having the highest numbers not exceeding three". Slice 09
  added `houseList` (a place is eligible if fewer than three places have more votes) and four general theorems: at most
  three persons when no two numbers are equal, whoever has at least as many votes as an eligible person is eligible,
  every leader is eligible, and the House always has someone to choose from.
- The 22nd Amendment exempts "any person holding the office of President when this Article was proposed". Slice 09
  added a `Tenure` model, `exempt` and `remainderApplies`, three general theorems (two tenures that do not overlap are
  not both exempt, among them), and Truman as the one case, checked against `data/history/presidents.json`.

The most interesting result is a theorem about a gap in the text: `houseList [10, 9, 8, 8] = [0, 1, 2, 3]`. With a tie
at the third place, "not exceeding three" gives four persons under this reading. The words do not say who is out.

Slice 09 passed in 8 minutes with no fix round and no review finding. A fourth whole-repository validation at
`898da48` gave **SHIP** (receipt `docs/reviews/lean-build-898da48-receipt.md`). The build now has 397 statements, the
audit examines 1,090 theorem constants, and there is no warning.

## Slice 10: the readings on the record

After four SHIP verdicts we asked Codex what work had the most value. Its answer: not more proofs, but a record of
every reading. "It is the only item that can materially change how existing results should be stated." The kernel
proves what a model says. Nothing checked that the model says what the Constitution says.

The first run asked the doer for all six model files in one step. It timed out after 20 minutes, and the harness threw
the work away. We split it into two slices. 10a passed; the first run of 10b finished the work and passed the gate,
and then the Codex review timed out, so the harness refused to deliver it. The second run passed.

`docs/model-readings.md` now has an entry for each rule: the quoted words, the model in plain English, what each
input means, each choice of reading with its alternative, what is left out, and which theorems depend on the choice.
`reports/faithfulness-v1.md` has 29 findings:

- 22 choices of reading that no comment stated. Each now has a Lean comment that names the other reading.
- 4 comments that claimed more than the model. One said the Senate needs "two thirds of all the Senators present";
  the 12th Amendment says two thirds of the whole number.
- 2 cases where the words and the model differ. The 22nd Amendment exempts a person who holds the office at any
  time in the term within which it became operative (1949 to 1953). The model asks for the person to hold it on
  27 February 1951. `remainder_needs_both_dates` is a proved theorem, and it is true of the model, not of the words.
- 2 claims with no recorded source.

This is the error that a proof can never find. Validation 5 gave SHIP with two minor findings: two entries lacked
fields, and the comment of `tenure_le_ten_years` still said "No person can be President for more than 10 years",
which the theorem does not prove. Even the audit of overclaims had an overclaim left.

## Slice 11: names are not links

Each Lean theorem had a Python check with the same name, 176 of 176. Nothing showed that the two computed the same
thing. Codex designed the fix, and we ran it as four slices:

- 11a: `data/model_checks.json` records what each of the 195 Python checks tests: every input within stated bounds,
  fixed cases, the text engine, or historical data.
- 11b and 11c: `ModelOracle.lean` computes 51 of the 53 model definitions on fixed grids, 76,607 rows, and
  `tools/model_correspondence.py` compares them with its own Python copies. 0 differences. The two that cannot run,
  `Lawful` and `Stands`, are in the registry with the reason.
- 11d: a mutation self-test. It changes `total []` from 0 to 1. The Lean build passes. The old Python check passes,
  because it never looks at the empty list. Only the row-by-row comparison fails, and it names the definition.

## Slice 12: the scanners

Every per-slice review of slice 11 passed. Whole-repository validation 6 gave CHANGES with three major findings, all
in tools that read Lean source with a text pattern:

- a `private theorem` was invisible to the coverage check, the manifest and the fingerprints;
- a `def` with its name on the next line was invisible to the definition registry;
- the oracle file was outside the axiom audit, and `sorryAx` was not on the forbidden list.

None of these is wrong today. Each is a way that a future change could pass the gate unseen. The diff review of
slice 11d read 10 KB and found nothing; the whole-repository review tried syntax that the author had not thought of.

Slice 12 fixed all three, with 13 scanner self-tests, `sorryAx` on the forbidden list, the 49 oracle declarations in
the axiom audit, and `lake build --wfail` so that any warning fails the gate. Its first run did all of this and passed
the gate, and then the Codex review timed out at 5 minutes, so the harness threw the work away. The second run, with a
15-minute review limit, passed.

## Slice 13: a front door

Codex ranked an explanation for non-experts third, and designed it: five stories, each built on a checked result, as
the new front page of the site. Each story has the words of the Constitution, what Lean proves (the theorem names and
their exact scope), a "Do not conclude" box, and a small control:

1. **The extra two years hiding in "more than".** 730 days served leaves two elections and ten years; 731 leaves one.
2. **A perfect tie does not finish the election.** 269 to 269 goes to the House, where 25 to 25 chooses nobody.
3. **Thirteen States can stop 37.** Three fourths of 50 is 38.
4. **Who has the powers during the four-day "unless"?** The model's reading, and the other reading, stated.
5. **The lock can be removed before the door.** The Article V two-step, under the words-alone and the self-protecting
   readings.

`data/tour.json` is the only copy of the prose, and `tools/tour.py` checks each number, quotation and theorem name
against the checked data, so the tour cannot drift from the proofs. A browser check found "6 years and 1 days";
slice 15b fixed the wording and added a gate check for it.

## Validations 7 and 8

Validation 7 gave CHANGES. One major finding was real: the mutation self-test did not check that its temporary copy
was made, so a failed copy would have let it mutate the real model file. One was a false alarm: the tour slices were
only specs at the reviewed commit, and the reviewer read their acceptance criteria as claims. Slice 14 fixed the real
findings, and the same scanner pattern in `tools/gen_bills.py`.

Validation 8, at `2da94f2`, gave **SHIP with no finding of any level**: the first fully clean review of the day.
Across eight reviews the findings got smaller each time: a fail-open gate, overclaims, a reading that differs from the
words, name-only links, scanner syntax, test isolation, and then nothing.

## Slices 15 and 16: one command for a stranger

`bash tools/reproduce.sh` checks the prerequisites and runs everything; `REPRODUCING.md` explains it, with a worked
example from a sentence on the site to its theorem, fingerprint, Python check and quotation. CI runs the same
command.

We ran it ourselves on a fresh clone, and it stopped: it asked for Python 3.10, but the tools run on 3.9, the
default Python on a Mac. No review had found this. Slice 16 set the real minimum (3.9: `ast.unparse` and
`str.removeprefix`) and added a CI job for it. That job failed at once, because the current GitHub image has no 3.9
for `actions/setup-python`; it now installs 3.9 with `uv`. From a fresh clone the whole check takes about 85 seconds.

## Slice 17: a new model, Article I, Section 7

With all planned work done, the owner picked a new part of the Constitution: how a bill becomes law. Codex wrote the
design (`docs/design/17-presentment-codex.md`): 14 quotations, 7 types, 18 definitions, 10 general theorems, the
oracle grids, a list of risks with the acceptance check that blocks each one, and a plan of slices sized to the
20-minute limit.

The readings are written down, not hidden:

- **Ten Days (Sundays excepted).** The day of presentment is not counted, the tenth counted day is still in time,
  and only Sundays are skipped. So the window ends 11 or 12 calendar days after presentment, by weekday. The
  theorems prove the maximum of 12 and refute the tempting "always ten calendar days".
- **The pocket veto is an input.** Whether an adjournment prevents the return of a bill is contested. The model does
  not decide it; `preventsReturn` is a parameter that nothing computes.
- **Override.** Two thirds of the House of origin, then of the other House, with the denominator as an input. Roll
  calls and journal entries are recorded, but they are not conditions of law.
- **The three paths.** A presented bill becomes law exactly by signature, override or lapse. The path definitions do
  not read the outcome function, so the theorem is not true by definition.

Seven slices (17a to 17g) passed in 54 minutes, each on its first round, and every statement is exactly the one in
the design. A test change to a definition with no theorem made the comparator fail with 54 differences. The sixth tour
story, "Why ten Days can mean twelve calendar days", has a weekday control; a browser check matched it by hand.
Validation 9 gave SHIP with one minor finding: the build report still gave the old job count.

## Slice 18: the 27th Amendment, and a third reviewer

Codex ranked four unmodeled clauses and picked the 27th Amendment: no law that varies the pay of Congress takes
effect until an election of Representatives has intervened. Its general result is not obvious: one election can clear
every pay law enacted before it, for a list of any length. What counts as varying pay and which election qualifies
stay inputs; counting an election at the effect point is a written choice, and the strict reading breaks three
theorems.

Slice 18c timed out at 20 minutes and lost its work. The proofs were not the cause: all eight designed theorems
compiled at once in a scratch file (one needed a syntax fix). The gate was the cause. A full gate run now takes about
five minutes, so a doer that runs it three or four times spends the whole limit. With the tested proofs in the spec and
the rule "run the full gate once, at the end", 18c to 18f passed in 39 minutes.

Then the owner signed in to Kimi again, and the build got its first review from a third provider, in parallel with
Codex review 10. Both gave SHIP, and they found different things. Codex found an overclaim in a doc comment and a stale
"State at HEAD" section. Kimi found a point of law that ten Codex reviews had missed: the model named only one
alternative to its pocket-veto reading, not the contested "protective return". Neither found two tour lines that showed
raw code marks, or a committed page that no gate checked for freshness; a browser check and a stale diff found those.
Slice 19 fixed all seven.

## What it cost

| Item | Amount |
|---|---|
| Wall time, cloud sync to slice 06 pass | 72 minutes |
| Wall time, survey to slice 08 pass | about 20 minutes |
| The harness runs | 8 (one failed on sign-in, one escalated) |
| Lean lines changed in `USC/` and `Leanvidhan/` | 6 added, 5 removed |
| Codex validation 1 | 2.26 M input tokens (94% cached), 16 k output |
| Codex validation 2 | 1.93 M input tokens (94% cached), 21 k output |
| Codex survey for slice 07 | one read-only run |
| Slices 07 and 08 | 6 and 4 minutes, no fix round |
| Codex validation 3 | 1.98 M input tokens (94% cached), 18 k output |
| Slice 09 | 8 minutes, no fix round |
| Codex validation 4 | 2.43 M input tokens (94% cached), 14 k output |
| Slices 10a to 16 | 17 slices passed; 3 runs lost their work to timeouts (1 doer, 2 review) and passed on a rerun |
| Codex validations 5 to 8 | SHIP (2 minor), CHANGES (3 major), CHANGES (1 major, 1 false alarm), SHIP (none) |
| Reproduction from a fresh clone | about 85 seconds |
| Slices 17a to 17g (Article I, Section 7) | 54 minutes, no fix round |
| Codex validation 9 | SHIP, 1 minor (fixed) |
| Slices 18a to 18f (27th Amendment) | 61 minutes of runs, one lost to a timeout |
| Codex validation 10 and Kimi validation 1 | both SHIP; 3 minor, 2 nits (fixed in slice 19) |

## What SHIP does not mean

- **A green build is not a correct reading of the law.** The kernel checks that each proof proves its statement.
  It does not check that a model of the 25th Amendment is a good reading of the 25th Amendment. Each model quotes
  the words it reads, so a person can judge that.
- **The fingerprint protects the text, not the meaning.** It shows that no statement changed to make a proof pass.
- **The reviewer could not run Lean.** Codex's sandbox has no `lake`. It trusted the gate output that we gave it and
  checked that the scripts test what they claim. CI on GitHub is the independent evidence that the build passes.

## Lessons

1. **Put the gate first, and make it fail closed.** A check that runs "if the file exists" is a check that an
   agent can delete.
2. **Review the whole, not only the diffs.** Five clean diff reviews did not see a fail-open gate. One whole-repo
   review did.
3. **When two models deadlock, look for a missing decision.** Slice 06 run 1 did not fail on code. It failed on two
   questions that only the owner could settle. Written into the spec, they took one run.
4. **Keep the doer away from git.** A doer that commits breaks the delivery rule of the harness, even when its
   work is good.
5. **Use a second provider as the reviewer.** The useful findings of the day came from Codex reviewing Claude's
   work, and the useful refusals came from Claude defending its work with evidence.
6. **Make honest claims smaller before you make them larger.** Slice 06 fixed two overclaims by making the
   docstrings exact. Slice 07 then proved larger claims. The overclaim never had to stay while the proof was
   written.
7. **Use the second model to plan, not only to judge.** The survey that defined slice 07 came from Codex, read-only.
   It also showed that our first idea of the general theorem was false in the model.
8. **A good spec makes the loop fast.** Slices 06 (run 2), 07 and 08 each passed with no fix round, in 4 to 7
   minutes. Each spec named the files, the exact statements, the checks, and the decisions in advance.

9. **Ask what is worth doing, not only whether it is right.** After four SHIP verdicts, Codex's ranking put a
   reading audit first. It found a proved theorem that is true of the model and not of the words.
10. **Names are not links.** 176 checks matched their theorems by name. Only a comparison of values (76,607 rows)
    shows that Lean and Python compute the same thing, and a mutation test shows that the comparison can fail.
11. **A gate that reads source text is only as good as its parser.** Test the scanners with the forms that the
    author did not write: `private theorem`, a name on the next line, `sorryAx`.
12. **Size the step to the limit, and save the work.** Three runs today did good work and lost it: a doer timeout
    and two review timeouts. Smaller slices and a longer review limit fixed the runs; keeping unfinished work is
    the harness fix that is still paused.
13. **Run the stranger's path yourself.** Eight reviews passed a script that would turn away a default Mac. One
    run from a fresh clone found it, and the CI job for the fix found a second problem at once.
14. **Write honesty into the product, not only the report.** Each story of the tour has a "Do not conclude" box,
    and a gate fails if one is removed.
15. **A design that names its risks makes the loop fast.** The design for Article I, Section 7 listed how a doer
    could overclaim or write a vacuous theorem, and the acceptance files blocked each one. Seven slices passed with
    no fix round.
16. **Make the gate cheap to run once, and say so.** As the gate grows, a doer that runs it after every change
    runs out of time. Test the hard part first and tell the doer to run the full gate one time.
17. **Add a reviewer from another provider before you trust a streak.** Ten reviews from one provider missed a
    point of law that the first review from a third provider found.
18. **Never write "HEAD" in a record.** A section named "State at HEAD" was wrong one slice later. Name the commit.

## Files

- the handoff notes (not published): the plan that the cloud session left.
- the slice specs (not published): the spec and acceptance file of each slice.
- `reports/lean-build.md`: each compile error and its correction.
- `docs/reviews/`: the review receipts (`lean-build-e49a5f1-receipt.md` after slice 06,
  `lean-build-100491a-receipt.md` after slice 08, `lean-build-898da48-receipt.md` after slice 09, `lean-build-c31c0e6-receipt.md` after slice 10, `lean-build-2da94f2-receipt.md` after slice 14).
- `docs/model-readings.md`, `reports/faithfulness-v1.md`: the readings and their audit.
- `docs/design/`: the Codex designs of slices 11 and 13 and the findings of validation 6.
- a local setup script (not published), `tools/verify.sh`, `tools/audit.sh`, `tools/audit_selftest.sh`: the loop and the gates.
