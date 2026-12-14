# Report C: amendment language, test suite, lint, mutation tests

Agent C. All tools were run on 2026-12-11. Each ends with `RESULT: all checks passed`.
Lean was NOT compiled (no toolchain in this workspace).

## What I made

| Path | What |
|---|---|
| `docs/formats.md` | Exact specification of the charter, bill, lint and expected-outcome formats, with each error message. Written for the agent who builds the JavaScript engine. |
| `data/charter.json` | The test suite: 60 tests (rights 24, structure 15, elections 5, limits 3, article_v 4, federalism 3, superseded 6). |
| `data/bills/*.json` | 6 bills: `ERA`, `ChildLabor`, `Corwin`, `DCVotingRights` (historical, text confirmed), `HypRepeal22`, `HypPresidentAge30` (hypothetical, labelled). |
| `data/expected.json` | Exact outcome of the 6 bills and of 70 automatic variants (58 refused, 12 accepted). sha256 `501e27cd7315e95b…`. |
| `data/mutation.json` | Numbers of the mutation test. |
| `tools/bills.py` | Applies bills, asks the charter, runs lint, makes the variants, writes/compares `data/expected.json`. |
| `tools/mutation.py` | Mutation test over the history (5 mutations, same definitions as the reference). |
| `tools/gen_bills.py` | Writes the Lean files and checks what Python can check about them. |
| `tools/expected_check.mjs` | NOT in the task list. A second engine in Node (no packages), written from `docs/formats.md`. It gives the same `data/expected.json`. This shows that the document is sufficient. The integrator can keep it as the start of the site engine or delete it. |
| `Leanvidhan/Lang/Bill.lean`, `Leanvidhan/Lang/Test.lean` | Copied from the reference without change (sha256 checked by `tools/gen_bills.py`). |
| `USC/Charter.lean` | 60 `test` declarations in namespace `Vidhan.US`. Generated. |
| `USC/Bills/<Name>.lean` | 6 files: `bill ... where`, `#test`, and 14 theorems for the facts that Python reports. Generated. |
| `USC/Tests/Mutation.lean` | Port of the reference file with our numbers (193 mutants, 1 survivor). Generated. |
| `USC/Lang.lean` | Imports all of the above. Generated. |

## How to run

    python3 tools/bills.py --json      # writes data/expected.json
    python3 tools/bills.py             # report + compare with data/expected.json
    python3 tools/bills.py FILE.json   # one bill
    python3 tools/mutation.py --json   # writes data/mutation.json
    python3 tools/gen_bills.py         # writes the Lean files (run after the two above)
    node tools/expected_check.mjs      # second engine

## Results (counts)

- Tests: 60. All 60 hold on the operative text of today. 69 positive quotations are in the operative text. 6 negative quotations are in the text as ratified and not in the operative text.
- Bills: 6. All accepted. Tests that would no longer hold:

| Bill | Clauses | Tests that fall | Dangling references after the bill | Article V |
|---|---|---|---|---|
| `ERA` | create am28 | none | 1 (old: am21 -> am18) | 290/435, 67/100, 38/50 |
| `ChildLabor` | create am28 | none | 1 (old) | same |
| `Corwin` | create am28 | none | 1 (old) | same |
| `DCVotingRights` | create am28; repeal am23 | `district_has_electors` | 2 (old; new: am28 "The twenty-third article of amendment" -> am23, these words are the repeal) | same; note: new words say "representation in the Congress" |
| `HypRepeal22` | create am28; repeal am22 | `two_term_limit`, `two_years_of_another_term` | 2 (old; new: am28 -> am22, the repeal) | same |
| `HypPresidentAge30` | strike 46 bytes of a2_s1; create am28 | `president_age_35` | 1 (old) | same |

