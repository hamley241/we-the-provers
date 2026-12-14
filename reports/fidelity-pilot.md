# Fidelity pilot: a blind Codex check of 5 definitions against their words

- **Date:** 2026-12-13. **Status:** pilot only. Nothing here is in the gate.
- **Question:** Lean proves that the theorems follow from the definitions. Does each definition mean what its clause
  says? Until now only `reports/faithfulness-v1.md` asked this: the doer wrote it, and Codex reviewed it with the doc
  comments and the plan in view. This pilot asks a reviewer that sees neither.

## Method

1. `tools/fidelity/packet.py` writes one packet for each unit (`tools/fidelity/pilot.json`): the sentences of the
   clause as ratified (`data/provisions.json`), and the Lean declarations with every comment blanked
   (`tools/leansrc.py`) and meaningful names replaced (`twoThirds` → `f`, `majorities` → `g2`, ...). No theorem, doc
   comment, plan or reading note reaches the reviewer. The tool fails if a hidden name is still in the code.
2. `tools/fidelity/run.sh` runs two separate Codex calls (`gpt-5.6-sol`, read-only, in an empty folder):
   - **Call 1** gets the clause only, and writes its meaning, cases and ambiguities as JSON.
   - **Call 2** gets the clause, call 1's meaning and the code. It must give a concrete counterexample (a Lean call of
     `f`) for each mismatch, list each reading choice, and mark the ones that courts control.
   The prompts are in `tools/fidelity/prompts.md`. Two calls enforce "meaning first", instead of asking for it.
3. Each counterexample was run in Lean (`reports/fidelity-pilot/check.lean`) and in the Python mirror.
4. A separate Codex call with web search found decided cases on the ten-day clause
   (`reports/fidelity-pilot/courts-ten-days.md`); each one was checked against the model with real dates.

## Units

| Unit | Lean | Clause |
|---|---|---|
| U1 | `twoThirds` | Art. V (proposal); Art. I §7 (override) |
| U2 | `threeFourths` | Art. V (ratification) |
| U3 | `electors` | Art. II §1 cl. 2; 23rd Amendment |
| U4 | `Elections.count12` (+ `nth`, `majorities`, `Outcome`) | 12th Amendment, the count |
| U5 | `Presentment.countedDaysAfter`, `tenDayDeadline` (+ `Weekday`) | Art. I §7, "ten Days (Sundays excepted)" |

## Results

Codex's verdicts: U1 to U4 "mismatch", U5 "faithful with choices". 9 counterexamples in all.

**Each claimed code result is correct (9 of 9):** Lean gives the value that Codex computed, and so does the Python
mirror. The mirror agrees because it repeats the same reading; this is why a mirror cannot find a misreading.

| # | Counterexample | Code gives | Kind | Already known? |
|---|---|---|---|---|
| 1, 2 | `twoThirds 0 0`, `twoThirds 2 1` | true | input outside the domain (no members; more yes votes than members) | no |
| 3, 4 | `threeFourths 2 1`, `threeFourths 0 0` | true | input outside the domain | no |
| 5 | `electors 8 2 6` | 16 | **real gap**: the 23rd Amendment's cap ("in no event more than the least populous State") is not applied | yes, the doc comment says the cap is not in the model |
| 6 | `count12 [6, 7] 10` | `house` | inputs that cannot happen (17 votes from 10 Electors); the text would elect the person with 7 | yes, the doc comment says so |
| 7 | `count12 [] 0` | `house` | edge case: no candidate at all; the text has no answer | no |

**True mismatches on inputs that can happen: 0.** **Known gaps found blind: 2 of 2** (the District cap, the
inconsistent tallies): the reviewer found both with no comment to help it. **Noise: 5 of 9** are inputs outside the
domain or with no answer in the text. They are worth one line each (a precondition), not a fix.

**Reading choices that Codex marked as decided by courts or practice:**
- U1: the denominator of "two thirds" of a House. Codex named the *National Prohibition Cases* (1920) and *Missouri
  Pacific Ry. v. Kansas* (1919): two thirds of the members present, with a quorum. The model's examples use the
  whole membership. This is already disclosed in the doc comment and on both pages ("in practice Congress counts two
  thirds of the members present"); the citations are not yet on the pages and are not yet confirmed here.
- U1, U2, U4: "exactly two thirds / three fourths is enough" and "a majority is more than half": settled; the model
  agrees.
- U5: the day of presentment is not counted: settled; the model agrees (see below).

## Ten-day sanity tests from decided cases

From Codex's web research; each case's dates were run through the model's deadline table (`TEN_DAY_DEADLINE`).

| Case | Presented | Model's last day | What happened | Court | Agrees |
|---|---|---|---|---|---|
| *La Abra Silver Mining Co. v. United States*, 175 U.S. 423 (1899) | Tue 20 Dec 1892 | +11 = 31 Dec | signed 28 Dec, in a recess | law | yes (within the period) |
| *The Pocket Veto Case*, 279 U.S. 655 (1929) | Thu 24 Jun 1926 | +12 = **Tue 6 Jul** | court: 6 Jul is "the tenth day"; no return; Congress adjourned | not law | **yes, the same day** |
| *Wright v. United States*, 302 U.S. 583 (1938) | Fri 24 Apr 1936 | +12 = 6 May | returned 5 May in a three-day Senate recess | valid veto | yes (within the period) |
| *Kennedy v. Sampson*, 511 F.2d 430 (D.C. Cir. 1974) | Mon 14 Dec 1970 | +11 = **Fri 25 Dec** | court: law on 25 Dec, Christmas counted | law | **yes, the same day** |
| *Barnes v. Kline*, 759 F.2d 21 (D.C. Cir. 1985), vacated as moot | Fri 18 Nov 1983 | +12 = **Wed 30 Nov** | day ten 30 Nov, Thanksgiving counted | law (vacated) | **yes, the same day** |

The courts confirm four reading choices of the model: the day of presentment is not counted; only Sundays are
excepted (holidays count); days are calendar days, not legislative days; the tenth counted day is included. The
fifth, "whether an adjournment prevents the return is an input", is **court-controlled**: these cases decide it from
the kind of adjournment and from whether an agent could receive the bill. The model correctly leaves it as an input
and must mark it so. *Edwards v. United States* (1932) is left out: its day of presentment is not confirmed.

The quotations and dates are from one Codex research pass. Before any of them goes on a page or into a theorem's doc
comment, a second fetch must confirm them.

## What the pilot shows

1. The method works: a blind reviewer found both known gaps from the clause and the code alone, and computed every
   code result correctly.
2. It found no new error in these 5 definitions on inputs that can happen.
3. About half of the counterexamples were noise (impossible inputs). Change for the full run: call 2 must give
   counterexamples on inputs that can happen, and report impossible inputs separately as "domain" items.
4. The court tests are the strongest result: the model's tenth day equals the court's tenth day in three decided
   cases.

## Proposed next steps (not done; the owner decides)

1. Fix prompt 2 (domain items apart), then run the about 40 definitions of `docs/model-readings.md`.
2. Store each real counterexample and each court test in `data/fidelity_cases.json` (pinned), with a mark
   `code-wrong`, `reading-choice`, `ambiguous` or `court-controlled`; the owner or Kimi decides each mark.
3. Add a deterministic `tools/fidelity_check.py` to `verify.sh` that runs the stored cases in Lean and Python.
4. Write the three same-day court cases as Lean theorems (for example, presented on a Thursday, the last day is
   +12, as in *The Pocket Veto Case*), after a second fetch confirms the facts.
