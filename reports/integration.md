# Integration record

What the integrator changed after the agents and the two verifiers reported, and why.

## After the build agents (reports A to E)

- Text: applied the 42 corrections of the witness vote (`data/text_patch_applied_1.json`). `tools/apply_text_patch.py` moved 52 quotations to the corrected words.
- Map: `a2_s1` by Amendment 25 changed from `strike` to `modified` (agents A and E: the words on a double vacancy stay in effect).
  `a1_s4` by Amendment 20 got the day 19331015 (Section 5 of the amendment). Added `modified a1_s2 by 16` (GPO annotation).
  Added the kind `expired` and two entries for the 1808 clauses.
- Engine: an entry can have its own `day`; kind `expired`.

## After the Lean review (reports/V2.md)

- B1: the gate compares the generated files before and after the tools, with no git state change.
- C2: `tools/statements.py` and `data/statements.json`; the gate fails on a statement change that is not recorded.
- C1, C3, C4: stronger Python checks for five theorems in `USC/Model.lean` and two in `tools/cases.py`.

## After the audit (reports/V1.md)

- Finding 1 (the witness vote was not a check): `tools/textvote.py` now fails when our text is an outlier in a place that is not accepted.
- Finding 2 (four places differ from official pages): two applied, two taken back.
  The audit used WebFetch, which returns a model's answer. The bytes of the witness copies contradict two of the four:
  "The President" (all 7 copies, with the GPO print) and "greatest Number" (6 of 7, with the copies made from constitution.congress.gov).
  Applied: the comma in "as Vice-President, and of the number", and the commas in Article III Section 2 (National Archives reading).
  See `data/text_patch_applied_2.json` and `data/text_patch_applied_3.json`.
- Findings 3, 4, 5, 8 (bills, map fields, expected files and history values not protected): `tools/pins.py` pins 87 data files and runs last.
  This shows a change. It does not prove that a value is right.
- Finding 6 (README numbers): corrected from tool output (142 paragraphs, 33 doubts, 2,173 texts, 260, 365 statements, 205 and 4).
- Finding 7 (1792): 135 Electors appointed, 132 voted; marked not confirmed, with the source.
- Finding 9 (map): added `modified a3_s2 by 11` for the foreign-State passage. A duplicate Lean name that this made was caught by `tools/gen_bills.py` and corrected in `tools/check.py`.
  Not done: `expired` for the first apportionment, the first Senate classes, the adoption-time citizenship words, the seven-year clauses and the 22nd Amendment exemption. The README says that the count of words not in force is a lower limit.
- Finding 10 (the applied corrections could not be traced): they are now in `data/text_patch_applied_1.json`, `_2` and `_3`.

## Statement changes (for `data/statements.json`)

- `USC/Text.lean`: one more citation (`modified_a3_s2_by_11_2`), and citations whose quoted words moved with the text corrections.
- `USC/Model/Elections.lean`, `USC/Rules/*`: quoted words moved with the text corrections. No theorem was made weaker.

## Not done from the audit

- Engine lines that no test reaches (38 of 177 changed lines passed), for example the `or` operator of the charter and a bill on the day of the last edit.
- Four charter doc lines say more than their quotation tests.
- The 16th Amendment proposal date: the data has July 12, 1909; an archives.gov page gives July 2.
- 45 elections and 423 rules were not in the audit samples.