- Lint today: 22 references (16 to the provision itself, 6 to other text). 1 dangling: `am21` "The eighteenth article of amendment" -> `am18`, not in force. These words are the repeal itself, so the finding is expected; the tool marks it `repeals: true`. No other dangling reference is in the operative text of today.
- No real bill touches the equal-Suffrage words. The flag is shown by the variants `probe__equal_suffrage` and `probe__one_senator`.
- Variants: 70 (58 refused: 18 exists, 17 no-provision, 12 no-words, 6 ambiguous, 2 format, 1 day, 1 within-no-words, 1 within-ambiguous; 12 accepted).
- Mutation: 62 edits (53 create, 8 splice, 1 omit), 193 mutants, 192 rejected, 1 survivor. 0 survivors in a provision that is in force.
- Second engine (Node): same outcome for 6 of 6 bills and 70 of 70 variants.

## Sources of the bill texts

All four historical texts were compared sentence by sentence with House Document 108-95,
"The Constitution of the United States of America, as amended", section "Proposed
amendments not ratified by the States":
https://www.govinfo.gov/content/pkg/CDOC-108hdoc95/html/CDOC-108hdoc95.htm
(the fetch tool reported MATCH for each sentence). Dates and resolution numbers also from
the Wikipedia articles recorded in each bill file.

- Difference from the source: the source prints `Sec. 2.`, `Sec. 3.`, `Sec. 4.` for the ERA and the DC amendment. The bill files have `Section 2.` etc., as the amendments in `data/provisions.json`. This is said in the `note` of each bill.
- The source prints the date of the Child Labor Amendment as "June 2, 1926". The bill file has 2 June 1924 (Wikipedia: Senate vote 2 June 1924; House 26 April 1924).
- The ERA time limit (7 years) was in the resolving clause, not in the article. It is not in the bill text.
- Bayh-Celler (H.J.Res. 681, 1969): SKIPPED. I could not confirm the text. The Congressional Record PDF (govinfo, GPO-CRECB-1969-pt19) was cut by the fetch tool before the text of the resolution. No bill file was made.

## Exact output

### `python3 tools/bills.py --json` (sections 1, 2; section 3 cut at 230 columns; 4 summary; 5; 6)

