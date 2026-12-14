# Fidelity pass, full run: a blind Codex check of every model reading

- **Date:** 2026-12-13. **Status:** a record, not a gate. Nothing here changes a definition or a theorem.
- **Method:** the same as the pilot (`reports/fidelity-pilot.md`), with one change: prompt 2 now asks for
  counterexamples on inputs that can happen, and lists impossible inputs apart as `domain_issues`.
- **Units:** `tools/fidelity/units.py` makes one unit for each entry of `docs/model-readings.md`: 43 units. Two entries
  have no `cite` and are not in the pass: `sevenYearsAfter`/`inTime` (date arithmetic) and `lit`/`Article.follows`
  (the ribbon). Each packet has the clause sentences and the Lean code that the entry names, with every model
  declaration that it uses, all comments blanked and the defined names hidden.
- **Calls:** 86 (two for each unit), `gpt-5.6-sol`, read-only, each in an empty folder. Receipts: `reports/fidelity-full/`.

## Codex's verdicts

| Verdict | Units |
|---|---|
| faithful | 4 |
| faithful with reading choices | 19 |
| mismatch | 20 |

It gave 62 counterexamples on inputs that can happen, 65 domain issues (impossible inputs, kept apart), and 125
reading choices, 26 of them marked as decided by a court or by settled practice.

## Triage of the 20 "mismatch" units, checked in Lean

Each claimed counterexample was run in Lean (`tools/fidelity/replay.py`, output `reports/fidelity-full/replay.json`):
69 runs of 62 calls (E49 twice: before and after the fix), plus one proof for E23, whose result is a proposition
with no decision procedure. **In each of the 63 calls, the result that Codex said the code gives is the result that
Lean gives.** The disagreements are about what the text gives, not about what the code does.

| Kind | Units | What Lean shows |
|---|---|---|
| **Undisclosed gap, fixed** | E49 | before the fix, `true` with no disapproval; now `false` with `disapproved = false` and `true` with `disapproved = true` (7 calls); theorem `repassage_needs_disapproval` |
| Disclosed reading choice, found blind | E05, E11, E12, E13, E28, E36, E44, E48, E51, E52, E53 | the code result as stated; the doc comment names this choice and its alternative |
| Alternatives by design | E23, E25 | E23: the step is lawful because the guard is false, a proof in Lean; this is the published theorem `two_step`. E25: four competing doctrines, results as stated |
| Scope: the function has a narrower role | E08, E14, E20, E40 | E08: `presidentLeaves` is the event "removed, dies or resigns" (its doc comment), and the reviewer asked about a day with no event; E14: timing is in `congressTick`; E20: the law of Congress is outside this function; E40: "raises revenue" is an input |
| Reviewer error about the text | E26 | Lean gives `false` with consent and `true` without. `Doctrine` is the set of protected features, so consent removes the protection, as the words say; the reviewer read `true` as "allowed" |

E24 (`Feature`, a type with no function) was run again alone: verdict "faithful", no counterexample
(`reports/fidelity-full/E24.rerun.*`).

### E49, `otherMeasureClearsArticleI7` (fixed on main in `d15e72d`)

The words: "Every Order, Resolution, or Vote ... shall be presented to the President ... and before the Same shall
take Effect, shall be approved by him, or **being disapproved by him**, shall be repassed by two thirds of the Senate
and House of Representatives".

The code accepted a repassage by two thirds whether or not the President disapproved. It now takes `disapproved` and
needs it on the path of repassage. The theorem `repassage_needs_disapproval` states that, for each kind, origin and
attempt, a measure that needs presentment and that the President did not approve or disapprove does not clear.
Lean and the Python mirror agree on 99,400 oracle rows.

**The bill path has no such gap.** For a bill, the disapproval is the return with objections, and `overridePath`
is `timelyReturn presented action && overrideApproved origin attempt`. Lean proves that `overridePath` is `false`
for `noAction` and for `signed`, on each weekday. A disclosed choice remains: the records of the return (the
objections entered and sent) are procedure, not conditions of law (E44, E48).

**The JavaScript engine** (`site/engine.js`) has no model of presentment: it applies the text of bills and computes
the Article V numbers. There is nothing in it to change; the three engines agree because only Lean and Python compute
this definition.

### What the blind pass confirms

- Every disclosed narrowing was found again with no comment to help: the District's cap (pilot), the 22nd
  Amendment's exemption that is narrower than the words (E36), the per-State floor that does not win over the ceiling
  (E28), the counting of the four and the twenty-one days (E11 to E13), the records of an override that are procedure
  and not conditions of law (E44, E48), and the same-day order of an election and an effect (E51 to E53).
- Of the readings that a blind reader disputes, two were not disclosed: E49, a code error, now fixed; and the meaning
  of `noAction` in E48 (calls 1 and 2: the model has no "pending" outcome), a reading choice, now disclosed as DEV-09.
  The second was first sorted as disclosed; the mapping of each call to its choice for the register showed that it was not.

## Court-controlled points, checked against sources

