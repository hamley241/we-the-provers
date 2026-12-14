# Mutation test of the Lean model

Date: 2026-12-13. Tool: `tools/model_mutation.py`. Receipts: `reports/model-mutation/` (`first-run.json`,
`run.json`, `by-hand.json`, `planted.json`).

## The question

The theorems prove what the code does. Do they also hold the code to one meaning? If one rule of a definition
changes, some check must fail. A change that no check sees is a rule that nothing tests.

## The method

Each mutant changes one token in the body of one `def` or `abbrev` of the model (`USC/Model.lean`,
`USC/Model/*.lean`): `<` and `≤` swapped (also `>` and `≥`, `==` and `!=`, `Nat.blt` and `Nat.ble`), `∧` and `∨`
swapped, `&&` and `||` swapped, a `!` removed, `true` and `false` swapped, a number made one larger or one smaller.
Then `lake build --wfail` runs. If it passes, the oracle runs: it compares the Lean model with our own Python copy on
99,400 inputs. A kill is labelled by the first error that is in a theorem or an example; a mutant whose first error is
in the changed definition itself did not compile, and tests nothing.

## First run: 14 rules that nothing independent held

The first run (285 different mutants; the tool listed two of them twice, which the review found) killed each mutant,
but **13 only by the oracle**. The oracle compares the model with a second copy that we wrote from the same reading,
so it sees a change but cannot say which version is right. Nothing independent held these rules:

- `countOld` (Article II before the 12th Amendment): the strict majority, and the factor 2;
- `senateChooses`: a quorum of exactly two thirds;
- `signaturePath`: a signature on the last of the ten days;
- `otherMeasureClearsArticleI7`: a vote on adjournment clears without approval;
- `octoberAfter`: the 15th of October;
- the dates of the 22nd Amendment (proposed 1947-03-21, operative 1951-02-27) and of Truman's tenure.

**One more rule was held by nothing at all.** `inTime` (Article V time limits: a last ratification on the last day of
the seven years is in time) looked killed, but only because the change broke its `Decidable` instance. With the
instance repaired, the change (`≤` to `<`) passed every theorem and every oracle row. The reading is disclosed in the
code and the notes; no test held it.

`USC/Tests/Boundaries.lean` now states each of these rules at its exact boundary, from the words.

## Second run, with the boundary tests: 291 mutants, 0 survivors, 0 held by the oracle only

| Killed by | Mutants |
|---|---|
| A theorem in the same model file | 239 |
| A theorem, after a broken `Decidable` instance (each checked; see below) | 10 |
| A boundary or history test (`USC/Tests/Boundaries.lean`, `USC/Tests/History.lean`) | 15 |
| The fixed fidelity cases (`USC/Tests/Fidelity.lean`) | 11 |
| A case file (`USC/Cases/`) | 4 |
| Did not compile (tests nothing) | 12 |

The 12 that did not compile change a pattern (`atNoon`, `nth`, `countedDaysAfter`) or use `Nat.bne`, which core Lean
does not have. Two of those rules are held another way: the planted errors N07 (`atNoon` with its results swapped)
and N12 (`countedDaysAfter` one day off) were killed by theorems.

For 10 mutants the first error is in a `Decidable` instance. For 8 of them a later error is a failed proof
(`omega`, `decide` proved the opposite, a failed rewrite). The other 2 were built again by hand with the instance
repaired (`by-hand.json`): `confirmed` (∧ to ∨) was killed by a theorem; `inTime` survived, and is the survivor
above. With the new boundary examples the repaired `inTime` mutant is killed by `USC/Tests/Boundaries.lean`. The
second run was made before those examples existed, so its row for `inTime` shows the instance error only.

## Planted errors

The 26 errors planted for the two recall tests of the blind review (`reports/fidelity-recall.md`,
`reports/fidelity-roles.md`) also ran through the gate. Each was killed by the build (`planted.json`).

## Limits

- **A mutant changes one token.** The bug of E49 was a missing input (`disapproved`), which no token change makes.
  The gate holds the code to its current meaning; the blind review and the history replay test whether that meaning
  is the Constitution's.
- The tool does not change `=` in a proposition, a constructor, or the order of match arms, and does not repair
  instances by itself (the `inTime` survivor was found by hand).
- The run is not in the gate (it takes about 40 minutes); the boundary tests that it produced are.