```
1. CHARTER: 60 tests on the operative text of 20260501
   OK   each test has a name (used one time) and a doc
   OK   60 of 60 tests hold today
   OK   69 quotations: the words are in the operative text today
   OK   6 quotations that must not be in force: the words are in the text as ratified, and not in the operative text today
   OK   each test names a provision that is in the Constitution
   OK   the text of 20260501 is the text after the last edit (19920507)
   groups: rights 24, structure 15, elections 5, limits 3, article_v 4, federalism 3, superseded 6

2. LINT TODAY: cross-references in the operative text
   22 references (6 to other text, 16 to itself)
   resolved a5: “the first and fourth Clauses in the Ninth Section of the first Article” -> a1_s9 clause 1
   resolved a5: “the first and fourth Clauses in the Ninth Section of the first Article” -> a1_s9 clause 4
   resolved am20: “Sections 1 and 2” -> am20 Section 1
   resolved am20: “Sections 1 and 2” -> am20 Section 2
   resolved am23: “the twelfth article of amendment” -> am12
   dangling am21: “The eighteenth article of amendment” -> am18: not in force (these words are the repeal)
   1 dangling today

3. BILLS
   -- historical: Proposed by the 92nd Congress on 22 March 1972 (H.J.Res. 208). Not ratified by three fourths of the States in the time that Congress gave (to 30 June 1982, after one extension).
   ERA: Equal Rights Amendment (proposed by Congress, 1972) (day 20270101)
      clause 1-3   fits: creates am28 (335 bytes)
      tests: 60, 60 still hold, 0 would no longer hold: none
      lint: 24 references, 1 dangling (0 new)
         dangling [old, these words are the repeal] am21: “The eighteenth article of amendment” -> am18: not in force
      Article V: two thirds of each House (290 of 435, 67 of 100); three fourths of the States (38 of 50)
   OK   ERA: each clause fits; replay of the edits gives the new text; text confirmed with the source
   -- historical: Proposed by the 68th Congress on 2 June 1924 (H.J.Res. 184). No time limit. 28 States ratified it; that is less than three fourths. It is still pending.
   ChildLabor: Child Labor Amendment (proposed by Congress, 1924) (day 20270101)
      clause 1-2   fits: creates am28 (335 bytes)
      tests: 60, 60 still hold, 0 would no longer hold: none
      lint: 23 references, 1 dangling (0 new)
         dangling [old, these words are the repeal] am21: “The eighteenth article of amendment” -> am18: not in force
      Article V: two thirds of each House (290 of 435, 67 of 100); three fourths of the States (38 of 50)
   OK   ChildLabor: each clause fits; replay of the edits gives the new text; text confirmed with the source
   -- historical: Proposed by the 36th Congress on 2 March 1861 (House Joint Resolution 80) as 'Article Thirteen'. No time limit. Not ratified by three fourths of the States. It is still pending.
   Corwin: Corwin Amendment (proposed by Congress, 1861) (day 20270101)
      clause       fits: creates am28 (259 bytes)
      tests: 60, 60 still hold, 0 would no longer hold: none
      lint: 22 references, 1 dangling (0 new)
         dangling [old, these words are the repeal] am21: “The eighteenth article of amendment” -> am18: not in force
      Article V: two thirds of each House (290 of 435, 67 of 100); three fourths of the States (38 of 50)
   OK   Corwin: each clause fits; replay of the edits gives the new text; text confirmed with the source
   -- historical: Proposed by the 95th Congress on 22 August 1978 (H.J.Res. 554). Not ratified by three fourths of the States in the seven years that its Section 4 gave.
   DCVotingRights: District of Columbia Voting Rights Amendment (proposed by Congress, 1978) (day 20270101)
      clause 1-4   fits: creates am28 (789 bytes)
      clause 3     fits: repeals am23 (768 bytes)
      tests: 60, 59 still hold, 1 would no longer hold
         x district_has_electors: The District that is the seat of government appoints Electors, not more than the least populous State (23rd Amendment).
      lint: 24 references, 2 dangling (1 new)
         dangling [old, these words are the repeal] am21: “The eighteenth article of amendment” -> am18: not in force
         dangling [new, these words are the repeal] am28: “The twenty-third article of amendment” -> am23: not in force
      Article V: two thirds of each House (290 of 435, 67 of 100); three fourths of the States (38 of 50)
      Article V note: the new words say “representation in the Congress”. The tool reads words only. It cannot tell if equal Suffrage in the Senate changes.
   OK   DCVotingRights: each clause fits; replay of the edits gives the new text; text confirmed with the source
   -- hypothetical: Hypothetical. This is not a text that Congress proposed. It is here only to show what the tools report for a repeal.
   HypRepeal22: HYPOTHETICAL: repeal of the 22nd Amendment (made to show the tools) (day 20270101)
      clause 1     fits: creates am28 (100 bytes)
      clause 1     fits: repeals am22 (948 bytes)
      tests: 60, 58 still hold, 2 would no longer hold
         x two_term_limit: No person is elected President more than twice (22nd Amendment).
         x two_years_of_another_term: A person who served more than two years of another person's term is elected President one time only.
      lint: 19 references, 2 dangling (1 new)
         dangling [old, these words are the repeal] am21: “The eighteenth article of amendment” -> am18: not in force
         dangling [new, these words are the repeal] am28: “The twenty-second article of amendment” -> am22: not in force
      Article V: two thirds of each House (290 of 435, 67 of 100); three fourths of the States (38 of 50)
   OK   HypRepeal22: each clause fits; replay of the edits gives the new text; hypothetical text
   -- hypothetical: Hypothetical. This is not a text that Congress proposed. It is here only to show what the tools report when a bill strikes words and creates words.
   HypPresidentAge30: HYPOTHETICAL: minimum age of the President thirty years (made to show the tools) (day 20270101)
      clause 1     fits: strikes 46 bytes of a2_s1 at byte 1001
      clause 1     fits: creates am28 (111 bytes)
      tests: 60, 59 still hold, 1 would no longer hold
         x president_age_35: A President is at least thirty five years old.
      lint: 22 references, 1 dangling (0 new)
         dangling [old, these words are the repeal] am21: “The eighteenth article of amendment” -> am18: not in force
      Article V: two thirds of each House (290 of 435, 67 of 100); three fourths of the States (38 of 50)
   OK   HypPresidentAge30: each clause fits; replay of the edits gives the new text; hypothetical text

4. SPOILED BILLS: made automatically; each must have the outcome that is expected
   OK   70 variants: 58 refused, 12 accepted
       12 accepted
        6 refused (ambiguous)
        1 refused (day)
       18 refused (exists)
        2 refused (format)
       17 refused (no-provision)
       12 refused (no-words)
        1 refused (within-ambiguous)
        1 refused (within-no-words)
   [5 examples of variants are printed here; see the tool output]

5. SELF-TESTS of the word functions and the numbers
   OK   occurrences: overlaps count, empty words never match
   OK   nearest: longest common start, first place wins
   OK   nearest: a cut inside a UTF-8 character gives no words
   OK   Article V: 290 of 435, 67 of 100, 38 of 50 (brute force)
   OK   equal Suffrage: each of the 5 groups of words is in force today
   OK   ordinals: first to thirty-ninth

6. EXPECTED OUTCOMES (data/expected.json)
   wrote data/expected.json: 6 bills, 70 variants, sha256 501e27cd7315e95b

RESULT: all checks passed
```

