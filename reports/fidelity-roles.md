# Fidelity with role lines: a fair recall test and a full run

Date: 2026-12-13. Reviewer: Codex (gpt-5.6-sol, reasoning effort high), the same blind pass as
`reports/fidelity-full.md`: the clause, an independent reading of the clause (call 1, reused), and the Lean code
with neutral names and no comments. New in call 2: one line that says what the code is meant to compute (its
role), and a request to list inputs that the code does not use (`tools/fidelity/prompts.md`, "Call 2 with a role").

## How the test was made fair

1. **Roles first.** Codex wrote the role lines for all 43 units from `docs/model-readings.md` and the rename maps
   only (E24 by hand from its note, because Codex left it empty). They were committed in `e2e986c`
   (`tools/fidelity/roles.json`, sha256 `ed0a08b0…16bf`) before any new error existed.
2. **New errors after.** 13 new errors (N01–N13), each in a unit that the first recall test did not use, were planted
   on a scratch branch, the packets were written, and the branch was deleted. The errors and the code that Codex saw
   are in `reports/fidelity-roles/recall/`.
3. **Controls.** All 43 units without errors ran with the same roles (`reports/fidelity-roles/full/`).

## Recall: 11 of 13 as a mismatch, 13 of 13 named somewhere

| Error | Unit | Kind | Result |
|---|---|---|---|
| N01 | E01 two thirds | `≤` → `<` | found |
| N02 | E05 elections | `<` → `≤` | found |
| N03 | E12 four days | 4 → 3 | **missed**: listed as a reading choice ("the endpoint is excluded"), not a mismatch |
| N04 | E14 vote of Congress | and → or | found |
| N05 | E16 majority of Electors | `blt` → `ble` | found |
| N06 | E18 the three highest | `< 3` → `≤ 3` | found |
| N07 | E20 at noon | two results swapped | found |
| N08 | E28 House floor | `≤` → `<` | found |
| N09 | E34 October 15 | `<` → `≤` | found |
| N10 | E40 revenue bills | negation removed | found |
| N11 | E43 valid tally | `0 <` → `0 ≤` | **missed**: the zero denominator was listed as an impossible input, although the role asks for a positive one |
| N12 | E45 counted days | off by one day | found |
| N13 | E47 timely return | `≤` → `<` | found |

The first test (`reports/fidelity-recall.md`, no roles, other errors) also found 11 of 13. The two tests use
different errors, so they do not show that the roles raise recall. They show two things: the earlier 13 of 13 with
hand-written roles was too high, and a reviewer can see an error and still file it in the wrong place. A run should
read `domain_issues` and `reading_choices` too, not only `mismatches`.

## Full run with roles: 59 findings, no new gap

Each counterexample was run in Lean (`reports/fidelity-roles/replay.json`, `tools/fidelity/replay.py --current`):
53 ran and each matched the result that Codex gave. The 6 others (propositions of E23, and E35 calls that the tool
could not open) were proved by hand in `reports/fidelity-roles/check6.lean`, and each also matched. Codex then sorted each finding, in the repository, against the
register and the reading notes (`reports/fidelity-roles/triage.md`):

| Class | Findings |
|---|---|
| A deviation in the register | 24 |
| A choice or omission stated in the reading notes or a fixed case | 18 |
| Out of scope, as the note says | 5 |
| A wrong reading of the role or of an input | **12** |
| New gap | **0** |

12 wrong readings were seen in the run with roles; separate runs cannot show how many the roles caused, and E23,
E25 and E26 had wrong readings without roles too. Four (E10) come from one role line that named `houseN` without
saying that it is the number of votes given; Codex read it as the "no" votes. A role line must give the meaning of
each input, not only its name.

## What this changes

- Role lines do not replace the fixed cases or the register: with roles or without, about 2 of 13 errors are not
  reported as a mismatch.
- The next role file should state each input's meaning. The 12 wrong readings show where (E10, E23, E25, E26, E36,
  E48, E49).
- No code change: the run found no gap that the register, the notes or the scope does not disclose.