Codex named 26 points from memory. Each was checked against a primary or reliable source (law.cornell.edu U.S.
Reports texts, the Constitution Annotated, House Practice, Deschler's Precedents, CRS reports, the National Archives).
The record with the URLs read is `data/court_points.json` (`reports/fidelity-full/court-verified.json`).

| Mark | Points |
|---|---|
| confirmed | 13 (C02, C07, C10, C11, C13, C17, C18, C21 to C26) |
| practice, with a source | 6 (C04, C05, C09, C12, C14, C20) |
| practice, no source found | 4 (C01, C03, C06, C16) |
| wrong | 3 (C08, C15, C19) |
| not found | 0 |

The wrong ones:

- **C08.** *Department of Commerce v. Montana*, 503 U.S. 442 (1992), does not support the national reading of the
  ceiling of Article I, Section 2. It recounts Washington's veto of 1792, which applied the limit to the numbers of
  each State. This supports `StateAllowed`; the register says so at DEV-05.
- **C15.** *Missouri Pacific Ry. v. Kansas*, 248 U.S. 276 (1919), gives no count of the votes for the override, so
  "substantially more than two thirds" is not in the case.
- **C19.** *Edwards v. United States*, 286 U.S. 482 (1932), does not say how the ten days are counted. *The Pocket
  Veto Case*, 279 U.S. 655 (1929), holds that they are calendar days, Sundays excepted; House Practice says that the
  day of presentment is not counted. The model's count agrees; its source is not Edwards.

Two qualifications of confirmed points:

- *Missouri Pacific* says two thirds of the members **present**, a quorum present. "Present and voting" is the
  practice of Congress (House Practice, Deschler ch. 30), not the words of the Court.
- *Field v. Clark*, 143 U.S. 649 (1892), holds an enrolled act conclusive, and expressly leaves open the omission
  of a journal entry that the Constitution requires (for example the yeas and nays). No case decides DEV-08.

The register (`data/deviations.json`) may name a case only through a checked court point; `tools/fidelity_check.py`
fails otherwise.

## The register and the gate (steps 3 and 4)

- **Fixed cases.** `data/fidelity_cases.json` has each of the 69 runs as a case: the call, the result that the code
  gives, the result that the blind reader says the text gives, and why they differ (`follows`: a deviation by its ID,
  scope, design, or text). 38 cases follow a deviation. For E49 with a disapproval, the cases with a missing record
  follow DEV-08 (the records are procedure), and the case with every record follows the text. `tools/fidelity_check.py` writes `USC/Tests/Fidelity.lean`, one `example` for each case,
  and `lake build` checks them. A test: with the condition `sentWithObjections` removed from
  `overrideProcedureComplies`, all model theorems still compile and `FC-E44-2` fails the build.
- **Deviation register.** `data/deviations.json` has 10 entries. The 11 units with a disclosed choice hit 9 distinct
  choices, and E48 showed one more choice that no comment stated: `noAction` is the end of the ten days, and the model
  has no "pending" outcome. That choice is now in the doc comment of `PresidentialAction` and is DEV-09. For each entry
  the tool checks the definitions, the citations, that the `doc_anchor` sentence is in the comments of the Lean file,
  and the list of theorems that use the definitions (also through a qualified name such as `Apportionment.Allowed`).
  Each "narrower than the words" comment must have an entry. A case name (`X v. Y`) is allowed only through a court
  point with the mark "confirmed" whose case has both parties. These checks find a missing or stale link; they do not
  check that the prose of an entry is right, which a reader must still do.
- **DEV-05 reaches the case ThirtyThousand.** The national reading `Allowed` is used by eight theorems, three of them
  in `USC/Cases/ThirtyThousand.lean` (`what_the_words_allow`, `sizes`, `first_house_needed`). The one source found
  on the point (Washington's veto of 1792, quoted in *Montana*) supports the per-State reading instead.
- **The 22nd Amendment exemption first.** DEV-06 (`remainderApplies`, narrower than the words) is used by two
  theorems: `Sunsets.remainder_needs_both_dates` and `Sunsets.truman_exempt`. Both are about Truman, for whom the two
  readings agree, so no theorem states something that the words contradict.
- **The site.** The Read view shows each entry under the clause that it changes (Article I, Sections 2 and 7; the
  22nd, 25th and 27th Amendments).
- **Recall.** `reports/fidelity-recall.md`: 11 of 13 planted errors found.

## Limits of this pass

- Every counterexample was run in Lean; each code result that Codex gave was correct (63 of 63 here, 9 of 9 in the
  pilot). Its errors are about the text and the role of a function, not about the code.
- One reviewer (Codex). One of its 20 "mismatch" verdicts was its own error; it can also miss a mismatch: it found
  11 of 13 planted errors (`reports/fidelity-recall.md`).
- The fixed cases are point tests: 69 inputs. A change of a model that alters no result on these inputs passes them;
  the theorems and the 99,400 oracle rows cover other inputs, but not every combination (for example the records of
  an override in combinations that no case fixes).
- Hiding names removes context that the code needs (E23, E25, E26): a blind reader cannot tell competing doctrines
  from a wrong encoding. A later run can give a one-line neutral role for each type ("the set of protected features")
  without the name.
- Codex named the court cases from memory; 3 of its 26 points were wrong (see above).

## Next steps (the owner decides)

1. Role lines: done (`reports/fidelity-roles.md`). With roles written before the errors, 11 of 13 new errors were
   reported as a mismatch and the other 2 were named as a reading choice or an impossible input. The full run with
   roles found no new gap; 12 of its 59 findings came from a wrong reading of a role or an input.
2. DEV-09: kept as a disclosed choice (the outcome is the final one); a "pending" state would answer no question of
   the project.
3. DEV-05: done; the case ThirtyThousand now gives its bound under both readings.