### `python3 tools/mutation.py --json`

```
MUTATION TEST: 53 provisions, 62 edits (53 create, 8 splice, 1 omit)
   mutants for each kind of edit: create 159, splice 32, omit 2
   a create has 3 (drop, typoNew, twice); a splice that puts in no words has 4 (drop, shift, typoOld, twice); an omit has 2 (drop, twice)
   drop       62 mutants,   62 rejected, 0 survive
   shift       8 mutants,    8 rejected, 0 survive
   typoOld     8 mutants,    8 rejected, 0 survive
   typoNew    53 mutants,   52 rejected, 1 survive
   twice      62 mutants,   62 rejected, 0 survive
   TOTAL     193 mutants,  192 rejected, 1 survive

   In a provision that is in force today: 0 survivors
   Survivors (1):
      am18 edit 0 (create) typoNew: the provision is repealed. The stored operative text is 'no text', so the replay has nothing to compare the words of the create with. A wrong letter in the text as ratified stays unseen by this check.
      second check for am18: 1 citation(s) of data/supersession.json on a day when it was in force; 0 reject this mutant (the citation does not quote the first letter)

   wrote data/mutation.json

RESULT: all checks passed
```

### `python3 tools/gen_bills.py`

```
1. THE LANGUAGE FILES (copied from the reference without change)
   OK   Leanvidhan/Lang/Bill.lean has sha256 2e7040af65def9f3…
   OK   Leanvidhan/Lang/Test.lean has sha256 257cddbc754f330c…
   OK   their imports are in this repository: Leanvidhan.Kernel.Search, Leanvidhan.Lang.Bill
   OK   `now` in Bill.lean is `edition` = 20260501, the same day as `today` in data/charter.json
   OK   `now` is after the last edit of the Constitution (19920507)

2. CHARTER
   OK   the Python engine: 60 of 60 tests hold today
   OK   each of the 37 provisions in the tests is a `def` in USC/Text.lean
   OK   `Article.speaks` and the `test` command are in the copied files

3. BILLS
   OK   ERA: the Python engine accepts each clause
   OK   ERA: clause forms ['create'] are in the syntax of Bill.lean
   OK   ERA: the name is a Lean identifier; the day 20270101 is not before `edition`
        1 clauses, 1 theorems, falls: none
   OK   ChildLabor: the Python engine accepts each clause
   OK   ChildLabor: clause forms ['create'] are in the syntax of Bill.lean
   OK   ChildLabor: the name is a Lean identifier; the day 20270101 is not before `edition`
        1 clauses, 1 theorems, falls: none
   OK   Corwin: the Python engine accepts each clause
   OK   Corwin: clause forms ['create'] are in the syntax of Bill.lean
   OK   Corwin: the name is a Lean identifier; the day 20270101 is not before `edition`
        1 clauses, 1 theorems, falls: none
   OK   DCVotingRights: the Python engine accepts each clause
   OK   DCVotingRights: clause forms ['create', 'repeal'] are in the syntax of Bill.lean
   OK   DCVotingRights: the name is a Lean identifier; the day 20270101 is not before `edition`
        2 clauses, 3 theorems, falls: ['district_has_electors']
   OK   HypRepeal22: the Python engine accepts each clause
   OK   HypRepeal22: clause forms ['create', 'repeal'] are in the syntax of Bill.lean
   OK   HypRepeal22: the name is a Lean identifier; the day 20270101 is not before `edition`
        2 clauses, 4 theorems, falls: ['two_term_limit', 'two_years_of_another_term']
   OK   HypPresidentAge30: the Python engine accepts each clause
   OK   HypPresidentAge30: clause forms ['create', 'strike'] are in the syntax of Bill.lean
   OK   HypPresidentAge30: the name is a Lean identifier; the day 20270101 is not before `edition`
        2 clauses, 4 theorems, falls: ['president_age_35']

4. MUTATION
   OK   data/mutation.json has the numbers computed now: 193 mutants, 1 survivors
   OK   no survivor in a provision that is in force
   OK   the survivor is am18, edit 0, typoNew
   OK   the definitions are the same text as in the reference

5. NAMES AND FILES
   OK   195 names in namespace Vidhan.US, each declared one time
   OK   no test or bill has the name of a keyword
   OK   no comment text closes its comment
   wrote USC/Charter.lean (213 lines)
   wrote USC/Bills/ERA.lean (30 lines)
   wrote USC/Bills/ChildLabor.lean (30 lines)
   wrote USC/Bills/Corwin.lean (30 lines)
   wrote USC/Bills/DCVotingRights.lean (37 lines)
   wrote USC/Bills/HypRepeal22.lean (39 lines)
   wrote USC/Bills/HypPresidentAge30.lean (37 lines)
   wrote USC/Tests/Mutation.lean (65 lines)
   wrote USC/Lang.lean (12 lines)
   60 tests, 6 bills with 14 theorems, 4 mutation theorems
   NOT COMPILED: Lean is not available in this workspace.

RESULT: all checks passed
```

