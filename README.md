# We the Provers

[![check](https://github.com/hamley241/we-the-provers/actions/workflows/lean.yml/badge.svg)](https://github.com/hamley241/we-the-provers/actions/workflows/lean.yml)
[![Lean 4 v4.36.0](https://img.shields.io/badge/Lean-v4.36.0-blue)](lean-toolchain)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)

**The United States Constitution in Lean 4: a computer checks every proof, and every clause that a model quotes is
checked against the text.**

- **See it:** [hamley241.github.io/we-the-provers](https://hamley241.github.io/we-the-provers/). Pick a weekday and
  see why the President's "ten Days (Sundays excepted)" is 11 or 12 calendar days. The
  [explorer](https://hamley241.github.io/we-the-provers/explorer/) shows each provision as it stood on any day from
  the ninth ratification (21 June 1788; the new government began on 4 March 1789), and tests a proposed amendment.
- **Check it:** `bash tools/reproduce.sh` on a fresh clone builds every proof and runs every gate in about two
  minutes. See [REPRODUCING.md](REPRODUCING.md).
- **Read the limits** before you quote a result: [What this is not](#what-this-is-not).

A companion to [Leanvidhan](https://github.com/Kuberwastaken/leanvidhan), which did this first for India's
Constitution; its method and Lean kernel are used here (Apache 2.0).

## What we found

Each finding has its sources and the caveat that must go with it in [docs/findings.md](docs/findings.md).

- **The House Manual's Constitution leaves out three words** ("the", "of", "the") that the enrolled originals, the
  National Archives and the Library of Congress texts have. A difference of text, not a proved printing error.
- **Online copies differ in words** ("lie" for "be", "on" for "of", "The" for "This"), found by a collation of 10
  copies.
- **About nine words in ten of the 1787 text still operate**, under our map of superseded text.
- **"ten Days (Sundays excepted)" is 11 or 12 calendar days**, and the model gives the tenth day that the Supreme
  Court counted in the Pocket Veto Case (6 July 1926).
- **The 22nd Amendment allows exactly ten years** on the path of finishing up to two years of another person's term
  and then winning twice; one day more allows only one election.

## How we know it is right, and where it may not be

| Check | What it shows | Record |
|---|---|---|
| Lean kernel, `lake build --wfail` | 268 theorems and 110 examples; no `sorry`; only the three standard axioms | [lean-build](reports/lean-build.md) |
| Model oracle | Lean and a separately written Python mirror of the same reading agree on 99,400 inputs of 72 definitions | [11c](reports/11c-oracle-models.md) |
| Mutation test of the model | 291 one-token changes: 279 rejected by a theorem or a test, 12 did not compile, none caught only by our own copy | [model-mutation](reports/model-mutation.md) |
| Historical replay | 22 checks on 18 real events (1800 to 2000, the Pocket Veto Case), all pass | [history-replay](reports/history-replay.md) |
| Blind review | a model that had not seen our notes compared code and text in 43 units; its findings are triaged, checked in Lean, and either fixed or disclosed | [fidelity-full](reports/fidelity-full.md) |
| Three AI providers | Claude wrote, Codex and Kimi reviewed; the review receipts, the raw outputs of the blind review and the failures on the way are in the repository | [journey](docs/journey.md) |
| Disclosed readings | 10 places where a model chooses between readings, each named | [deviations](data/deviations.json), [model readings](docs/model-readings.md) |

## What this is not

Not official and not legal advice. It shows what the text says and what a change does; it does not say that a change
is good or bad. Where the meaning is contested, a model either makes the reading an input or adopts one reading and names it. Lean checks the step
from the definitions to the theorems, not the step from the words to the definitions. **No human legal expert has
reviewed the readings yet**: if you can, [the review packet](docs/expert-review.md) takes about an hour, and a
correction is welcome as an [issue](https://github.com/hamley241/we-the-provers/issues/new?template=correction.md).
The arithmetic is elementary on purpose: the work is keeping the words, the models and separate implementations from
drifting apart.

How it was built, with three AI providers and the failures on the way: [docs/journey.md](docs/journey.md).

**History.** This repository starts at release `v1.0.0`, a snapshot of the development repository. Commit hashes in
the older reports and review receipts refer to that development history, which is not published; the slice specs, the
agent instructions and the private review tooling are also left out. Every check runs on this snapshot:
`bash tools/reproduce.sh`.

## Run

    bash tools/all.sh                         # all Python and JavaScript checks; regenerates the generated files
    python3 tools/inforce.py a1_s4 19400101   # the words of one provision in force on a day
    python3 tools/bills.py                    # each bill: accepted or not, tests that fall, lint
    open launch/index.html                    # the front page
    open site/index.html                      # explorer, amendment editor, rules, findings
    lake build && bash tools/audit.sh         # the Lean kernel check (needs elan)

## How it works

**Two layers.** A US amendment does not edit the old text. Thus each provision has the *print* (the words as ratified)
and the *operative text* (the print without the words that a later amendment superseded). Each removal is a dated edit
that must find its exact words. `data/supersession.json` is the map. Its kinds are `strike`, `repeal`, `modified`
(words stay, effect changed) and `expired` (words ended by their own terms, for example the 1808 clauses).

**The text is voted.** `tools/collate.py` aligns 10 copies in 5 independent families, one of them an official print
(GPO House Manual). At the start the copies differed in 239 places and the first source was the outlier in 38.
42 exact corrections were applied, and then 2 more after the audit (`data/text_patch_applied_*.json`). Now the copies
differ in 205 places and our text is the outlier in 4, each accepted with a reason (`data/text_outliers_accepted.json`).
`tools/textvote.py` fails if that changes. Old spelling stays: a modern copy cannot outvote "chuse" or "defence".

**The map is compared with official prints.** `tools/official.py` compares the map with 32 marks from the National
Archives, the GPO and the Senate.

**Rules.** Each of the 142 paragraphs is read into rules: who must, may or must not do what (473 rules).
A rule is a reading. What is checked: each rule quotes the text exactly, and no paragraph is skipped.

**An amendment language.** A bill creates a provision and names the exact words that it supersedes. A clause that
does not find its words is refused. 60 tests are asked again inside each bill; a test that falls is information,
not a fault. Lint finds cross-references that point to text that is not in force.

**Models and history.** Small programs are a reading of quoted words (Article V, the Electors, the 12th, 20th, 22nd
and 25th Amendments, apportionment). `tools/history.py` runs them against 60 elections, 27 ratifications and
47 presidencies.

**The checker is tested.** `tools/mutation.py` breaks each edit in up to five ways. A second and a third engine in
JavaScript must give the same result as the Python engine.
`tools/model_mutation.py` changes the Lean model one token at a time; a change that no theorem, test or oracle row
sees is a rule that nothing tests (`reports/model-mutation.md`).

**The data is pinned.** `tools/pins.py` keeps the sha256 of 92 data files, and `tools/statements.py` keeps a fingerprint
of each Lean statement. A changed value, or a theorem made weaker under the same name, fails until a person records it.

## What we found

- **At least 600 of 7,518 words in the print are not in force**: 488 struck, 112 repealed (the 18th Amendment).
  This is a lower limit: words that ended by their own terms are marked only for the two 1808 clauses.
- **The model agrees with all 60 presidential elections**: 58 by a majority of the Electors, 2 by the House (1800, 1824).
  The Senate chose the Vice President one time (1836).
- **"Electors appointed" or "Electors who voted"?** The text says "appointed". The two counts differ in 10 elections,
  and the National Archives uses one count in 4 of them and the other count in 6. No result changes.
- **The 14th Amendment and rescission.** The official date counts 28 of 37 States, with two States that had voted to
  rescind. Article V has no word on rescission.
- **The 27th Amendment took 202 years.** "within seven years" is in the text of the 18th, 20th, 21st and 22nd only.
- **The 22nd Amendment: on the path of election, the maximum is exactly 10 years**, not less. "more than two
  years" lets a person who served exactly two years win two elections. The model counts only this path (time served
  from another person's term, then elected terms served in full); it says nothing about other paths, such as acting as
  President (`USC/Model.lean`, `tenure`).
- **Article V and the two-step.** The provisos of Article V do not name Article V. On the words alone, an amendment
  can first remove a proviso and then do what it stopped. On the reading that the provisos protect themselves, it
  cannot. Both readings are stated (`USC/Model/Entrenchment.lean`).
- **Article I, Section 7: "ten Days (Sundays excepted)" is not always ten calendar days.** On the model's count (the
  day of presentment not counted, whole days, only Sundays excepted) the last day is 11 or 12 calendar days after
  presentment, 12 for a bill presented on a Wednesday. Whether an adjournment prevents the return (the pocket veto)
  is an input, not decided (`USC/Model/Presentment.lean`).
- **The 27th Amendment: an election at the proposed effect point counts.** On the model's reading (enactment starts
  the interval, the effect point is included, checkpoints record order only) a law that varies the compensation need
  not wait beyond the intervening election. Which laws vary the compensation and which elections qualify are inputs,
  not decided. The model gives only the timing bar of this clause, not validity (`USC/Model/Compensation.lean`).
- **Five members of Congress took their seats below the minimum age.** Here the record and the model differ.
- **Powers over time.** Rules that give a power, duty, ban or right: 180 in 1788, 260 in 1992.
- **Gaps the readers recorded (33 doubts).** The text does not say who counts the electoral votes, who decides that
  a President has an "Inability", or two thirds of what number expels a member.
- **Mutation: 189 broken histories, 188 rejected.** The one that stays is in the repealed 18th Amendment, where no
  text of today exists to compare with.
- **Mutation of the Lean model: one rule that no test held.** A ratification on the last day of the seven-year limit
  is in time. Changed to "before the last day", the model passed every theorem and the oracle. 13 more changes were
  caught only by our own Python copy. With boundary tests added, the second run had 291 mutants: 279 rejected by a
  theorem or a test, 12 that did not compile, none caught by the oracle only.
- **History through the Lean model: 22 checks on 18 historical entries, all pass.** The model gives the Court's tenth
  day in the Pocket Veto Case (6 July 1926, from a Thursday presentment), and its majority predicate rejects the exact
  half of 1836 (147 of 294 electoral votes for Vice President).
- **Bills.** Of 4 real proposals that Congress sent to the States (Equal Rights, Child Labor, Corwin, D.C. Voting
  Rights), only D.C. Voting Rights makes a test fall (it repeals the 23rd Amendment). Two more bills are hypothetical
  and exist only to show the tools.

## What is in the repository

| Path | Content |
|---|---|
| `data/provisions.json` | 53 provisions: the text as ratified, with ratification days |
| `data/supersession.json` | the map, and citations that the Lean model uses |
| `data/witnesses/`, `data/collation.json`, `data/text_patch.json` | the copies, the vote, the corrections |
| `data/rules/` | 473 rules, one file for each provision |
| `data/charter.json`, `data/bills/` | 60 tests, 6 bills |
| `data/history/` | elections, ratifications, presidencies, with source URLs |
| `tools/` | the Python engine and checks, the generators, two Node checks, the gate (`verify.sh`) |
| `site/` | the JavaScript engine and the one-file site |
| `USC/` | Lean: `Text` (generated), `Rules/` (generated), `Charter`, `Bills/`, `Tests/` (generated), `Model*`, `Cases/` (hand-written) |
| `Leanvidhan/` | kernel and language, copied from Leanvidhan |
| `reports/` | one report for each agent that did a part of the work |
| `docs/` | formats, the rule-reading guide, the text sources, the model readings |

## Limits

- The supersession map and the rules are readings by a language model. The checks prove that quotations are exact,
  not that a reading is correct. The map has 17 entries and was compared with official prints, but it is not complete.
- Most checks are about exact words and about agreement, not about meaning. The audit changed data on purpose and no
  tool saw these: the kind or holder of a rule, the `why` or section of a map entry, a word inside a bill text, a
  vote count that keeps the same winner. The pins now make such a change visible, but they do not say which value is right.
- The sources differ in some places. Article III Section 2 has commas in the National Archives transcript and
  semicolons in the GPO print; this text follows the National Archives there.
- In a sample of 50 rules the audit found 0 clear misreadings and 4 that are not exact (8%, interval about 3% to 19%).
- The tests are about exact words. A bill that changes the effect and leaves the words makes no test fall.
- An amendment has its ratification day. A delayed effect is in the model only where the map gives a day
  (the 20th Amendment, Sections 1 and 2).
- Some history data is not confirmed; each such value is marked in the data file (for example the Electors appointed in 1788-89).
- Text checks used WebFetch for the official pages. It returns a model's answer, not the bytes of the page.
- Court decisions are not in the model. 435 Representatives and 50 States are parameters, not text.
- The signatures are not in the text.

## Licence

Code, proofs and readings: Apache 2.0 (`LICENSE`). The kernel is from Leanvidhan, copyright 2026 Kuber Mehta
(`NOTICE`, which lists the copied files, and `NOTICE.leanvidhan`). The text of the Constitution is a work of the United States and is in the public domain.