### `node tools/expected_check.mjs`

```
SECOND ENGINE (Node) against data/expected.json
   OK   format 1, the same `today` as data/charter.json
   OK   operative text today: 53 provisions, the same sha256 for each
   OK   charter: 60 tests, 0 do not hold today
   OK   lint today: 22 references, 1 dangling
   OK   6 files in data/bills, 6 bills in data/expected.json
   OK   6 of 6 bills: the same outcome
   OK   70 of 70 variants (58 refused, 12 accepted): the same outcome

RESULT: all checks passed
```

## Mutation survivors (1), explained

`am18`, edit 0 (the `create`), `typoNew`. The 18th Amendment is repealed, so its stored
operative text is "no text". The replay ends with the `omit`, and "no text" = "no text".
Thus a wrong first letter in the words as ratified is not seen by the replay check
(`Article.ok`). This is the same class as the 19 survivors of the reference (articles that
were omitted). The reference has a second check for that class (the words against the
Act). Here the second check is weak: `data/supersession.json` has one citation of `am18`
on a day when it was in force (`prohibition_1933`, "intoxicating liquors"), and it does not
catch a change of the first letter. A full second check needs a second witness of the text
(the collation that another agent makes, `data/witnesses/`).

Note: `tools/check.py` has its own mutation test (78 mutants, 78 rejected). It uses three
other mutations and does not have `typoNew` on the create of a repealed provision. The two
results do not contradict.

## Lean: what was checked without a compiler, and the risks

`tools/gen_bills.py` checks: the copies of `Bill.lean`/`Test.lean` have the sha256 of the
reference; their imports (`Leanvidhan.Kernel.Search`, `Leanvidhan.Lang.Bill`) are in this
repository, so they need nothing that we do not have; `now` is `edition` = 20260501 =
`today` of the charter; each clause form used is a syntax line of `Bill.lean`; 195 names
in `Vidhan.US` are declared one time (this check found a real clash: my test
`electors_majority` and the theorem with that name in `USC/Model.lean`; the test is now
`majority_of_electors_elects`); the definitions in `USC/Tests/Mutation.lean` are the same
text as the reference.

How `now` works with our articles: `Vidhan.now := edition` (20260501). Our provisions have
`adopted := none` and a `create` edit; `Article.on d` replays the edits with `day <= d`
from `adopted`, so `X.speaks now ...` reads the operative text of today. The last edit is
19920507, so 20260501 is correct. Inside a bill, `now` is the bill's day (20270101).

Clause forms: `create X "title" "text"`, `in X strike "..."` (also with `within`), and
`strike X` (omit) are all in the syntax and the elaborator of `Bill.lean`.

Risks that only a compile can remove:

1. `strike X` (omit a whole article) is in `Bill.lean` but NO bill of the reference uses it. Its code path compiled, but it was never run there. `DCVotingRights` and `HypRepeal22` use it.
2. `Bill.lean` makes the `id` of a created article with `k.toString.drop 1`. For `am28` the id is `"m28"` (the reference names are `a82A` -> `"82A"`). This is display only. I did not change the file. If the integrator wants `"28"`, the choices are: patch one line of `Bill.lean` (then it is not an unchanged copy), or accept `"m28"`.
3. The reserved words `test` and `bill` come with the imports. A later Lean file that imports `USC.Lang` cannot use `test` or `bill` as an identifier.
4. The generated theorems (`X.am28.speaks X.now law!"..." = true`, `X.am23.on X.now = none`, `(expr) = false`) follow patterns of `docs/writing-bills.md` and `USC/Text.lean`, all with `decide +kernel`. Not compiled.
5. `USC/Tests/Mutation.lean` adds one theorem that the reference does not have: `the_survivor : survivors am18 = [(0, Mutation.typoNew)]` (`decide +kernel`; needs `DecidableEq` of a list of pairs, which core Lean has). If it does not compile, delete it; the three ported theorems do not depend on it.
6. `Lint.lean` was not copied (it depends on Indian data). `#lint` is not in the generated files. Lint is in Python (and Node).

## What the integrator must decide or do

1. Add `import USC.Lang` to `USC.lean` (I did not edit it: not my path). Without it `lake build` does not check my files.
2. I ran `python3 tools/check.py` one time. It writes `USC/Text.lean` again. `git status` shows no change to that file.
3. `data/provisions.json` may change (another agent made `data/text_patch.json`). After each change of the text or of `data/supersession.json`: run `tools/bills.py --json`, `tools/mutation.py --json`, `tools/gen_bills.py`. A test whose quotation is no longer exact will fail with its name.
4. The day of each bill is 20270101 (a stand-in, as in the reference). A historical proposal is applied to the text of today, not to the text of its year. For `Corwin` this means the 13th Amendment is in force beside it; the tools do not say how the two would work together.
5. `today` is 20260501 (the kernel constant `edition`), not the calendar day. The text is the same.
6. `am28` is the name of the new provision in each bill ("the next article of amendment"). Bills are not applied one after the other.
7. Keep or delete `tools/expected_check.mjs` and `data/mutation.json` (both are additions to the task list).
8. `HypPresidentAge30`: the strike of Article II words is an interpretation made for the demonstration, as its note says.
9. The Article V numbers are for all members (290, 67). Congress counts two thirds of the members present. `docs/formats.md` says this.

## Not done / limits

- Bayh-Celler bill: not made (text not confirmed).
- Lean: not compiled.
- Lint finds references by six word patterns. It does not find indirect references ("the foregoing Powers", "before mentioned", "herein before directed"). It does not judge legal effect. `modified` entries of `data/supersession.json` (words that stay but whose effect changed) are not used by lint or by the tests.
- The charter tests are about exact words. A bill that changes the effect of words and leaves the words (as most real US amendments do) makes no test fall. Example: `ERA` makes no test fall.
- The `equal_suffrage` flag sees only the five listed groups of words.
